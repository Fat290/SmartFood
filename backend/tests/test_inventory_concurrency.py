"""Taking from one entry twice at the same moment (two members, a double tap): the row lock makes the second wait
and see the entry already used up. Plus the guards around the quantity (API and database)."""

import asyncio
import uuid

import httpx
import pytest
from sqlalchemy import func, select, update
from sqlalchemy.exc import IntegrityError

from app.core.db import SessionLocal
from app.modules.inventory.infrastructure.models import InventoryEntry, UsageRecord
from tests.accounts import delete_accounts
from tests.test_api_flow import client  # noqa: F401  # the shared HTTP fixture


async def test_double_use_all_logs_once_and_quantity_guards(client: httpx.AsyncClient) -> None:  # noqa: F811
    email = f"c-{uuid.uuid4().hex[:10]}@example.com"
    try:
        r = await client.post("/auth/register", json={"full_name": "Co", "email": email, "password": "secret123"})
        auth = {"Authorization": f"Bearer {r.json()['access_token']}"}
        shelf = next(s["id"] for loc in (await client.get("/storage/locations", headers=auth)).json() for s in loc["sections"] if s["name"] == "Upper Shelf")
        body = {"storage_section_id": shelf, "quantity": 2, "custom_name": "Yoghurt", "unit": "pcs"}
        entry = (await client.post("/inventory/entries", headers=auth, json=body)).json()
        url = f"/inventory/entries/{entry['id']}"

        # Two "use all" at once: one wins, the other finds it consumed; the food is logged once, not twice
        first, second = await asyncio.gather(*(client.post(f"{url}/consume", headers=auth, json={"quantity_used": 2}) for _ in range(2)))
        assert sorted([first.status_code, second.status_code]) == [200, 422], (first.text, second.text)
        async with SessionLocal() as s:
            logged = await s.scalar(select(func.count()).select_from(UsageRecord).where(UsageRecord.inventory_entry_id == uuid.UUID(entry["id"])))
            assert logged == 1

        # PATCH cannot set 0 left (that is consume / discard, with their status and log)
        other = (await client.post("/inventory/entries", headers=auth, json={**body, "custom_name": "Kefir"})).json()
        assert (await client.patch(f"/inventory/entries/{other['id']}", headers=auth, json={"quantity": 0})).status_code == 422

        # And the database itself refuses a negative amount
        async with SessionLocal() as s:
            with pytest.raises(IntegrityError, match="quantity_non_negative"):
                await s.execute(update(InventoryEntry).where(InventoryEntry.id == uuid.UUID(other["id"])).values(quantity=-1))
    finally:
        await delete_accounts(email)
