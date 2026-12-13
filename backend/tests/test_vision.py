import asyncio
import io
import uuid
from collections.abc import AsyncIterator
from pathlib import Path

import httpx
import numpy as np
import pytest
from google.genai import types
from PIL import Image
from sqlalchemy import select, text
from sqlalchemy.exc import SQLAlchemyError

from app.core import gemini as core_gemini
from app.core.db import SessionLocal
from app.core.exceptions import InvalidInput, NotFound
from app.main import app
from app.modules.inventory.domain.entities import CatalogItem
from app.modules.recognition.domain import rules
from app.modules.recognition.domain.entities import Box, DetectedFood, Freshness
from app.modules.recognition.infrastructure import ai, storage
from app.modules.recognition.infrastructure.ai.gemini import (
    GeminiVisionInference,
    to_detections,
)
from app.modules.recognition.infrastructure.ai.mock import MockVisionInference
from app.modules.recognition.infrastructure.ai.onnx import (
    choose,
    decode,
    merge_views,
    probabilities,
    touches_inner_edge,
    views,
)
from app.modules.recognition.infrastructure.ai.prompts import CrossCheck, GeminiScan
from app.modules.recognition.infrastructure.ai.tiered import (
    OnnxItem,
    TieredVisionInference,
    load_tiered,
    merge,
)
from app.modules.recognition.infrastructure.images import clean_image
from app.modules.recognition.infrastructure.models import AssessmentCorrection
from app.modules.recognition.interfaces.router import _match
from tests.accounts import delete_accounts


def jpeg_with_gps() -> bytes:
    img = Image.new("RGB", (64, 32), "orange")
    exif = Image.Exif()
    exif[0x0112] = 6  # orientation: rotate 90 degrees
    exif[0x8825] = {2: (10, 0, 0)}  # GPS block
    out = io.BytesIO()
    img.save(out, format="JPEG", exif=exif.tobytes())
    return out.getvalue()


def test_clean_image_drops_exif_and_applies_rotation() -> None:
    cleaned, mime = clean_image(jpeg_with_gps())
    with Image.open(io.BytesIO(cleaned)) as img:
        assert mime == "image/jpeg" and not img.getexif() and "exif" not in img.info
        assert img.size == (32, 64)  # rotated upright before the metadata went


def test_clean_image_refuses_non_images() -> None:
    with pytest.raises(InvalidInput):
        clean_image(b"not an image")
    gif = io.BytesIO()
    Image.new("RGB", (4, 4)).save(gif, format="GIF")
    with pytest.raises(InvalidInput):
        clean_image(gif.getvalue())


def test_clean_image_refuses_pixel_bombs() -> None:
    # 1-bit solid PNG: a few KB on the wire, 56 MP once decoded; refused from the header, before any decoding
    bomb = io.BytesIO()
    Image.new("1", (8000, 7000)).save(bomb, format="PNG")
    assert len(bomb.getvalue()) < 100_000
    with pytest.raises(InvalidInput, match="too many pixels"):
        clean_image(bomb.getvalue())


def test_gemini_boxes_and_unassessed_state() -> None:
    raw = GeminiScan.model_validate(
        {
            "items": [
                {"name": "Tomato", "category": "Vegetables", "box_2d": [100, 200, 300, 500], "confidence": 0.9, "freshness": "Semi-Fresh", "freshness_confidence": 0.7},
                {"name": "Rice", "category": "Dry Goods", "box_2d": [0, 0, 500, 500], "confidence": 1.4, "freshness": "Not assessable", "freshness_confidence": 0},
                {"name": "Bad box", "category": "Other", "box_2d": [500, 500, 100, 100], "confidence": 0.5, "freshness": "Fresh", "freshness_confidence": 0.5},
            ]
        }
    )
    tomato, rice = to_detections(raw)
    assert (tomato.box.x, tomato.box.y, tomato.box.width, tomato.box.height) == pytest.approx((0.2, 0.1, 0.3, 0.2))
    assert rice.freshness is None and rice.freshness_confidence is None and rice.detection_confidence == 1.0


