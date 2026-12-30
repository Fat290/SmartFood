import asyncio
import io
import json
import time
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
from app.core.rate_limit import Limit
from app.main import app
from app.modules.advisory.domain.shelf_life import FoodKeeperRecord, find_foods
from app.modules.inventory.domain.entities import CatalogItem
from app.modules.recognition.application import use_cases
from app.modules.recognition.domain import rules
from app.modules.recognition.domain.entities import Box, DetectedFood, Freshness
from app.modules.recognition.domain.freshness import GUIDE, judge
from app.modules.recognition.infrastructure import ai, storage
from app.modules.recognition.infrastructure.ai import onnx
from app.modules.recognition.infrastructure.ai.gemini import (
    GeminiVisionInference,
    to_detections,
)
from app.modules.recognition.infrastructure.ai.mock import MockVisionInference
from app.modules.recognition.infrastructure.ai.onnx import OnnxClassifier, softmax
from app.modules.recognition.infrastructure.ai.prompts import GeminiScan
from app.modules.recognition.infrastructure.images import clean_image, framed
from app.modules.recognition.infrastructure.models import AssessmentCorrection
from app.modules.recognition.infrastructure.repository import SqlScanRepository
from app.modules.recognition.interfaces import router as vision_router
from app.modules.recognition.interfaces.router import _match
from tests.accounts import delete_accounts, sign_up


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


def test_gemini_boxes_and_no_state() -> None:
    raw = GeminiScan.model_validate(
        {
            "items": [
                {"name": "Tomato", "category": "Vegetables", "box_2d": [100, 200, 300, 500], "confidence": 0.9},
                {"name": "Rice", "category": "Dry Goods", "box_2d": [0, 0, 500, 500], "confidence": 1.4},
                {"name": "Bad box", "category": "Other", "box_2d": [500, 500, 100, 100], "confidence": 0.5},
            ]
        }
    )
    tomato, rice = to_detections(raw)
    assert (tomato.box.x, tomato.box.y, tomato.box.width, tomato.box.height) == pytest.approx((0.2, 0.1, 0.3, 0.2))
    assert rice.detection_confidence == 1.0
    # The shopping scan judges no freshness (2026-12-15): every item is unchecked and waits for the user
    assert all(d.freshness is None and d.freshness_confidence is None and rules.needs_confirmation(d) for d in (tomato, rice))


def test_hitl_rules() -> None:
    llm = DetectedFood("Kiwi", "Fruit", Box(0, 0, 1, 1), 0.99, 0.99, "Fresh", 0.99, "vision_llm")
    assert rules.needs_confirmation(llm)  # the LLM tier is always confirmed by hand
    sure = DetectedFood("Tomato", "Vegetables", Box(0, 0, 1, 1), 0.95, None, "Fresh", 0.9, "classifier")
    assert not rules.needs_confirmation(sure)
    assert rules.needs_confirmation(DetectedFood("Tomato", "Vegetables", Box(0, 0, 1, 1), 0.95, None, "Fresh", 0.5, "classifier"))
    assert rules.needs_confirmation(DetectedFood("Tomato", "Vegetables", Box(0, 0, 1, 1), 0.95, None, "Fresh", 0.9, "classifier", needs_review=True))
    assert not rules.is_correction("Tomato", "Fresh", " tomato", "Fresh")
    assert rules.is_correction("Tomato", "Fresh", "Tomato", "Semi-Fresh")


class _FakeSession:
    """Stands in for ONNX Runtime: returns the next (type logits, fresh logits) pair."""

    def __init__(self, outputs: list[tuple[list[float], list[float]]]) -> None:
        self.outputs = outputs
        self.feeds: list[tuple[list[str], tuple[int, ...]]] = []

    def run(self, names: list[str], feed: dict[str, np.ndarray]) -> list[np.ndarray]:
        self.feeds.append((names, feed["input"].shape))
        t, f = self.outputs.pop(0)
        return [np.array([t]), np.array([f])]


