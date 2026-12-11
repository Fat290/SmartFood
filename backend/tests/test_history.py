"""UC8 freshness history and re-check, categories for typed foods, the re-check reminder and UC14 crops."""

import io
import uuid
from datetime import datetime

import httpx
from PIL import Image

from app.modules.advisory.domain import notifications
from app.modules.recognition.application.use_cases import store_crops
from app.modules.recognition.domain.entities import Box
from app.modules.recognition.infrastructure.images import crop
from tests.accounts import delete_accounts
from tests.test_api_flow import client  # noqa: F401  # the shared HTTP fixture


async def test_history_recheck_and_category(client: httpx.AsyncClient) -> None:  # noqa: F811
    email = f"h-{uuid.uuid4().hex[:10]}@example.com"
    try:
        r = await client.post("/auth/register", json={"full_name": "Ha", "email": email, "password": "secret123"})
        auth = {"Authorization": f"Bearer {r.json()['access_token']}"}
        shelf = next(s["id"] for loc in (await client.get("/storage/locations", headers=auth)).json() for s in loc["sections"] if s["name"] == "Upper Shelf")
        body = {"storage_section_id": shelf, "quantity": 1, "custom_name": "Kimchi", "custom_category": "Vegetables", "unit": "pack", "freshness_state": "Fresh"}
        entry = (await client.post("/inventory/entries", headers=auth, json=body)).json()
        assert entry["category"] == "Vegetables" and entry["freshness_checked_at"] is not None
        url = f"/inventory/entries/{entry['id']}"

        await client.patch(url, headers=auth, json={"freshness_state": "Semi-Fresh"})
        await client.patch(url, headers=auth, json={"quantity": 0.5})  # not a state change: no event
        r = await client.patch(url, headers=auth, json={"freshness_state": "Semi-Fresh", "rechecked": True})  # same state, re-checked
        assert r.status_code == 200 and r.json()["advice"] == "Use soon"
        assert (await client.patch(url, headers=auth, json={"rechecked": True})).status_code == 422

        events = (await client.get(f"{url}/history", headers=auth)).json()
        assert [(e["freshness_state"], e["source"]) for e in events] == [("Fresh", "user"), ("Semi-Fresh", "user"), ("Semi-Fresh", "recheck")]
        assert (await client.get(f"/inventory/entries/{uuid.uuid4()}/history", headers=auth)).status_code == 404
    finally:
        await delete_accounts(email)


def test_recheck_reminder_replaces_use_soon_when_stale() -> None:
    fresh = notifications.due("Banana", "Semi-Fresh", None, 1)
    assert fresh is not None and (fresh.type, fresh.message) == ("expiry_reminder", "Banana: use soon")
    stale = notifications.due("Banana", "Semi-Fresh", None, 3)
    assert stale is not None and stale.type == "recheck_reminder" and "3 days" in stale.message
    spoiled = notifications.due("Milk", "Rotten", None, 9)
    assert spoiled is not None and spoiled.type == "spoilage_alert"  # spoiled stays spoiled, no re-check nudge


def test_crop_is_the_padded_box() -> None:
    img = Image.new("RGB", (200, 100), "white")
    img.paste((255, 0, 0), (100, 50, 200, 100))  # red bottom-right quarter
    buf = io.BytesIO()
    img.save(buf, format="JPEG")
    out = Image.open(io.BytesIO(crop(buf.getvalue(), Box(0.5, 0.5, 0.5, 0.5))))
    assert out.size == (105, 52)  # grown 5% on the left and top, clamped at the right and bottom edges
    r, g, _ = out.getpixel((80, 40))  # type: ignore[misc]
    assert r > 200 and g < 60


async def test_store_crops_saves_each_corrected_item() -> None:
    saved: list[tuple[str, str]] = []
    marked: dict[uuid.UUID, str] = {}

    class Storage:
        async def save(self, data: bytes, filename: str, content_type: str, folder: str = "scans") -> str:
            saved.append((folder, filename))
            return f"https://img/{folder}/{filename}"

        async def delete(self, url: str) -> None: ...

    class Scans:
        committed_at: datetime | None = None

        async def set_crop(self, detection_id: uuid.UUID, url: str) -> None:
            marked[detection_id] = url

        async def commit(self) -> None:
            self.committed_at = datetime.now()

    d = uuid.uuid4()
    scans = Scans()
    await store_crops(scans, Storage(), [(d, b"jpeg")])  # type: ignore[arg-type]  # only the methods used
    assert saved == [("crops", f"{d.hex}.jpg")] and marked[d] == f"https://img/crops/{d.hex}.jpg" and scans.committed_at