def test_hitl_rules() -> None:
    llm = DetectedFood("Kiwi", "Fruit", Box(0, 0, 1, 1), 0.99, 0.99, "Fresh", 0.99, "vision_llm")
    assert rules.needs_confirmation(llm)  # the LLM tier is always confirmed by hand
    sure = DetectedFood("Tomato", "Vegetables", Box(0, 0, 1, 1), 0.95, None, "Fresh", 0.9, "classifier")
    assert not rules.needs_confirmation(sure)
    assert rules.needs_confirmation(DetectedFood("Tomato", "Vegetables", Box(0, 0, 1, 1), 0.95, None, "Fresh", 0.5, "classifier"))
    assert rules.needs_confirmation(DetectedFood("Tomato", "Vegetables", Box(0, 0, 1, 1), 0.95, None, "Fresh", 0.9, "classifier", needs_review=True))
    assert not rules.is_correction("Tomato", "Fresh", " tomato", "Fresh")
    assert rules.is_correction("Tomato", "Fresh", "Tomato", "Semi-Fresh")


def test_yolo_decode_and_classifier_probabilities() -> None:
    # Two overlapping boxes of different classes on a 1280x640 photo (scale 0.5, pad y 160): class-agnostic NMS keeps one
    out = np.zeros((1, 6, 3), np.float32)
    out[0, :, 0] = [320, 320, 100, 100, 0.9, 0.1]
    out[0, :, 1] = [322, 320, 100, 100, 0.1, 0.8]
    out[0, :, 2] = [100, 100, 20, 20, 0.1, 0.2]  # under the 0.25 threshold
    xy, cls, score = decode(out, 0.5, (0, 160), 0.25, 0.7)
    assert score[0] == pytest.approx(0.9)
    assert len(xy) == 1 and cls[0] == 0 and np.allclose(xy[0], [540, 220, 740, 420])
    soft = probabilities(np.array([2.0, 0.0, 0.0]), "softmax", 2.0)  # temperature flattens
    assert soft.sum() == pytest.approx(1) and soft[0] == pytest.approx(np.exp(1) / (np.exp(1) + 2))
    coral = probabilities(np.array([10.0, -10.0]), "coral", 1.0)  # P(y>0) ~ 1, P(y>1) ~ 0 -> Semi-Fresh
    assert coral.argmax() == 1 and coral.sum() == pytest.approx(1)
    states: list[Freshness] = ["Fresh", "Semi-Fresh", "Rotten"]
    assert choose(np.array([0.45, 0.20, 0.35]), states, 0.5) == 2  # an unsure Fresh falls to the next most likely
    assert choose(np.array([0.55, 0.40, 0.05]), states, 0.5) == 0
    assert choose(np.array([0.10, 0.45, 0.45]), states, 0.5) in (1, 2)
    assert choose(np.array([0.45, 0.20, 0.35]), states, 0.0) == 0  # no threshold: plain argmax


def test_tiles_cover_the_photo_and_merge_cut_boxes() -> None:
    full, *tiles = views(1000, 800)
    assert full == (0, 0, 1000, 800) and len(tiles) == 4
    assert tiles[0] == (0, 0, 600, 480) and tiles[3] == (400, 320, 1000, 800)  # 60% tiles, 20% overlap in the middle
    left = tiles[0]
    assert touches_inner_edge(np.array([500, 100, 599, 200]), left, 1000, 800)  # cut by the tile's right edge
    assert not touches_inner_edge(np.array([0, 0, 100, 100]), left, 1000, 800)  # the photo's own edge is fine
    # The tray seen whole in the full view (0) and in part in a tile (1): one box; a separate small item stays
    xy = np.array([[100, 100, 300, 300], [150, 120, 290, 290], [700, 600, 760, 660]], float)
    assert merge_views(xy, np.array([0.9, 0.8, 0.5]), np.array([0, 1, 1]), 0.7) == [0, 2]
    assert merge_views(xy[:2], np.array([0.9, 0.8]), np.array([1, 1]), 0.7) == [0, 1]  # one view: plain NMS decides