def test_the_two_output_model_names_the_food_or_other(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    manifest = tmp_path / "classifier_test.json"
    manifest.write_text(json.dumps({
        "version": "test r1", "onnx": "m.onnx", "types": ["apple", "banana", "other"], "other": "other", "states": ["Fresh", "Rotten"],
        "outputs": {"type": "type_logits", "fresh": "fresh_logits"}, "input_size": 8, "mean": [0.5] * 3, "std": [0.5] * 3,
        "temperature_type": 1.0, "temperature_fresh": 2.0, "other_threshold": 0.9,
    }))
    sess = _FakeSession([([0, 9, 0], [0, 4]), ([2, 2.5, 0], [4, 0]), ([0, 0, 9], [4, 0])])
    monkeypatch.setattr(onnx.ort, "InferenceSession", lambda *a, **k: sess)
    clf = OnnxClassifier(manifest)
    img = io.BytesIO()
    Image.new("RGB", (20, 20), "yellow").save(img, "PNG")
    food, p_food, p = clf.classify(img.getvalue())
    assert clf.foods == ["apple", "banana"] and food == "banana" and p_food > 0.9
    assert sess.feeds[0] == (["type_logits", "fresh_logits"], (1, 3, 8, 8))
    assert list(p) == ["Fresh", "Rotten"] and p["Rotten"] == pytest.approx(softmax(np.array([0.0, 4.0]), 2.0)[1])
    assert clf.classify(img.getvalue())[0] is None  # banana, but under the other threshold
    assert clf.classify(img.getvalue())[0] is None  # the model says other


def test_a_check_under_the_threshold_or_of_other_has_no_state() -> None:
    sure = judge("banana", 0.99, {"Fresh": 0.2, "Rotten": 0.8}, "m")
    assert sure.freshness == "Rotten" and sure.confidence == 0.8
    unsure = judge("banana", 0.99, {"Fresh": 0.45, "Rotten": 0.55}, "m")
    assert unsure.freshness is None and unsure.confidence == 0.55  # rule 1: the user judges
    assert judge(None, 0.5, {"Fresh": 0.95, "Rotten": 0.05}, "m").freshness is None  # other is not judged


def test_the_middle_square_is_judged() -> None:
    img = Image.new("RGB", (200, 100), "white")
    img.paste((200, 0, 0), (65, 15, 135, 85))  # the guide square: 0.7 of the shorter side, centred
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=95)
    with Image.open(io.BytesIO(framed(buf.getvalue(), GUIDE))) as square:
        r, g, b = square.convert("RGB").resize((1, 1)).getpixel((0, 0))  # type: ignore[misc]
        assert square.size == (70, 70) and r > 150 and g < 60 and b < 60  # only the red square, no white edge


def test_a_dragged_frame_is_judged_as_a_square_without_squashing() -> None:
    img = Image.new("RGB", (200, 100), "white")
    img.paste((0, 160, 0), (80, 0, 120, 100))  # a green upright bar, 40 x 100
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=95)
    with Image.open(io.BytesIO(framed(buf.getvalue(), GUIDE, width=0.2, height=1))) as square:
        assert square.size == (100, 100)  # 40 x 100 with borders in its own colour, not stretched
        r, g, b = square.convert("RGB").getpixel((5, 50))  # type: ignore[misc]
        assert g > 120 and r < 60 and b < 60
    with Image.open(io.BytesIO(framed(buf.getvalue(), GUIDE, width=0.01, height=0.01, smallest=0.3))) as square:
        assert square.size == (30, 30)  # never under the smallest side


