"""Web Push: subscription endpoint checks (no SSRF), subscribe / unsubscribe, and reminders handed to the pusher."""

import uuid
from datetime import date, timedelta

import httpx
import pytest
import requests

from app.core.config import settings
from app.core.db import SessionLocal
from app.modules.advisory.application import use_cases
from app.modules.advisory.domain import notifications
from app.modules.advisory.infrastructure import scheduler
from app.modules.advisory.infrastructure.repository import SqlAdvisoryRepository
from app.modules.inventory.infrastructure.repository import SqlEntryRepository
from app.modules.notification.infrastructure import push
from tests.accounts import delete_accounts, sign_up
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
        r = await sign_up(client, {"full_name": "Pu", "email": email, "password": "secret123"})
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
        assert pushed == [(user_id, {"en": "Soup is spoiled: don't eat it, throw it away", "vi": "Soup đã hỏng: đừng ăn, bỏ đi"})]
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
            r = await sign_up(client, {"full_name": "Kitchen", "email": e, "password": "secret123"})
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
        assert await bell(0) == await bell(1) == ["Milk expires tomorrow"]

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
    assert text["vi"] == "Đã hỏng, bỏ đi: Ca · Nên dùng sớm: Dua, Cam, Oi +1 · Sắp hết hạn: Pho"  # no day count for use-soon food
    assert text["en"].startswith("Spoiled, throw out: Ca · Use soon: Dua, Cam, Oi +1")


def test_midnight_tells_only_what_reached_its_day() -> None:
    reached = notifications.just_reached
    assert reached(None, 2) and reached("Fresh", 0)  # two days before, and the day itself
    assert not reached(None, 1) and not reached(None, -1) and not reached(None, None)  # the daily hour's business
    assert not reached("Rotten", 0)  # told when the state was set


async def test_one_unreachable_device_stops_no_push(client: httpx.AsyncClient, monkeypatch: pytest.MonkeyPatch) -> None:  # noqa: F811
    """A network error is not a WebPushException: it is logged and the next device still gets the push. The newest
    MAX_DEVICES subscriptions of a user stay."""
    email = f"p-{uuid.uuid4().hex[:10]}@example.com"
    try:
        r = await sign_up(client, {"full_name": "Pu", "email": email, "password": "secret123"})
        auth = {"Authorization": f"Bearer {r.json()['access_token']}"}
        user_id = uuid.UUID(r.json()["user"]["id"])
        endpoints = [f"https://fcm.googleapis.com/fcm/send/{i}-{uuid.uuid4().hex}" for i in range(push.MAX_DEVICES + 2)]
        for e in endpoints:
            assert (await client.post("/notifications/push/subscriptions", headers=auth, json={"endpoint": e, "keys": KEYS})).status_code == 204
        assert (await client.get("/notifications/push", headers=auth)).json()["devices"] == push.MAX_DEVICES

        sent: list[str] = []

        def webpush(subscription_info: dict[str, object], **_: object) -> None:
            if not sent:
                sent.append("down")
                raise requests.ConnectionError("Name or service not known")
            sent.append(str(subscription_info["endpoint"]))

        monkeypatch.setattr(settings, "vapid_public_key", "public")
        monkeypatch.setattr(settings, "vapid_private_key", "private")
        monkeypatch.setattr(push, "webpush", webpush)
        async with SessionLocal() as s:
            await push.WebPushSender(s)(user_id, {"en": "Milk expires tomorrow", "vi": "Milk hết hạn ngày mai"})
        assert sent[0] == "down" and len(sent) == push.MAX_DEVICES  # every other device still got it
        assert set(sent[1:]) <= set(endpoints[2:])  # the two oldest were dropped
    finally:
        await delete_accounts(email)


async def test_one_failing_user_does_not_stop_the_hourly_reminders(monkeypatch: pytest.MonkeyPatch) -> None:
    broken, fine, kitchen = uuid.uuid4(), uuid.uuid4(), uuid.uuid4()

    async def members(*_: object) -> list[tuple[uuid.UUID, uuid.UUID, int, int]]:
        return [(broken, kitchen, 1, 0), (fine, kitchen, 1, 0)]

    async def generate(advisory: object, entries: object, user_id: uuid.UUID, *_: object, **__: object) -> list[str]:
        if user_id == broken:
            raise requests.Timeout("push service did not answer")
        return ["Milk expires tomorrow"]

    async def no_menu(*_: object) -> dict[uuid.UUID, object]:
        return {}

    monkeypatch.setattr(SqlAdvisoryRepository, "members", members)
    monkeypatch.setattr(scheduler.use_cases, "generate_notifications", generate)
    monkeypatch.setattr(scheduler, "meals_of_food", no_menu)
    assert await scheduler.raise_reminders() == 1  # the user after the failing one was still reminded
