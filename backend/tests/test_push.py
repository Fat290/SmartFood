"""Web Push: subscription endpoint checks (no SSRF), subscribe / unsubscribe, and reminders handed to the pusher."""

import uuid
from datetime import date, timedelta

import httpx
import pytest

from app.core.db import SessionLocal
from app.modules.advisory.application import use_cases
from app.modules.advisory.domain import notifications
from app.modules.advisory.infrastructure import scheduler
from app.modules.advisory.infrastructure.repository import SqlAdvisoryRepository
from app.modules.inventory.infrastructure.repository import SqlEntryRepository
from tests.accounts import delete_accounts
from tests.test_api_flow import client  # noqa: F401  # the shared HTTP fixture

KEYS = {"p256dh": "B" + "x" * 86, "auth": "a" * 22}


Pushed = list[tuple[uuid.UUID, dict[str, str]]]


@pytest.fixture
def pushed(monkeypatch: pytest.MonkeyPatch) -> Pushed:
    """What the instant reminders hand to the push service, which is never really called."""
    out: Pushed = []

    class Sender:
        def __init__(self, session: object) -> None: ...

        async def __call__(self, user_id: uuid.UUID, message: dict[str, str]) -> None:
            out.append((user_id, message))

    monkeypatch.setattr(scheduler, "WebPushSender", Sender)
    return out


async def test_push_subscriptions_and_reminders(client: httpx.AsyncClient, pushed: Pushed) -> None:  # noqa: F811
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
        # Told at once, in the hard-coded rule-1 text, never generated; the daily run then has nothing left to say
        assert pushed == [(user_id, {"en": "Soup is spoiled: discard, do not eat", "vi": "Soup đã hỏng: nên bỏ, không ăn"})]
        async with SessionLocal() as s:
            assert await use_cases.generate_notifications(SqlAdvisoryRepository(s), SqlEntryRepository(s), user_id, household_id, date.today()) == []

        assert (await client.post("/notifications/push/unsubscribe", headers=auth, json={"endpoint": endpoint})).status_code == 204
        assert (await client.get("/notifications/push", headers=auth)).json()["devices"] == 0
    finally:
        await delete_accounts(email)


async def test_food_just_added_or_changed_is_told_at_once(
    client: httpx.AsyncClient,  # noqa: F811
    pushed: Pushed,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """User decisions 2026-12-11: the push goes to the person who did it, the bell of everyone in the kitchen shows it."""
    published: list[str] = []
    real = scheduler.events.publish

    def publish(household: uuid.UUID, by: uuid.UUID, area: scheduler.events.Area, action: str, name: str | None = None, count: int | None = None) -> None:
        published.append(action)
        real(household, by, area, action, name, count)

    monkeypatch.setattr(scheduler.events, "publish", publish)
    tag = uuid.uuid4().hex[:8]
    emails = [f"actor-{tag}@example.com", f"other-{tag}@example.com"]
    try:
        auths, ids = [], []
        for e in emails:
            r = await client.post("/auth/register", json={"full_name": "Kitchen", "email": e, "password": "secret123"})
            auths.append({"Authorization": f"Bearer {r.json()['access_token']}"})
            ids.append(uuid.UUID(r.json()["user"]["id"]))
        code = (await client.get("/households/me", headers=auths[0])).json()["invite_code"]
        await client.post("/households/join", headers=auths[1], json={"code": code})
        shelf = next(s["id"] for loc in (await client.get("/storage/locations", headers=auths[0])).json() for s in loc["sections"])

        async def add(name: str, days: int) -> str:
            body = {"storage_section_id": shelf, "quantity": 1, "custom_name": name, "unit": "pcs", "expiry_date": str(date.today() + timedelta(days=days))}
            r = await client.post("/inventory/entries", headers=auths[0], json=body)
            assert r.status_code == 201, r.text
            return str(r.json()["id"])

        async def bell(who: int) -> list[str]:
            return [n["message"] for n in (await client.get("/advisory/notifications", headers=auths[who])).json()]

        rice = await add("Rice", 30)
        assert pushed == [] and await bell(1) == []  # a month left: nothing to say
        assert "reminded" not in published  # nor a second reload of every open app
        await add("Milk", 1)
        assert [(u, m["vi"]) for u, m in pushed] == [(ids[0], "Milk hết hạn ngày mai")] and published.count("reminded") == 1
        assert await bell(0) == await bell(1) == ["Milk reaches its best-before date tomorrow"]

        await client.patch(f"/inventory/entries/{rice}", headers=auths[0], json={"quantity": 2})
        assert len(pushed) == 1  # neither its state nor its date changed
        await client.patch(f"/inventory/entries/{rice}", headers=auths[0], json={"freshness_state": "Semi-Fresh"})
        assert [m["vi"] for _, m in pushed[1:]] == ["Rice: nên dùng sớm"]
        await client.patch(f"/inventory/entries/{rice}", headers=auths[0], json={"freshness_state": "Semi-Fresh"})
        assert len(pushed) == 2  # told once a day
    finally:
        await delete_accounts(*emails)


def test_one_push_for_everything_found_at_once() -> None:
    dues = [d for name, state, left in (("Pho", None, 1), ("Ca", "Rotten", None), ("Dua", "Semi-Fresh", None), ("Cam", "Semi-Fresh", None), ("Oi", "Semi-Fresh", None), ("Mit", "Semi-Fresh", None)) if (d := notifications.due(name, state, left))]
    text = notifications.digest(dues)
    assert text["vi"] == "Đã hỏng, nên bỏ: Ca · Nên dùng sớm: Dua, Cam, Oi +1 · Sắp hết hạn: Pho"  # no day count for use-soon food
    assert text["en"].startswith("Spoiled, throw away: Ca · Use soon: Dua, Cam, Oi +1")


def test_midnight_tells_only_what_reached_its_day() -> None:
    reached = notifications.just_reached
    assert reached(None, 2) and reached("Fresh", 0)  # two days before, and the day itself
    assert not reached(None, 1) and not reached(None, -1) and not reached(None, None)  # the daily hour's business
    assert not reached("Rotten", 0)  # told when the state was set
