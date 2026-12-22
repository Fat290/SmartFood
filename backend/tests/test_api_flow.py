"""End-to-end over HTTP against the dev database (docker compose up -d postgres). Skipped when it is not running."""

import uuid
from collections.abc import AsyncIterator

import httpx
import pytest
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.core.db import SessionLocal
from app.main import app
from tests.accounts import SENT, delete_accounts, sign_up


async def _db_up() -> bool:
    try:
        async with SessionLocal() as s:
            await s.execute(text("SELECT 1"))
        return True
    except (OSError, SQLAlchemyError):  # connection refused or auth failure: no dev DB here
        return False


@pytest.fixture
async def client() -> AsyncIterator[httpx.AsyncClient]:
    if not await _db_up():
        pytest.skip("Postgres is not running")
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test/api/v1") as c:
        yield c


async def test_register_stock_consume_discard_summary(client: httpx.AsyncClient) -> None:
    email = f"test-{uuid.uuid4().hex[:10]}@example.com"
    try:
        r = await sign_up(client, {"full_name": "Test", "email": email, "password": "secret123"})
        assert r.status_code == 200, r.text
        auth = {"Authorization": f"Bearer {r.json()['access_token']}"}

        assert (await client.post("/auth/login", json={"email": email, "password": "wrong-pass"})).status_code == 401
        # Signing up again answers the same; the owner gets a notice, nobody gets a code
        r = await client.post("/auth/register", json={"full_name": "Te", "email": email, "password": "other-pass1"})
        assert r.status_code == 202 and SENT[-1][:2] == (email, "exists")

        # A new account gets the default Refrigerator and Pantry
        locations = (await client.get("/storage/locations", headers=auth)).json()
        assert sorted(loc["name"] for loc in locations) == ["Pantry", "Refrigerator"]
        sections = {s["name"]: s for loc in locations for s in loc["sections"]}
        assert sections["Freezer"]["zone"] == "Freezer" and sections["Dry Rack"]["zone"] == "Pantry"

        r = await client.post(
            "/inventory/entries",
            headers=auth,
            json={"storage_section_id": sections["Upper Shelf"]["id"], "quantity": 3, "custom_name": "Soup", "unit": "pcs", "freshness_state": "Semi-Fresh"},
        )
        assert r.status_code == 201, r.text
        soup = r.json()
        assert soup["zone"] == "Fridge" and soup["advice"] == "Use soon" and soup["days_left"] is None  # rule 1

        r = await client.post(f"/inventory/entries/{soup['id']}/consume", headers=auth, json={"quantity_used": 1})
        assert r.json()["quantity"] == 2 and r.json()["status"] == "active"
        r = await client.post(f"/inventory/entries/{soup['id']}/consume", headers=auth, json={"quantity_used": 5})
        assert r.status_code == 422 and r.json()["code"] == "invalid_input"
        r = await client.post(f"/inventory/entries/{soup['id']}/discard", headers=auth, json={"quantity_used": 2, "reason": "spoiled"})
        assert r.json()["status"] == "discarded" and r.json()["quantity"] == 0

        assert (await client.get("/inventory/entries", headers=auth)).json() == []  # default lists active only
        summary = (await client.get("/inventory/summary", headers=auth)).json()
        assert summary["total_items"] == 0 and summary["freshness_score"] is None
        assert summary["last_7_days"][-1]["used"] == 1 and summary["last_7_days"][-1]["discarded"] == 1
        assert len(summary["last_30_days"]) == 30 and summary["last_30_days"][-7:] == summary["last_7_days"]

        # The shared kitchen's feed: newest first, with who did it, and each person's counts
        feed = (await client.get("/inventory/activity", headers=auth)).json()
        assert [(e["kind"], e["name"], e["by"]) for e in feed["events"]] == [(k, "Soup", "Test") for k in ("discarded", "used", "added")]
        assert feed["events"][0]["quantity"] == 2 and feed["events"][2]["quantity"] is None
        assert [(m["added"], m["used"], m["discarded"]) for m in feed["members"]] == [(1, 1, 1)]

        r = await client.patch("/users/me/kitchen-profile", headers=auth, json={"equipment": ["pan", "hob"]})
        assert r.json()["equipment"] == ["pan", "hob"] and r.json()["household_size"] == 1  # the members, until set
        assert (await client.patch("/users/me/kitchen-profile", headers=auth, json={"equipment": ["laser"]})).status_code == 422

        # Another user's section is invisible (no cookie: the request without a token is the dev-fallback demo user)
        client.cookies.clear()
        demo_sections = [s["id"] for loc in (await client.get("/storage/locations")).json() for s in loc["sections"]]
        if demo_sections:  # dev fallback on and demo seeded
            r = await client.post("/inventory/entries", headers=auth, json={"storage_section_id": demo_sections[0], "quantity": 1, "custom_name": "x", "unit": "pcs"})
            assert r.status_code == 404
    finally:
        await delete_accounts(email)


async def test_health(client: httpx.AsyncClient) -> None:
    assert (await client.get("/health")).json() == {"status": "ok"}