def test_a_tapped_square_stays_inside_the_photo() -> None:
    img = Image.new("RGB", (200, 100), "white")
    img.paste((0, 0, 200), (130, 30, 200, 100))  # blue in the bottom right corner, 70 x 70
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=95)
    with Image.open(io.BytesIO(framed(buf.getvalue(), GUIDE, x=1, y=1))) as square:  # a tap on the very corner
        r, g, b = square.convert("RGB").resize((1, 1)).getpixel((0, 0))  # type: ignore[misc]
        assert square.size == (70, 70) and b > 150 and r < 60 and g < 60


def test_the_freshness_model_on_a_real_photo() -> None:
    """Runs only where ml/models_onnx and the FoodClass2 photos are (neither is in git)."""
    root = Path(__file__).resolve().parents[2]
    manifest = min((root / "ml" / "models_onnx").glob("classifier_*.json"), default=None)
    photo = root / "data" / "FoodClass Fruit, Vegetable, Meat, Fish dataset" / "FoodClass2" / "Fruits" / "Banana" / "Fresh" / "BananaFresh_03458.jpg"
    if manifest is None or not photo.is_file():
        pytest.skip("No freshness model or test photo on this machine")
    clf = OnnxClassifier(manifest)
    food, p_food, p = clf.classify(framed(clean_image(photo.read_bytes())[0], GUIDE))
    assert food in (*clf.foods, None) and 0 <= p_food <= 1 and sum(p.values()) == pytest.approx(1)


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
            DetectedFood("Basil", "Vegetables", Box(0.04, 0.2, 0.18, 0.32), 0.62, 0.62, None, None, "vision_llm"),
            DetectedFood("Lemon", "Fruit", Box(0.4, 0.3, 0.09, 0.12), 0.94, 0.94, None, None, "vision_llm"),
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
        r = await sign_up(client, {"full_name": "Scan", "email": email, "password": "secret123"})
        auth = {"Authorization": f"Bearer {r.json()['access_token']}"}
        r = await client.post("/vision/scans", headers=auth, files={"file": ("f.jpg", jpeg_with_gps(), "image/jpeg")})
        assert r.status_code == 404
        await asyncio.wait_for(cancelled.wait(), 5)  # no Gemini call left running for a photo that was not stored
    finally:
        await delete_accounts(email)


async def test_a_scan_never_stays_processing(client: httpx.AsyncClient) -> None:
    """A failure while storing the results, or a restart in the middle of a job, ends the scan as failed."""

    class BrokenSave(SqlScanRepository):
        async def save_results(self, *_: object) -> None:
            await super().save_results(*_)  # type: ignore[arg-type]
            raise SQLAlchemyError("disk full")

    email = f"scan-{uuid.uuid4().hex[:10]}@example.com"
    try:
        r = await sign_up(client, {"full_name": "Scan", "email": email, "password": "secret123"})
        auth = {"Authorization": f"Bearer {r.json()['access_token']}"}
        user_id = uuid.UUID((await client.get("/users/me", headers=auth)).json()["id"])
        async with SessionLocal() as s:
            scans = SqlScanRepository(s)
            broken, left = await scans.create(user_id, "x.jpg"), await scans.create(user_id, "y.jpg")
            await scans.commit()

            async def found() -> list[DetectedFood]:
                return await InstantMock().analyse(b"")

            await use_cases.run_scan(BrokenSave(s), InstantMock(), broken, found())
            assert await use_cases.fail_interrupted(scans) >= 1  # `left` was never picked up: the server went down
        scan = (await client.get(f"/vision/scans/{broken}", headers=auth)).json()
        assert scan["status"] == "failed" and scan["items"] == []  # nothing stored halfway
        scan = (await client.get(f"/vision/scans/{left}", headers={**auth, "Accept-Language": "vi"})).json()
        assert scan["status"] == "failed" and scan["error_message"] == "Máy chủ vừa khởi động lại giữa lúc phân tích, thử lại nhé"
    finally:
        await delete_accounts(email)