def _check(*checked: dict[str, object], missed: list[dict[str, object]] | None = None) -> CrossCheck:
    return CrossCheck.model_validate({"checked": list(checked), "missed": missed or []})


def _answer(i: int, same: bool, name: str, freshness: str, category: str = "Fruit") -> dict[str, object]:
    return {"id": i, "same_food": same, "name": name, "category": category, "confidence": 0.9, "freshness": freshness, "freshness_confidence": 0.8}


def test_tiered_merge() -> None:
    box = Box(0.1, 0.1, 0.2, 0.2)
    found = [
        OnnxItem(box, "banana", 0.9, "produce_classifier", ("Fresh", 0.95, False)),  # both agree
        OnnxItem(box, "tomato", 0.9, "produce_classifier", ("Fresh", 0.95, False)),  # Gemini: Rotten
        OnnxItem(box, "cucumber", 0.6, "produce_classifier", ("Fresh", 0.95, False)),  # Gemini: a pointed gourd
        OnnxItem(box, "apple", 0.8, "llm_fallback", None),  # no classifier: unchecked, Gemini's state unused
        OnnxItem(box, "fish", 0.9, "meat_fish_classifier", None),  # meat / fish: no classifier runs (fruit only)
    ]
    check = _check(
        _answer(0, True, "Banana", "Fresh"),
        _answer(1, True, "Tomato", "Rotten"),
        _answer(2, False, "Pointed gourd", "Fresh", "Vegetables"),
        _answer(3, True, "Apple", "Semi-Fresh"),
        _answer(4, True, "Tilapia", "Fresh", "Seafood"),
        missed=[{"name": "Lime", "category": "Fruit", "box_2d": [0, 0, 100, 100], "confidence": 0.7, "freshness": "Fresh", "freshness_confidence": 0.7}],
    )
    banana, tomato, cucumber, apple, fish, lime = merge(found, check)
    assert not rules.needs_confirmation(banana) and banana.state_source == "classifier" and not banana.disagree
    assert [d.disagree for d in (tomato, cucumber, apple, fish, lime)] == [True, True, False, False, False]  # Tilapia = fish
    assert rules.needs_confirmation(tomato) and tomato.freshness == "Fresh"  # rule 4.1: the classifier's state stays
    assert tomato.llm is not None and tomato.llm.freshness == "Rotten"  # ...and Gemini's is shown next to it
    assert rules.needs_confirmation(cucumber) and cucumber.name == "Pointed gourd" and cucumber.detector is not None
    assert cucumber.detector.name == "Cucumber" and cucumber.detector.freshness == "Fresh"
    assert cucumber.freshness is None  # another food than the classifier's: its state is not used
    # Only the fruit classifier judges freshness (2026-12-02): the rest stays unchecked, Gemini's guess is not shown
    assert apple.freshness is None and apple.llm is not None and apple.llm.freshness is None and rules.needs_confirmation(apple)
    assert fish.name == "Tilapia" and fish.freshness is None and rules.needs_confirmation(fish)
    assert lime.detector is None and lime.llm is not None and lime.freshness is None and rules.needs_confirmation(lime)

    # 2026-12-04: a box YOLO named wrongly (a rotten banana as "seafood") or one only Gemini saw is judged as what
    # Gemini names, when that is a classifier food; Gemini's own state stays a second opinion
    def judge(name: str, _: Box) -> tuple[Freshness, float, bool] | None:
        return ("Rotten", 0.8, True) if name.lower() in ("banana", "lime") else None

    *_, gourd, _, banana2, lime2 = merge(found, _check(
        _answer(0, True, "Banana", "Fresh"), _answer(1, True, "Tomato", "Rotten"),
        _answer(2, False, "Pointed gourd", "Fresh", "Vegetables"), _answer(3, True, "Apple", "Fresh"),
        _answer(4, False, "Banana", "Semi-Fresh", "Fruit"),  # the "fish" box holds a banana
        missed=[m.model_dump() for m in check.missed],
    ), judge)
    assert banana2.name == "Banana" and banana2.freshness == "Rotten" and banana2.state_source == "classifier" and banana2.disagree
    assert gourd.freshness is None  # not a classifier food: unchecked
    assert lime2.freshness == "Rotten" and lime2.state_source == "classifier" and lime2.llm is not None
    assert lime2.llm.freshness == "Fresh" and lime2.disagree and rules.needs_confirmation(lime2)

    # Gemini failed: the ONNX result stays, every item waits for the user, meat / fish keeps its category
    alone = merge(found, None)
    assert len(alone) == 5 and all(rules.needs_confirmation(d) and d.llm is None for d in alone)
    assert alone[0].name == "Banana" and alone[4].category == "Seafood" and alone[3].freshness is None


