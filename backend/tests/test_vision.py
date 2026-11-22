import asyncio
import io
import uuid
from collections.abc import AsyncIterator
from pathlib import Path

import httpx
import pytest
from PIL import Image
from sqlalchemy import select, text
from sqlalchemy.exc import SQLAlchemyError

from app.core.db import SessionLocal
from app.core.exceptions import InvalidInput
from app.main import app
from app.modules.recognition.domain import rules
from app.modules.recognition.domain.entities import Box, DetectedFood
from app.modules.recognition.infrastructure import ai, storage
from app.modules.recognition.infrastructure.ai.gemini import to_detections
from app.modules.recognition.infrastructure.ai.mock import MockVisionInference
from app.modules.recognition.infrastructure.ai.prompts import GeminiScan
from app.modules.recognition.infrastructure.images import clean_image
from app.modules.recognition.infrastructure.models import AssessmentCorrection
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
    assert not rules.is_correction("Tomato", "Fresh", " tomato", "Fresh")
    assert rules.is_correction("Tomato", "Fresh", "Tomato", "Semi-Fresh")


class InstantMock(MockVisionInference):
    """The mock without its delay, two items only."""

    async def analyse(self, image: bytes, mime_type: str) -> list[DetectedFood]:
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

        assert (await client.post(f"/vision/scans/{scan_id}/confirm", headers=auth, json={"items": items[1:2]})).status_code == 409
        async with SessionLocal() as s:
            corrections = (await s.scalars(select(AssessmentCorrection).where(AssessmentCorrection.assessment_id == uuid.UUID(basil["assessment_id"])))).all()
        assert [(c.old_freshness_label, c.new_freshness_label) for c in corrections] == [("Semi-Fresh", "Fresh")]  # UC11 log
        assert len((await client.get("/vision/scans", headers=auth)).json()) == 1
    finally:
        await delete_accounts(email)
