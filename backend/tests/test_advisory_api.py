"""Advisory, recipes and the kitchen assistant over HTTP on the dev database, with a FoodKeeper fixture and a fake
assistant model that calls the real tools (no Gemini)."""

import json
import uuid
from collections.abc import AsyncIterator
from datetime import date, timedelta
from typing import Any, ClassVar

import httpx
import pytest
from sqlalchemy import select, text
from sqlalchemy.exc import SQLAlchemyError

from app.core.db import SessionLocal
from app.main import app
from app.modules.advisory.application import use_cases
from app.modules.advisory.application.assistant import ToolCall
from app.modules.advisory.infrastructure import ai, foodkeeper
from app.modules.advisory.infrastructure.repository import SqlAdvisoryRepository
from app.modules.advisory.interfaces import assistant_router
from app.modules.inventory.infrastructure.models import FoodItem
from app.modules.inventory.infrastructure.repository import SqlEntryRepository
from tests.accounts import delete_accounts
from tests.test_advisory_rules import FOODKEEPER


class FakeAssistant:
    """Looks things up like the real model would, then writes a reply with one uncited figure (to be removed)."""

    seen: ClassVar[dict[str, Any]] = {}

    async def run(self, system: str, history: list[tuple[str, str]], tools: list[dict[str, Any]], call: ToolCall) -> AsyncIterator[tuple[str, str]]:
        FakeAssistant.seen = {"system": system, "history": history, "results": {}}
        steps: tuple[tuple[str, dict[str, Any]], ...] = (
            ("get_kitchen", {}),
            ("lookup_storage", {"food": "tomato"}),
            ("lookup_storage", {"food": "milk"}),
            ("propose_shopping_items", {"items": ["Milk", " milk ", ""]}),
            ("propose_profile_update", {"allergies": ["shrimp"]}),
        )
        for name, args in steps:
            yield "tool", name
            FakeAssistant.seen["results"][f"{name}:{args.get('food', '')}"] = await call(name, args)
        for piece in ("You have tomatoes and milk [1]. ", "Tomatoes keep 1-2 weeks in the fridge [2]. ", "A tomato has 22 kcal."):
            yield "delta", piece


def events(body: str) -> list[dict[str, Any]]:
    return [json.loads(line[5:]) for line in body.splitlines() if line.startswith("data:")]


@pytest.fixture
async def client(monkeypatch: pytest.MonkeyPatch) -> AsyncIterator[httpx.AsyncClient]:
    try:
        async with SessionLocal() as s:
            await s.execute(text("SELECT 1"))
            if not await s.scalar(select(FoodItem.id).where(FoodItem.name == "Tomato")):
                pytest.skip("Run scripts.seed_data first")
    except (OSError, SQLAlchemyError):
        pytest.skip("Postgres is not running")
    monkeypatch.setattr(foodkeeper, "records", lambda: tuple(foodkeeper.parse(FOODKEEPER)))
    monkeypatch.setattr(ai, "get_embedder", lambda: None)
    monkeypatch.setattr(assistant_router, "get_assistant", FakeAssistant)
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test/api/v1") as c:
        yield c