def test_gemini_drops_boxes_without_food_and_weak_duplicates() -> None:
    """keep=false: a box without food always goes (2026-12-13); a duplicate only under DETECT_CONF_ALONE (2026-12-04),
    a surer one stays, for review, also when YOLO had named it wrongly."""
    box = Box(0.1, 0.1, 0.2, 0.2)
    found = [
        OnnxItem(box, "banana", 0.9, "produce_classifier", ("Fresh", 0.95, False)),
        OnnxItem(box, "banana", 0.18, "produce_classifier", ("Fresh", 0.9, False)),  # weak duplicate
        OnnxItem(box, "orange", 0.6, "produce_classifier", ("Fresh", 0.9, False)),  # sure, but Gemini sees no food
        OnnxItem(box, "mango", 0.5, "llm_fallback", None),  # sure duplicate, named wrongly by YOLO
    ]
    check = _check(_answer(0, True, "Banana", "Fresh"), {**_answer(1, True, "Banana", "Fresh"), "keep": False},
                   {**_answer(2, False, "background", "Not assessable", "Other"), "keep": False},
                   {**_answer(3, False, "Banana", "Fresh"), "keep": False})
    out = merge(found, check)
    assert [(d.name, d.detection_confidence) for d in out] == [("Banana", 0.9), ("Banana", 0.5)]
    assert not out[0].needs_review and out[1].needs_review


def test_only_the_fruit_classifier_runs() -> None:
    """2026-12-02: freshness comes only from the fruit classifier; a meat / fish classifier is never called."""
    box = Box(0.1, 0.1, 0.5, 0.5)
    calls: list[str] = []

    class Detector:
        def detect(self, image: bytes) -> list[tuple[Box, str, float]]:
            return [(box, "banana", 0.9), (box, "beef", 0.9)]

    class Classifier:
        def __init__(self, name: str) -> None:
            self.name = name

        def classify(self, crop: bytes) -> tuple[str, float, bool]:
            calls.append(self.name)
            return "Fresh", 0.9, False

    tiered = TieredVisionInference(
        Detector(),  # type: ignore[arg-type]
        "test",
        {"banana": "produce_classifier", "beef": "meat_fish_classifier"},
        {"produce_classifier": Classifier("produce"), "meat_fish_classifier": Classifier("meat")},  # type: ignore[dict-item]
        None,
        1,
    )
    buf = io.BytesIO()
    Image.new("RGB", (64, 64), "white").save(buf, "JPEG")
    banana, beef = tiered._onnx(buf.getvalue())
    assert calls == ["produce"] and banana.state is not None and beef.state is None


async def test_a_failed_cross_check_keeps_only_the_surer_boxes() -> None:
    box = Box(0.1, 0.1, 0.5, 0.5)

    class Detector:
        def detect(self, image: bytes) -> list[tuple[Box, str, float]]:
            return [(box, "beef", 0.9), (box, "pork", 0.2)]  # 0.2: kept only for Gemini to check

    class Failing:
        async def cross_check(self, *_: object) -> None:
            raise TimeoutError

    tiered = TieredVisionInference(Detector(), "test", {}, {}, Failing(), 1)  # type: ignore[arg-type]
    assert [d.name for d in await tiered.analyse(b"")] == ["Beef"]