async def test_scan_review_confirm(client: httpx.AsyncClient) -> None:
    email = f"scan-{uuid.uuid4().hex[:10]}@example.com"
    try:
        r = await sign_up(client, {"full_name": "Scan", "email": email, "password": "secret123"})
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
        assert basil["needs_confirmation"] and basil["freshness"] is None and basil["advice"] is None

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
        assert [(c.old_freshness_label, c.new_freshness_label) for c in corrections] == [(None, "Fresh")]  # UC11 log
        assert len((await client.get("/vision/scans", headers=auth)).json()) == 1
    finally:
        await delete_accounts(email)


async def test_merged_detections_become_one_entry(client: httpx.AsyncClient) -> None:
    """The review screen shows same-name detections as one row ("Lemon x 2"): one entry, every detection confirmed."""
    email = f"scan-{uuid.uuid4().hex[:10]}@example.com"
    try:
        r = await sign_up(client, {"full_name": "Scan", "email": email, "password": "secret123"})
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


async def test_two_confirms_at_once_store_the_food_once(client: httpx.AsyncClient, monkeypatch: pytest.MonkeyPatch) -> None:
    """A second tap or another tab may read the scan before the first confirm commits: it gets 409, not a second entry."""
    email = f"scan-{uuid.uuid4().hex[:10]}@example.com"
    try:
        r = await sign_up(client, {"full_name": "Scan", "email": email, "password": "secret123"})
        auth = {"Authorization": f"Bearer {r.json()['access_token']}"}
        user_id = uuid.UUID((await client.get("/users/me", headers=auth)).json()["id"])
        section = (await client.get("/storage/locations", headers=auth)).json()[0]["sections"][0]["id"]
        scan_id = (await client.post("/vision/scans", headers=auth, files={"file": ("f.jpg", jpeg_with_gps(), "image/jpeg")})).json()["id"]
        for _ in range(20):
            scan = (await client.get(f"/vision/scans/{scan_id}", headers=auth)).json()
            if scan["status"] == "done":
                break
            await asyncio.sleep(0.1)
        async with SessionLocal() as s:
            before = await use_cases.get_scan(SqlScanRepository(s), user_id, uuid.UUID(scan_id))  # read before any confirm
        row = {"assessment_id": scan["items"][0]["assessment_id"], "name": "Lemon", "storage_section_id": section, "unit": "pcs"}
        url = f"/vision/scans/{scan_id}/confirm"
        assert (await client.post(url, headers=auth, json={"items": [row]})).status_code == 201

        async def as_read_before(*_: object) -> object:
            return before

        monkeypatch.setattr(SqlScanRepository, "get", as_read_before)
        assert (await client.post(url, headers=auth, json={"items": [row]})).status_code == 409
        monkeypatch.undo()
        assert len((await client.get("/inventory/entries", headers=auth)).json()) == 1
    finally:
        await delete_accounts(email)


