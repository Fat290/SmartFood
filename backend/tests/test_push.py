"""Web Push: subscription endpoint checks (no SSRF), subscribe / unsubscribe, and reminders handed to the pusher."""

import uuid
from datetime import date

import httpx

from app.core.db import SessionLocal
from app.modules.advisory.application import use_cases
from app.modules.advisory.infrastructure.repository import SqlAdvisoryRepository
from app.modules.inventory.infrastructure.repository import SqlEntryRepository
from tests.accounts import delete_accounts
from tests.test_api_flow import client  # noqa: F401  # the shared HTTP fixture

KEYS = {"p256dh": "B" + "x" * 86, "auth": "a" * 22}


async def test_push_subscriptions_and_reminders(client: httpx.AsyncClient) -> None:  # noqa: F811
    email = f"p-{uuid.uuid4().hex[:10]}@example.com"
    endpoint = f"https://fcm.googleapis.com/fcm/send/{uuid.uuid4().hex}"
    try:
        r = await client.post("/auth/register", json={"full_name": "Pu", "email": email, "password": "secret123"})
        auth = {"Authorization": f"Bearer {r.json()['access_token']}"}
        user_id, household_id = uuid.UUID(r.json()["user"]["id"]), uuid.UUID(r.json()["user"]["household_id"])

        for bad in ("http://fcm.googleapis.com/x", "https://localhost:8000/admin", "https://fcm.googleapis.com.evil.io/x"):
            assert (await client.post("/notifications/push/subscriptions", headers=auth, json={"endpoint": bad, "keys": KEYS})).status_code == 422
        assert (await client.post("/notifications/push/subscriptions", headers=auth, json={"endpoint": endpoint, "keys": KEYS})).status_code == 204
        assert (await client.post("/notifications/push/subscriptions", headers=auth, json={"endpoint": endpoint, "keys": KEYS})).status_code == 204
        assert (await client.get("/notifications/push", headers=auth)).json()["devices"] == 1  # same browser counted once

        shelf = next(s["id"] for loc in (await client.get("/storage/locations", headers=auth)).json() for s in loc["sections"] if s["name"] == "Upper Shelf")
        body = {"storage_section_id": shelf, "quantity": 1, "custom_name": "Soup", "unit": "pcs", "freshness_state": "Rotten"}
        await client.post("/inventory/entries", headers=auth, json=body)
        pushed: list[tuple[uuid.UUID, str]] = []

        async def fake_push(uid: uuid.UUID, message: str) -> None:
            pushed.append((uid, message))

        async with SessionLocal() as s:
            assert await use_cases.generate_notifications(SqlAdvisoryRepository(s), SqlEntryRepository(s), user_id, household_id, date.today(), fake_push) == 1
        assert pushed == [(user_id, "Soup is spoiled: discard, do not eat")]  # the hard-coded rule-1 text, never generated

        assert (await client.post("/notifications/push/unsubscribe", headers=auth, json={"endpoint": endpoint})).status_code == 204
        assert (await client.get("/notifications/push", headers=auth)).json()["devices"] == 0
    finally:
        await delete_accounts(email)