async def test_tiered_on_the_real_models() -> None:
    """Runs only where ml/models_onnx is (it is not in git): ONNX alone on a real photo, no Gemini.
    Not on the sample photo of the app: that is a 3D render, and round 7 finds nothing in it."""
    models = Path(__file__).resolve().parents[2] / "ml" / "models_onnx"
    photo = Path(__file__).resolve().parents[2] / "data" / "eval_market" / "05.jpg"
    if not (models / "manifest.json").is_file() or not photo.is_file():
        pytest.skip("No ONNX models or test photo on this machine")
    inference = load_tiered(models, None, 10)
    assert inference is not None
    found = await inference.analyse(clean_image(photo.read_bytes())[0])
    assert found and all(0 <= d.box.x <= 1 and 0 < d.box.width <= 1 and rules.needs_confirmation(d) for d in found)


class _Overloaded(Exception):
    status_code = 503


class _RateLimited(Exception):
    status_code = 429


def _gemini_with(errors: list[Exception]) -> tuple[GeminiVisionInference, list[int]]:
    """GeminiVisionInference whose client raises `errors` one by one, then answers an empty scan."""
    calls: list[int] = []

    async def create(*, contents: types.UserContent, **_: object) -> object:
        assert contents.parts and contents.parts[0].inline_data and contents.parts[1].text  # the photo goes first
        calls.append(1)
        if errors:
            raise errors.pop(0)
        return type("Reply", (), {"text": '{"items": []}'})()

    g = GeminiVisionInference.__new__(GeminiVisionInference)
    g.model = "test"
    g._client = type("C", (), {"aio": type("A", (), {"models": type("M", (), {"generate_content": staticmethod(create)})})})()
    return g, calls