async def test_a_file_that_is_no_photo_uses_up_no_scan(client: httpx.AsyncClient, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(vision_router, "SCANS", Limit(1, 60, "You have used today's 1 scans; try again tomorrow"))
    email = f"scan-{uuid.uuid4().hex[:10]}@example.com"
    try:
        r = await sign_up(client, {"full_name": "Scan", "email": email, "password": "secret123"})
        auth = {"Authorization": f"Bearer {r.json()['access_token']}"}

        async def send(data: bytes) -> int:
            return (await client.post("/vision/scans", headers=auth, files={"file": ("f.jpg", data, "image/jpeg")})).status_code

        assert [await send(b"not a photo"), await send(b"not a photo")] == [422, 422]
        assert [await send(jpeg_with_gps()), await send(jpeg_with_gps())] == [202, 429]  # refused before decoding
    finally:
        await delete_accounts(email)


async def test_items_typed_by_hand(client: httpx.AsyncClient) -> None:
    """The shopping tab without a photo: names offered as the user types, then the typed items stored like a scan."""
    email = f"hand-{uuid.uuid4().hex[:10]}@example.com"
    try:
        r = await sign_up(client, {"full_name": "Hand", "email": email, "password": "secret123"})
        auth = {"Authorization": f"Bearer {r.json()['access_token']}"}
        locations = (await client.get("/storage/locations", headers=auth)).json()
        section = next(s["id"] for loc in locations for s in loc["sections"] if s["zone"] == "Fridge")

        offered = (await client.get("/vision/foods", headers=auth, params={"q": "thịt bò"})).json()
        assert offered[0]["name"] == "Thịt bò" and offered[0]["food_item_id"] is None
        assert offered[0]["storage"] and offered[0]["suggested_zone"] in ("Fridge", "Freezer")  # FoodKeeper's dates for beef
        banana = (await client.get("/vision/foods", headers=auth, params={"q": "banan"})).json()[0]
        assert banana["name"] == "Banana" and banana["food_item_id"] and banana["default_unit"]  # the catalogue food comes first
        assert (await client.get("/vision/foods", headers=auth, params={"q": "b"})).json() == []

        made = (await client.post("/shopping/items", headers=auth, json={"name": "Thịt bò"})).json()
        await client.patch(f"/shopping/items/{made['id']}", headers=auth, json={"is_done": True})
        items = [
            {"name": "Thịt bò", "storage_section_id": section, "quantity": 2, "unit": "kg"},
            {"name": "Banana", "food_item_id": banana["food_item_id"], "storage_section_id": section, "expiry_date": "2030-01-02"},
        ]
        r = await client.post("/vision/by-hand", headers=auth, json={"items": items})
        assert r.status_code == 201, r.text
        beef, stored_banana = r.json()["entries"]
        assert beef["name"] == "Thịt bò" and beef["expiry_date"] and beef["freshness_state"] is None  # FoodKeeper dated it
        assert stored_banana["expiry_date"] == "2030-01-02" and stored_banana["source_assessment_id"] is None
        assert (await client.get("/shopping/items", headers=auth)).json() == []  # stocked: off the Bought list

        for bad in ({"freshness": "Fresh"}, {"assessment_id": str(uuid.uuid4())}):
            r = await client.post("/vision/by-hand", headers=auth, json={"items": [{**items[0], **bad}]})
            assert r.status_code == 422, bad  # typed items have no state and no detection
    finally:
        await delete_accounts(email)


def test_food_names_offered_while_typing() -> None:
    records = [
        FoodKeeperRecord(1, "Chicken", "whole", ("chicken",), {}, {}),
        FoodKeeperRecord(2, "Garlic", None, (), {}, {}),
    ]
    names = lambda q: [n for n, _ in find_foods(q, ["Chicken"], records)]
    assert names("chick") == ["Chicken", "Chicken (whole)"]  # the catalogue food once, then FoodKeeper's title
    assert "Gà" in names("ga") and "Garlic" in names("ga")  # typed without diacritics, both match
    assert "Garlic" not in names("gà")  # typed with them, they must match
    assert names("thit ga")[0] == "Thịt gà" and find_foods("thịt gà", [], records)[0][1] == records[0]
    assert names("g") == []


def test_scanned_names_find_their_catalogue_food() -> None:
    catalog = [CatalogItem(uuid.uuid4(), uuid.uuid4(), "Vegetables", name, "pcs", True, 5, True) for name in ("Tomato", "Bitter melon")]
    assert [m.name if (m := _match(name, catalog)) else None for name in ("tomatoes", "Bitter gourd", "Papaya")] == ["Tomato", "Bitter melon", None]


class FakeClassifier:
    version = "fresh44 test"

    def __init__(self) -> None:
        self.foods = ["banana", "orange"]
        self.states: list[Freshness] = ["Fresh", "Rotten"]
        self.answers: list[tuple[str | None, float, dict[Freshness, float]]] = []
        self.sizes: list[tuple[int, int]] = []

    def classify(self, crop: bytes) -> tuple[str | None, float, dict[Freshness, float]]:
        with Image.open(io.BytesIO(crop)) as img:
            self.sizes.append(img.size)
        return self.answers.pop(0)


async def test_freshness_checks_take_turns_on_the_cpu(client: httpx.AsyncClient, monkeypatch: pytest.MonkeyPatch) -> None:
    """At most INFERENCE_CONCURRENCY checks decode and judge at once; the others wait instead of being refused."""
    running, most = [0], [0]

    class Slow(FakeClassifier):
        def classify(self, crop: bytes) -> tuple[str | None, float, dict[Freshness, float]]:
            running[0] += 1
            most[0] = max(most[0], running[0])
            time.sleep(0.05)
            running[0] -= 1
            return ("banana", 0.99, {"Fresh": 0.9, "Rotten": 0.1})

    monkeypatch.setattr(ai, "get_classifier", lambda group="produce": Slow())
    monkeypatch.setattr(vision_router, "_CHECKS", asyncio.Semaphore(1))
    email = f"fresh-{uuid.uuid4().hex[:10]}@example.com"
    try:
        r = await sign_up(client, {"full_name": "Fresh", "email": email, "password": "secret123"})
        auth = {"Authorization": f"Bearer {r.json()['access_token']}"}
        answers = await asyncio.gather(
            *(client.post("/vision/freshness", headers=auth, files={"file": ("f.jpg", jpeg_with_gps(), "image/jpeg")}) for _ in range(3))
        )
        assert [a.status_code for a in answers] == [200, 200, 200] and most[0] == 1
    finally:
        await delete_accounts(email)


async def test_the_freshness_tab(client: httpx.AsyncClient, monkeypatch: pytest.MonkeyPatch) -> None:
    model = FakeClassifier()
    monkeypatch.setattr(ai, "get_classifier", lambda group="produce": model if group == "produce" else None)
    email = f"fresh-{uuid.uuid4().hex[:10]}@example.com"
    try:
        r = await sign_up(client, {"full_name": "Fresh", "email": email, "password": "secret123"})
        auth = {"Authorization": f"Bearer {r.json()['access_token']}"}
        foods = (await client.get("/vision/freshness/foods", headers=auth)).json()
        assert foods == {"foods": ["banana", "orange"], "states": ["Fresh", "Rotten"], "guide": GUIDE, "smallest": 0.3}

        photo = {"file": ("f.jpg", jpeg_with_gps(), "image/jpeg")}  # 32 x 64 once upright: the square is 22 px
        model.answers = [("banana", 0.99, {"Fresh": 0.15, "Rotten": 0.85}), ("banana", 0.99, {"Fresh": 0.9, "Rotten": 0.1})]
        r = await client.post("/vision/freshness", headers=auth, files=photo)
        assert r.status_code == 200, r.text
        body = r.json()
        assert body["food"] == "banana" and body["food_confidence"] == 0.99
        assert body["freshness"] == "Rotten" and body["advice"] == "Discard, do not eat" and body["confidence"] == 0.85
        assert [p["state"] for p in body["probabilities"]] == ["Fresh", "Rotten"] and model.sizes == [(22, 22)]
        r = await client.post("/vision/freshness", headers=auth, data={"x": "0.9", "y": "0.1"}, files=photo)
        assert r.status_code == 200 and r.json()["freshness"] == "Fresh" and model.sizes[-1] == (22, 22)  # a tapped square, kept inside the photo
        r = await client.post("/vision/freshness", headers=auth, data={"x": "2"}, files=photo)
        assert r.status_code == 422  # a centre outside the photo
        model.answers = [("banana", 0.99, {"Fresh": 0.9, "Rotten": 0.1})]
        r = await client.post("/vision/freshness", headers=auth, data={"width": "1", "height": "1"}, files=photo)
        assert r.status_code == 200 and model.sizes[-1] == (64, 64)  # the whole 32 x 64 photo, made square
        for data in ({"width": "0"}, {"height": "1.1"}):
            r = await client.post("/vision/freshness", headers=auth, data=data, files=photo)
            assert r.status_code == 422  # a frame side outside the photo

        model.answers = [("orange", 0.99, {"Fresh": 0.4, "Rotten": 0.6}), (None, 0.6, {"Fresh": 0.95, "Rotten": 0.05})]
        r = await client.post("/vision/freshness", headers=auth, files=photo)
        assert r.json()["freshness"] is None and r.json()["advice"] is None  # under 0.7 sure: the user judges
        r = await client.post("/vision/freshness", headers=auth, files=photo)
        assert r.json()["food"] is None and r.json()["freshness"] is None  # other: not judged

        assert (await client.get("/vision/freshness/foods", headers=auth, params={"group": "meat"})).json()["foods"] == []
        r = await client.post("/vision/freshness", headers=auth, data={"group": "meat"}, files=photo)
        assert r.status_code == 422  # no meat model on this server, the produce one is never used for it

        meat = FakeClassifier()
        meat.foods = ["fish", "meat"]
        monkeypatch.setattr(ai, "get_classifier", lambda group="produce": meat if group == "meat" else model)
        assert (await client.get("/vision/freshness/foods", headers=auth, params={"group": "meat"})).json()["foods"] == ["meat"]
        r = await client.get("/vision/freshness/foods", headers=auth, params={"group": "fish"})
        assert r.status_code == 422  # only the two groups
        meat.answers = [("meat", 0.99, {"Fresh": 0.1, "Rotten": 0.9}), ("fish", 0.99, {"Fresh": 0.95, "Rotten": 0.05})]
        r = await client.post("/vision/freshness", headers=auth, data={"group": "meat"}, files=photo)
        assert r.json()["food"] == "meat" and r.json()["freshness"] == "Rotten" and r.json()["advice"] == "Discard, do not eat"
        r = await client.post("/vision/freshness", headers=auth, data={"group": "meat"}, files=photo)
        assert r.json()["food"] is None and r.json()["freshness"] is None  # a fish is Other in the meat group (2026-12-18)

        monkeypatch.setattr(ai, "get_classifier", lambda group="produce": None)
        assert (await client.get("/vision/freshness/foods", headers=auth)).json()["foods"] == []
        r = await client.post("/vision/freshness", headers=auth, files=photo)
        assert r.status_code == 422  # no model on this server
    finally:
        await delete_accounts(email)


def test_each_group_loads_its_own_model(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    for name, version in (("classifier_fresh44_resnet18", "produce r2"), ("classifier_meatfish_efficientnet_b0", "meat r1")):
        (tmp_path / f"{name}.json").write_text(json.dumps({
            "version": version, "onnx": "m.onnx", "types": ["a", "other"], "other": "other", "states": ["Fresh", "Rotten"],
            "outputs": {"type": "t", "fresh": "f"}, "input_size": 8, "mean": [0.5] * 3, "std": [0.5] * 3,
            "temperature_type": 1.0, "temperature_fresh": 1.0, "other_threshold": 0.95,
        }))
    monkeypatch.setattr(onnx.ort, "InferenceSession", lambda *a, **k: _FakeSession([]))
    monkeypatch.setattr(ai.settings, "onnx_models_dir", str(tmp_path))
    ai.get_classifier.cache_clear()
    try:
        produce, meat = ai.get_classifier("produce"), ai.get_classifier("meat")
        assert produce is not None and produce.version == "produce r2" and meat is not None and meat.version == "meat r1"
        (tmp_path / "classifier_fresh44_resnet18.json").unlink()
        ai.get_classifier.cache_clear()
        assert ai.get_classifier("produce") is None  # the meat model never stands in for produce
    finally:
        ai.get_classifier.cache_clear()