async def test_shelf_life_calendar_reminders_recipes_assistant(client: httpx.AsyncClient) -> None:
    email, other = f"adv-{uuid.uuid4().hex[:10]}@example.com", f"adv2-{uuid.uuid4().hex[:10]}@example.com"
    try:
        r = await client.post("/auth/register", json={"full_name": "Adv", "email": email, "password": "secret123"})
        auth = {"Authorization": f"Bearer {r.json()['access_token']}"}
        user_id = uuid.UUID(r.json()["user"]["id"])
        household_id = uuid.UUID(r.json()["user"]["household_id"])
        sections = {s["name"]: s["id"] for loc in (await client.get("/storage/locations", headers=auth)).json() for s in loc["sections"]}
        foods = {f["name"]: f["id"] for f in (await client.get("/catalog/items")).json()}
        bought = (date.today() - timedelta(days=2)).isoformat()

        async def add(food: str, state: str | None, section: str = "Upper Shelf") -> dict[str, str]:
            body = {"food_item_id": foods[food], "storage_section_id": sections[section], "quantity": 2, "purchase_date": bought, "freshness_state": state}
            res = await client.post("/inventory/entries", headers=auth, json=body)
            assert res.status_code == 201, res.text
            return res.json()

        tomato = await add("Tomato", "Fresh")
        await add("Eggs", "Fresh")
        await add("Banana", "Semi-Fresh", "Dry Rack")
        milk = await add("Milk", "Rotten")

        preds = {p["name"]: p for p in (await client.post("/advisory/predictions/calculate", headers=auth, json={})).json()}
        assert preds["Tomato"]["method"] == "foodkeeper_rule" and preds["Tomato"]["remaining_days"] == 5  # 1 week from purchase
        assert preds["Banana"]["use_by"] is None and preds["Milk"]["remaining_days"] is None  # rule 1

        # Preservation Inspector: FoodKeeper by zone, read-only; spoiled milk gets its advice and no storage time
        advice = (await client.get(f"/advisory/entries/{tomato['id']}/storage", headers=auth)).json()
        assert advice["record"] == "Tomatoes" and [z["zone"] for z in advice["zones"]] == ["Fridge", "Pantry", "Freezer"]
        assert advice["zones"][0]["window"] == "1-2 Weeks" and advice["zones"][2]["window"] == "2 Months"
        spoiled = (await client.get(f"/advisory/entries/{milk['id']}/storage", headers=auth)).json()
        assert spoiled["zones"] == [] and spoiled["advice"] == "Discard, do not eat"
        assert (await client.get(f"/advisory/entries/{uuid.uuid4()}/storage", headers=auth)).status_code == 404

        month = tomato["expiry_date"][:7]
        cal = (await client.get(f"/advisory/calendar?month={month}", headers=auth)).json()
        assert any(e["name"] == "Tomato" for d in cal["days"] for e in d["entries"])
        now = (await client.get(f"/advisory/calendar?month={date.today():%Y-%m}", headers=auth)).json()
        on_today = {e["name"] for d in now["days"] if d["day"] == date.today().isoformat() for e in d["entries"]}
        assert {"Banana", "Milk"} <= on_today  # Use soon and Spoiled sit on today (rule 1)
        assert (await client.get("/advisory/calendar?month=2026-13", headers=auth)).status_code == 422

        async with SessionLocal() as s:
            repo, entries = SqlAdvisoryRepository(s), SqlEntryRepository(s)
            assert await use_cases.generate_notifications(repo, entries, user_id, household_id, date.today()) >= 2
            assert await use_cases.generate_notifications(repo, entries, user_id, household_id, date.today()) == 0  # once a day
        notes = (await client.get("/advisory/notifications?unread_only=true", headers=auth)).json()
        spoiled = next(n for n in notes if n["type"] == "spoilage_alert")
        assert spoiled["message"] == "Milk is spoiled: discard, do not eat"
        assert (await client.patch(f"/advisory/notifications/{spoiled['id']}/read", headers=auth)).json()["is_read"]
        still = len((await client.get("/advisory/notifications?unread_only=true", headers=auth)).json())
        assert still >= 1 and (await client.post("/advisory/notifications/read-all", headers=auth)).json() == still
        assert (await client.get("/advisory/notifications?unread_only=true", headers=auth)).json() == []

        r = await client.post("/recipes/suggest", headers=auth, json={"available_equipment": ["pan", "hob"], "cuisine_style": [], "servings": 4})
        names = [s["name"] for s in r.json()]
        assert r.status_code == 200 and names, r.text
        assert all("Milk" not in [i["name"] for i in s["matched_ingredients"]] for s in r.json())  # Rotten never counts
        r = await client.post("/recipes/plan", headers=auth, json={"available_equipment": ["pan", "hob"], "days": 3})
        week = r.json()
        assert r.status_code == 200 and len(week["days"]) == 3 and week["days"][0]["day"] == date.today().isoformat(), r.text
        planned = [d["meal"] for d in week["days"] if d["meal"]]
        assert len({m["recipe_id"] for m in planned}) == len(planned)  # each recipe once
        assert all("Milk" not in [i["name"] for i in m["matched_ingredients"]] for m in planned)  # Rotten never counts
        assert (await client.post("/recipes/plan", headers=auth, json={"days": 8})).status_code == 422

        # Kitchen assistant: a conversation, one streamed reply built from the real tools
        convo = (await client.post("/assistant/conversations", headers=auth)).json()
        question = "What's in my fridge and how long does it keep?"
        r = await client.post(f"/assistant/conversations/{convo['id']}/messages", headers=auth, json={"text": question})
        assert r.status_code == 200 and r.headers["content-type"].startswith("text/event-stream"), r.text
        stream = events(r.text)
        assert [e["tool"] for e in stream if e["type"] == "tool"][:3] == ["get_kitchen", "lookup_storage", "lookup_storage"]
        done = stream[-1]
        assert done["type"] == "done" and done["removed"] == 1  # "A tomato has 22 kcal." had no FoodData Central source
        reply = done["message"]
        assert reply["content"] == "You have tomatoes and milk [1]. Tomatoes keep 1-2 weeks in the fridge [2]."
        assert [(x["index"], x["kind"], x["ref"]) for x in reply["sources"]] == [(1, "kitchen", "kitchen"), (2, "foodkeeper", "foodkeeper:1")]
        # Rule 1: the kitchen source is built from the stored states, spoiled and use-soon food without a day count,
        # and spoiled milk gets no FoodKeeper record (its storage days) but the fixed notice
        kitchen = reply["sources"][0]["content"]
        assert "Milk (Fridge): spoiled, advice: Discard, do not eat" in kitchen
        assert "Banana (Pantry): fairly fresh, advice: Use soon (no day count)" in kitchen
        milk = FakeAssistant.seen["results"]["lookup_storage:milk"]
        assert "USDA FoodKeeper" not in milk and "no storage time" in milk
        assert reply["notices"] == [{"food": "Milk", "state": "Rotten"}]
        assert reply["actions"] == [
            {"type": "shopping", "items": ["Milk"], "changes": None},
            {"type": "profile", "items": [], "changes": {"allergies": ["shrimp"], "diet": [], "goals": []}},
        ]  # proposals only: nothing was written
        assert (await client.get("/shopping/items", headers=auth)).json() == []
        assert done["title"] == question

        # The next message sees the whole conversation, old citations stripped; the history is stored in order
        await client.post(f"/assistant/conversations/{convo['id']}/messages", headers=auth, json={"text": "And the eggs?"})
        plain = "You have tomatoes and milk. Tomatoes keep 1-2 weeks in the fridge."
        assert FakeAssistant.seen["history"][-3:] == [("user", question), ("assistant", plain), ("user", "And the eggs?")]
        detail = (await client.get(f"/assistant/conversations/{convo['id']}", headers=auth)).json()
        assert [m["role"] for m in detail["messages"]] == ["user", "assistant", "user", "assistant"]
        assert [c["id"] for c in (await client.get("/assistant/conversations", headers=auth)).json()] == [convo["id"]]

        # Private to its user: another account gets a 404, before any streaming starts
        r2 = await client.post("/auth/register", json={"full_name": "Other", "email": other, "password": "secret123"})
        intruder = {"Authorization": f"Bearer {r2.json()['access_token']}"}
        assert (await client.get(f"/assistant/conversations/{convo['id']}", headers=intruder)).status_code == 404
        assert (await client.post(f"/assistant/conversations/{convo['id']}/messages", headers=intruder, json={"text": "hi"})).status_code == 404
        assert (await client.delete(f"/assistant/conversations/{convo['id']}", headers=auth)).status_code == 204
        assert (await client.get(f"/assistant/conversations/{convo['id']}", headers=auth)).status_code == 404
    finally:
        await delete_accounts(email, other)