async def test_gemini_retries_only_when_overloaded(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(core_gemini, "RETRY_DELAYS", (0.0, 0.0))
    g, calls = _gemini_with([_Overloaded(), _Overloaded()])
    assert await g.analyse(jpeg_with_gps()) == [] and len(calls) == 3  # two 503s, then the answer
    g, calls = _gemini_with([_Overloaded(), _Overloaded(), _Overloaded()])
    with pytest.raises(_Overloaded):
        await g.analyse(jpeg_with_gps())
    assert len(calls) == 3  # gives up after the last delay
    g, calls = _gemini_with([_RateLimited()])
    with pytest.raises(_RateLimited):
        await g.analyse(jpeg_with_gps())
    assert len(calls) == 1  # quota: never retried


def test_gemini_gets_a_small_photo() -> None:
    buf = io.BytesIO()
    Image.new("RGB", (1920, 1440), "green").save(buf, "JPEG")
    with Image.open(io.BytesIO(core_gemini.shrink(buf.getvalue()))) as small:
        assert small.format == "JPEG" and small.size == (1024, 768)


class InstantMock(MockVisionInference):
    """The mock without its delay, two items only."""

    async def analyse(self, image: bytes) -> list[DetectedFood]:
        return [
            DetectedFood("Basil", "Vegetables", Box(0.04, 0.2, 0.18, 0.32), 0.62, 0.62, "Semi-Fresh", 0.58, "vision_llm"),
            DetectedFood("Lemon", "Fruit", Box(0.4, 0.3, 0.09, 0.12), 0.94, 0.94, "Fresh", 0.9, "vision_llm"),
        ]


@pytest.fixture
async def client(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> AsyncIterator[httpx.AsyncClient]:
    try:
        async with SessionLocal() as s:
            await s.execute(text("SELECT 1"))
    except (OSError, SQLAlchemyError):
        pytest.skip("Postgres is not running")
    # Never call Gemini or Cloudinary from tests, whatever keys .env holds
    monkeypatch.setattr(ai, "get_inference", InstantMock)
    monkeypatch.setattr(storage, "get_storage", lambda: storage.LocalImageStorage(str(tmp_path), "http://test"))
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test/api/v1") as c:
        yield c


async def test_the_analysis_does_not_wait_for_the_upload(client: httpx.AsyncClient, monkeypatch: pytest.MonkeyPatch) -> None:
    started, cancelled = asyncio.Event(), asyncio.Event()

    class Slow(InstantMock):
        async def analyse(self, image: bytes) -> list[DetectedFood]:
            started.set()
            try:
                await asyncio.sleep(30)
            except asyncio.CancelledError:
                cancelled.set()
                raise
            return []

    class BrokenStorage:
        async def save(self, *_: object, **__: object) -> str:
            await asyncio.wait_for(started.wait(), 5)  # the analysis is already running
            raise NotFound("no storage")

    monkeypatch.setattr(ai, "get_inference", Slow)
    monkeypatch.setattr(storage, "get_storage", BrokenStorage)
    email = f"scan-{uuid.uuid4().hex[:10]}@example.com"
    try:
        r = await client.post("/auth/register", json={"full_name": "Scan", "email": email, "password": "secret123"})
        auth = {"Authorization": f"Bearer {r.json()['access_token']}"}
        r = await client.post("/vision/scans", headers=auth, files={"file": ("f.jpg", jpeg_with_gps(), "image/jpeg")})
        assert r.status_code == 404
        await asyncio.wait_for(cancelled.wait(), 5)  # no Gemini call left running for a photo that was not stored
    finally:
        await delete_accounts(email)


async def test_scan_review_confirm(client: httpx.AsyncClient) -> None:
    email = f"scan-{uuid.uuid4().hex[:10]}@example.com"
    try:
        r = await client.post("/auth/register", json={"full_name": "Scan", "email": email, "password": "secret123"})
        auth = {"Authorization": f"Bearer {r.json()['access_token']}"}
        section = (await client.get("/storage/locations", headers=auth)).json()[0]["sections"][0]["id"]

        r = await client.post("/vision/scans", headers=auth, files={"file": ("fridge.jpg", jpeg_with_gps(), "image/jpeg")})
        assert r.status_code == 202, r.text
        scan_id = r.json()["id"]
        for _ in range(20):  # the job runs after the response
            scan = (await client.get(f"/vision/scans/{scan_id}", headers=auth)).json()
            if scan["status"] in ("done", "failed"):
                break
            await asyncio.sleep(0.1)
        assert scan["status"] == "done" and scan["model"] == "mock"
        basil, lemon = sorted(scan["items"], key=lambda i: i["name"])
        assert basil["needs_confirmation"] and basil["advice"] == "Use soon"

        r = await client.post(f"/vision/scans/{scan_id}/confirm", headers=auth, json={"items": [{"assessment_id": lemon["assessment_id"], "name": "Lemon", "storage_section_id": section, "freshness": "Rotten"}]})
        assert r.status_code == 422  # spoiled food is never stored

        # Bought on the shared list: a stored scan of the same food takes it off; a bought food not scanned stays
        for name in ("basil", "Milk"):
            made = (await client.post("/shopping/items", headers=auth, json={"name": name})).json()
            await client.patch(f"/shopping/items/{made['id']}", headers=auth, json={"is_done": True})
        items = [
            {"assessment_id": basil["assessment_id"], "name": "Basil", "storage_section_id": section, "freshness": "Fresh", "unit": "bunch"},
            {"assessment_id": lemon["assessment_id"], "name": "Lemon", "storage_section_id": section, "freshness": "Fresh", "unit": "pcs"},
            {"name": "Rice", "storage_section_id": section, "quantity": 2, "unit": "kg"},
        ]
        r = await client.post(f"/vision/scans/{scan_id}/confirm", headers=auth, json={"items": items})
        assert r.status_code == 201, r.text
        entries = r.json()["entries"]
        assert [e["source_assessment_id"] for e in entries] == [basil["assessment_id"], lemon["assessment_id"], None]
        assert entries[2]["freshness_state"] is None  # added by hand, not assessed
        assert [i["name"] for i in (await client.get("/shopping/items", headers=auth)).json()] == ["Milk"]

        assert (await client.post(f"/vision/scans/{scan_id}/confirm", headers=auth, json={"items": items[1:2]})).status_code == 409
        async with SessionLocal() as s:
            corrections = (await s.scalars(select(AssessmentCorrection).where(AssessmentCorrection.assessment_id == uuid.UUID(basil["assessment_id"])))).all()
        assert [(c.old_freshness_label, c.new_freshness_label) for c in corrections] == [("Semi-Fresh", "Fresh")]  # UC11 log
        assert len((await client.get("/vision/scans", headers=auth)).json()) == 1
    finally:
        await delete_accounts(email)


async def test_merged_detections_become_one_entry(client: httpx.AsyncClient) -> None:
    """The review screen shows same-name detections as one row ("Lemon x 2"): one entry, every detection confirmed."""
    email = f"scan-{uuid.uuid4().hex[:10]}@example.com"
    try:
        r = await client.post("/auth/register", json={"full_name": "Scan", "email": email, "password": "secret123"})
        auth = {"Authorization": f"Bearer {r.json()['access_token']}"}
        section = (await client.get("/storage/locations", headers=auth)).json()[0]["sections"][0]["id"]
        scan_id = (await client.post("/vision/scans", headers=auth, files={"file": ("f.jpg", jpeg_with_gps(), "image/jpeg")})).json()["id"]
        for _ in range(20):
            scan = (await client.get(f"/vision/scans/{scan_id}", headers=auth)).json()
            if scan["status"] == "done":
                break
            await asyncio.sleep(0.1)
        first, second = (i["assessment_id"] for i in scan["items"])
        row = {"assessment_id": first, "name": "Lemon", "storage_section_id": section, "freshness": "Fresh", "quantity": 2, "unit": "pcs"}
        url = f"/vision/scans/{scan_id}/confirm"
        dup = await client.post(url, headers=auth, json={"items": [{**row, "merged_assessment_ids": [first]}]})
        assert dup.status_code == 409  # the same detection twice
        r = await client.post(url, headers=auth, json={"items": [{**row, "merged_assessment_ids": [second]}]})
        assert r.status_code == 201, r.text
        (entry,) = r.json()["entries"]
        assert float(entry["quantity"]) == 2 and entry["source_assessment_id"] == first
        again = await client.post(url, headers=auth, json={"items": [{**row, "assessment_id": second}]})
        assert again.status_code == 409  # merged detections are confirmed too
    finally:
        await delete_accounts(email)


async def test_a_hanging_cross_check_is_asked_again() -> None:
    calls: list[int] = []

    class Detector:
        def detect(self, image: bytes) -> list[tuple[Box, str, float]]:
            return [(Box(0.1, 0.1, 0.5, 0.5), "beef", 0.9)]

    class HangsOnce:
        async def cross_check(self, *_: object) -> CrossCheck:
            calls.append(1)
            if len(calls) == 1:
                await asyncio.sleep(5)  # longer than half the 0.2 s budget
            return _check(_answer(0, True, "Beef", "Fresh", "Meat"))

    tiered = TieredVisionInference(Detector(), "test", {}, {}, HangsOnce(), 0.2)  # type: ignore[arg-type]
    found = await tiered.analyse(b"")
    assert len(calls) == 2 and found[0].llm is not None and found[0].llm.name == "Beef"


def test_scanned_names_find_their_catalogue_food() -> None:
    catalog = [CatalogItem(uuid.uuid4(), uuid.uuid4(), "Vegetables", name, "pcs", True, 5, True) for name in ("Tomato", "Bitter melon")]
    assert [m.name if (m := _match(name, catalog)) else None for name in ("tomatoes", "Bitter gourd", "Papaya")] == ["Tomato", "Bitter melon", None]
