"""The kitchen's week menu (2026-12-12): which food a meal may use, filling the free meals, and the shared API."""

import uuid
from dataclasses import replace
from datetime import date, datetime, timedelta
from decimal import Decimal
from typing import Any

import httpx
import pytest

from app.core.db import SessionLocal
from app.core.exceptions import Unavailable
from app.modules.advisory.domain import cook, notifications, plan
from app.modules.advisory.domain.cook import CookIngredient, Dish
from app.modules.advisory.domain.recipes import Stock
from app.modules.advisory.infrastructure.plan_repository import (
    SqlPlanRepository,
    menu_of,
)
from app.modules.inventory.domain.shopping import converted
from tests.accounts import delete_accounts, sign_up
from tests.test_api_flow import client  # noqa: F401  # the shared HTTP fixture

TODAY = date(2026, 12, 9)  # a Wednesday
TOMATO, EGGS, MILK, FISH = (uuid.uuid4() for _ in range(4))
KITCHEN = cook.Kitchen(
    [Stock(TOMATO, None, "Semi-Fresh", None, "Tomato"), Stock(EGGS, None, "Fresh", 10, "Eggs"), Stock(MILK, None, "Rotten", None, "Milk"), Stock(FISH, None, "Fresh", 1, "Fish")],
    {TOMATO: (Decimal(3), "pcs"), EGGS: (Decimal(4), "pcs"), MILK: (Decimal(1), "l"), FISH: (Decimal(1), "kg")},
)  # fmt: skip


def dish(name: str, *uses: tuple[str, uuid.UUID | None, int, str], minutes: int = 30, breakfast: bool = False) -> Dish:
    return Dish(name, "stirfry", minutes, 2, "", [CookIngredient(n, Decimal(q), u, e) for n, e, q, u in uses], ["Cook"], breakfast=breakfast)


def meal(offset: int, slot: str, d: Dish, cooked: bool = False) -> plan.Meal:
    return plan.Meal(uuid.uuid4(), TODAY + timedelta(days=offset), slot, d, cooked)


def test_amounts_convert_only_within_their_kind() -> None:
    assert converted(Decimal(300), "g", "kg") == Decimal("0.3")
    assert converted(Decimal(2), "l", "ml") == 2000
    assert converted(Decimal(2), None, "pcs") == 2
    assert converted(Decimal(300), "g", "pcs") is None


def test_each_meal_takes_from_what_the_ones_before_leave() -> None:
    omelette = dish("Omelette", ("Eggs", EGGS, 3, "pcs"), ("Milk", MILK, 1, "l"))
    soup = dish("Soup", ("Tomato", TOMATO, 2, "pcs"), ("Fish", FISH, 400, "g"))
    today, tomorrow, later, done = meal(0, "dinner", soup), meal(1, "lunch", omelette), meal(2, "lunch", replace(omelette, name="Again")), meal(0, "lunch", omelette, True)
    laid, left = plan.lay([later, tomorrow, done, today, meal(-1, "dinner", omelette)], KITCHEN, TODAY)
    assert set(laid) == {today.id, tomorrow.id, later.id}  # cooked and past meals take nothing more
    assert [(c.entry_id, c.take) for c in laid[today.id]] == [(TOMATO, 2), (FISH, Decimal("0.4"))]
    assert laid[tomorrow.id][0].take == 3 and laid[later.id][0].take == 1  # one egg left for the third day
    assert laid[tomorrow.id][1].entry_id is None  # spoiled milk is never at home (rule 1)
    assert left[EGGS] == 0 and left[FISH] == Decimal("0.6")

    moved, _ = plan.lay([replace(today, day=TODAY + timedelta(days=2))], KITCHEN, TODAY)
    assert [c.entry_id for c in moved[today.id]] == [None, None]  # use-soon food only today, the fish is past its date


def test_food_no_meal_uses_yet() -> None:
    laid, _ = plan.lay([meal(0, "dinner", dish("Soup", ("Tomato", TOMATO, 2, "pcs")))], KITCHEN, TODAY)
    assert [s.name for s in plan.unplanned(KITCHEN.stock, laid, 4)] == ["Fish"]  # eggs: later; milk: spoiled
    assert [s.name for s in plan.unplanned(KITCHEN.stock, {}, 0)] == ["Tomato"]


def test_yesterdays_meal_nobody_marked() -> None:
    soup = dish("Soup", ("Tomato", TOMATO, 2, "pcs"))
    last, done, old = meal(-1, "dinner", soup), meal(-1, "lunch", soup, True), meal(-2, "dinner", soup)
    late = plan.late([last, done, old, meal(0, "dinner", soup)], KITCHEN, TODAY)
    assert list(late) == [last.id] and late[last.id][0].take == 2


def test_which_meal_uses_a_food() -> None:
    soup, eggs = dish("Soup", ("Tomato", TOMATO, 2, "pcs"), ("Beef", None, 1, "kg")), dish("Omelette", ("Eggs", EGGS, 1, "pcs"))
    dinner, later, again = meal(0, "dinner", soup), meal(1, "lunch", eggs), meal(2, "lunch", eggs)
    menu = [again, later, dinner, meal(-1, "dinner", eggs), meal(0, "breakfast", dish("Pho out"), True)]
    assert plan.meal_by_food(menu, KITCHEN, TODAY) == {TOMATO: dinner, EGGS: later}  # the first one
    assert plan.menu_lines(menu, KITCHEN, TODAY) == [
        "today, breakfast: Pho out (already cooked)",
        "today, dinner: Soup (to buy: Beef)",
        "Thursday 2026-12-10, lunch: Omelette",
        "Friday 2026-12-11, lunch: Omelette",
    ]


def test_a_reminder_names_the_meal() -> None:
    def due(state: str | None, days: int | None) -> notifications.Due:
        found = notifications.due("Tomato", state, days)
        assert found
        return found

    soon = notifications.with_meal(due("Semi-Fresh", None), TODAY, "dinner", "Soup", TODAY)
    assert soon.vi == "Tomato: nên dùng sớm. Đã có bữa tối nay: Soup" and soon.message.endswith("Planned for today's dinner: Soup")
    dated = notifications.with_meal(due(None, 1), TODAY + timedelta(days=1), "lunch", "Soup", TODAY)
    assert dated.vi.endswith("Đã có bữa trưa 10/12: Soup") and dated.message.endswith("Planned for lunch on 10/12: Soup")
    for d in (due("Rotten", None), due(None, -1)):  # to throw away, or to look at first: no meal is named
        assert notifications.with_meal(d, TODAY, "dinner", "Soup", TODAY) == d
    assert notifications.digest([soon, dated])["vi"] == "Nên dùng sớm: Tomato (đã có bữa) · Sắp hết hạn: Tomato (đã có bữa)"


def test_free_meals_from_now_on() -> None:
    monday, sunday = TODAY - timedelta(days=2), TODAY + timedelta(days=4)
    planned = [meal(0, "dinner", dish("Soup"))]
    free = plan.empty_slots(planned, monday, sunday, ["breakfast", "lunch", "dinner"], datetime(2026, 12, 9, 12))
    assert free[0] == (TODAY, "lunch") and len(free) == 1 + 4 * 3  # breakfast is over, dinner is taken
    assert plan.empty_slots(planned, monday, sunday, ["breakfast"], datetime(2026, 12, 9, 7))[0] == (TODAY, "breakfast")


def test_fill_uses_what_spoils_first() -> None:
    left = {e: q for e, (q, _) in KITCHEN.quantities.items()}
    eggs = replace(dish("Fried eggs", ("Eggs", EGGS, 2, "pcs"), minutes=10), saved=True)
    both = dish("Eggs and tomato", ("Eggs", EGGS, 2, "pcs"), ("Tomato", TOMATO, 3, "pcs"))
    fish = dish("Grilled fish", ("Fish", FISH, 1, "kg"))
    shop = dish("Beef stew", ("Beef", None, 500, "g"), ("Carrot", None, 2, "pcs"))
    congee = dish("Congee", ("Rice", None, 100, "g"), breakfast=True)
    free: list[plan.Slot] = [(TODAY, "dinner"), (TODAY + timedelta(days=1), "breakfast"), (TODAY + timedelta(days=1), "dinner"), (TODAY + timedelta(days=2), "dinner")]
    out = plan.fill(free, [shop, eggs, fish, both, congee], KITCHEN, left, {"beef stew"}, TODAY)
    assert {s: d.name for s, d in out.items()} == {
        free[0]: "Eggs and tomato",  # the only day the use-soon tomato may be used
        free[1]: "Fried eggs",  # quick enough for a breakfast
        free[2]: "Grilled fish",  # its last day
    }
    assert left[EGGS] == 0 and free[3] not in out  # nothing half at home is left
    more = plan.fill([free[3]], [congee, shop], KITCHEN, left, set(), TODAY, strict=False)
    assert more[free[3]].name == "Beef stew"  # the AI's dishes may need shopping; a breakfast dish is no dinner


def test_other_number_of_people() -> None:
    doubled = plan.scaled(dish("Soup", ("Tomato", TOMATO, 2, "pcs")), 4)
    assert doubled.servings == 4 and doubled.ingredients[0].quantity == 4


async def test_shared_menu(client: httpx.AsyncClient, monkeypatch: pytest.MonkeyPatch) -> None:  # noqa: F811
    an, binh = (f"p{n}-{uuid.uuid4().hex[:10]}@example.com" for n in "ab")
    today = date.today()
    tomorrow, week_end = today + timedelta(days=1), today + timedelta(days=6)
    asked: list[str] = []
    fail = False

    class Fake:
        async def dishes(self, prompt: str, shown: list[Stock], servings: int) -> list[Dish]:
            asked.append(prompt)
            if fail:
                raise Unavailable("busy")
            n = len(asked)
            first = [CookIngredient(s.name, Decimal(1), "pcs", s.entry_id, usda_name="Tomatoes, red, ripe, raw", grams=120) for s in shown[:1]]
            return [
                Dish(f"Shrimp {n}", "soup", 20, servings, "", [CookIngredient("Shrimp", Decimal(1), "pcs", None)], ["Cook"]),  # a member's allergy
                *(Dish(f"AI {n}.{k}", "soup", 20, servings, "", first or [CookIngredient("Rice", Decimal(1), "pcs", None)], ["Cook"]) for k in range(20)),
            ]

    monkeypatch.setattr("app.modules.advisory.interfaces.cook_router.get_cook_writer", lambda: Fake())

    async def account(name: str, email: str) -> dict[str, str]:
        r = await sign_up(client, {"full_name": name, "email": email, "password": "secret123"})
        return {"Authorization": f"Bearer {r.json()['access_token']}"}

    async def week(auth: dict[str, str], start: date = today, end: date = week_end) -> dict[str, list[dict[str, Any]]]:
        r = await client.get("/cook/plan", headers=auth, params={"start": str(start), "end": str(end)})
        assert r.status_code == 200, r.text
        return r.json()  # type: ignore[no-any-return]

    try:
        a, b = await account("An", an), await account("Binh", binh)
        code = (await client.get("/households/me", headers=a)).json()["invite_code"]
        assert (await client.post("/households/join", headers=b, json={"code": code})).status_code == 200
        assert (await client.patch("/users/me/kitchen-profile", headers=b, json={"allergies": ["shrimp"], "equipment": ["oven"]})).status_code == 200
        # Tools and the number of people are the kitchen's, allergies each person's own (user decision 2026-12-22)
        mine = (await client.get("/users/me/kitchen-profile", headers=a)).json()
        assert mine["equipment"] == ["oven"] and mine["household_size"] == 2 and mine["allergies"] == []
        shelf = next(s["id"] for loc in (await client.get("/storage/locations", headers=a)).json() for s in loc["sections"] if s["name"] == "Upper Shelf")

        async def add(name: str, state: str, quantity: float = 3) -> str:
            body = {"storage_section_id": shelf, "quantity": quantity, "custom_name": name, "unit": "pcs", "freshness_state": state}
            return str((await client.post("/inventory/entries", headers=a, json=body)).json()["id"])

        tomato, milk = await add("Tomato", "Semi-Fresh"), await add("Milk", "Rotten")
        empty = await week(a)
        assert empty["meals"] == [] and [(f["name"], f["due"]) for f in empty["unplanned"]] == [("Tomato", None)]  # no day promised (rule 1)

        # A name typed in, seen by the other member; one source only; not on a past day
        url = f"/cook/plan/{tomorrow}/lunch"
        assert (await client.put(url, headers=a, json={"name": " Eating out "})).status_code == 200
        note = next(m for m in (await week(b))["meals"] if m["day"] == str(tomorrow))
        assert note["name"] == "Eating out" and note["ingredients"] == []
        assert (await client.put(url, headers=a, json={"name": " "})).status_code == 422
        assert (await client.put(f"/cook/plan/{today - timedelta(days=1)}/lunch", headers=a, json={"name": "x"})).status_code == 422
        assert (await client.put(f"/cook/plan/{today + timedelta(days=90)}/lunch", headers=a, json={"name": "x"})).status_code == 422
        assert (await client.put(url, headers=a, json={"idea_id": str(uuid.uuid4())})).status_code == 404
        assert (await client.put(url, headers=a, json={"meal_id": str(uuid.uuid4())})).status_code == 404
        assert (await client.get("/cook/plan", headers=a, params={"start": str(today), "end": str(today - timedelta(days=1))})).status_code == 422

        # A dish of the Cook tab for four people on today's dinner: it takes the use-soon tomato
        idea = (await client.post("/cook/ideas", headers=a, json={"servings": 2})).json()["dishes"][1]
        put = await client.put(f"/cook/plan/{today}/dinner", headers=a, json={"idea_id": idea["id"], "servings": 4})
        dinner = next(m for m in (await week(a))["meals"] if m["day"] == str(today))
        assert put.status_code == 200 and dinner["servings"] == 4
        assert dinner["ingredients"][0]["entry_id"] == tomato and dinner["ingredients"][0]["take"] == 2 and dinner["ingredients"][0]["entry_unit"] == "pcs"
        assert (await week(a))["unplanned"] == []

        # Swapped with tomorrow's lunch: the tomato is not at home for tomorrow. Then back
        assert (await client.patch(f"/cook/plan/{dinner['id']}", headers=b, json={"day": str(tomorrow), "slot": "lunch"})).status_code == 200
        swapped = {(m["day"], m["slot"]): m for m in (await week(a))["meals"]}
        assert swapped[(str(today), "dinner")]["name"] == "Eating out" and swapped[(str(tomorrow), "lunch")]["ingredients"][0]["entry_id"] is None
        assert (await client.patch(f"/cook/plan/{dinner['id']}", headers=b, json={"day": str(today), "slot": "dinner"})).status_code == 200

        # Nobody outside the kitchen reaches it; a note or tomorrow's meal cannot be cooked; spoiled food never
        assert (await client.patch(f"/cook/plan/{uuid.uuid4()}", headers=a, json={"day": str(today), "slot": "lunch"})).status_code == 404
        assert (await client.post(f"/cook/plan/{note['id']}/cooked", headers=a, json={})).status_code == 422
        cooked = f"/cook/plan/{dinner['id']}/cooked"
        assert (await client.post(cooked, headers=b, json={"uses": [{"entry_id": tomato, "quantity": 2}, {"entry_id": milk, "quantity": 1}]})).status_code == 422
        stock = {e["id"]: e["quantity"] for e in (await client.get("/inventory/entries", headers=a)).json()}
        assert stock[tomato] == 3  # all or nothing

        done = await client.post(cooked, headers=b, json={"uses": [{"entry_id": tomato, "quantity": 2}], "portions": 1.5})
        assert done.status_code == 200 and next(m for m in done.json()["meals"] if m["id"] == dinner["id"])["cooked"] is True
        stock = {e["id"]: e["quantity"] for e in (await client.get("/inventory/entries", headers=a)).json()}
        assert stock[tomato] == 1
        meals = (await client.get("/meals", headers=b)).json()["meals"]
        assert meals[0]["dish_name"] == idea["name"] and meals[0]["meal_type"] == "dinner" and meals[0]["ingredients"][0]["grams"] == 180
        assert (await client.get("/meals", headers=a)).json()["meals"] == []  # only the one who tapped

        # The others see who cooked it and log their own portion once, never one that is not cooked
        seen = next(m for m in (await week(a))["meals"] if m["id"] == dinner["id"])
        assert seen["cooked_by"] == "Binh" and seen["eaten"] is False
        assert next(m for m in (await week(b))["meals"] if m["id"] == dinner["id"])["eaten"] is True
        ate = f"/cook/plan/{dinner['id']}/ate"
        assert (await client.post(ate, headers=b, json={})).status_code == 409  # logged on cooking
        assert (await client.post(f"/cook/plan/{note['id']}/ate", headers=a, json={})).status_code == 422
        assert (await client.post(f"/cook/plan/{uuid.uuid4()}/ate", headers=a, json={})).status_code == 404
        logged = await client.post(ate, headers=a, json={"portions": 0.5})
        assert logged.status_code == 200 and next(m for m in logged.json()["meals"] if m["id"] == dinner["id"])["eaten"] is True
        portion = (await client.get("/meals", headers=a)).json()["meals"]
        assert [(m["dish_name"], m["meal_type"], m["ingredients"][0]["grams"]) for m in portion] == [(idea["name"], "dinner", 60)]
        assert (await client.post(ate, headers=a, json={})).status_code == 409

        # A dish with something a member is allergic to: asked first, then placed with a warning
        fourth = f"/cook/plan/{today + timedelta(days=3)}/lunch"
        refused = await client.put(fourth, headers=a, json={"name": "Shrimp noodles"})
        assert refused.status_code == 409 and refused.json() == {"code": "allergic", "detail": "Binh (shrimp)"}
        placed = (await client.put(fourth, headers=a, json={"name": "Shrimp noodles", "allow_allergens": True})).json()
        warned = next(m for m in placed["meals"] if m["name"] == "Shrimp noodles")
        assert [(w["name"], w["allergy"]) for w in warned["allergies"]] == [("Binh", "shrimp")]
        assert (await client.delete(f"/cook/plan/{warned['id']}", headers=a)).status_code == 204
        assert (await client.post(cooked, headers=a, json={})).status_code == 409
        assert (await client.patch(f"/cook/plan/{dinner['id']}", headers=a, json={"day": str(tomorrow), "slot": "lunch"})).status_code == 409
        assert (await client.patch(f"/cook/plan/{note['id']}", headers=a, json={"day": str(today), "slot": "dinner"})).status_code == 409
        assert (await client.put(f"/cook/plan/{today}/dinner", headers=a, json={"name": "x"})).status_code == 409
        assert (await client.delete(f"/cook/plan/{dinner['id']}", headers=a)).status_code == 409

        # The calendar's past: what was used, what was thrown away
        assert (await client.post(f"/inventory/entries/{milk}/discard", headers=a, json={"quantity_used": 3})).status_code == 200
        days = (await client.get("/advisory/calendar", headers=a, params={"month": today.strftime("%Y-%m")})).json()["days"]
        now = next(d for d in days if d["day"] == str(today))
        assert now["used"] == [{"name": "Tomato", "reason": idea["name"]}] and now["discarded"] == [{"name": "Milk", "reason": None}]

        # Eaten before: planned again for two
        eaten = (await client.get("/cook/eaten", headers=b)).json()
        assert [e["name"] for e in eaten] == [idea["name"]]
        third = today + timedelta(days=2)
        assert (await client.put(f"/cook/plan/{third}/dinner", headers=b, json={"meal_id": eaten[0]["meal_id"], "servings": 2})).status_code == 200
        again = next(m for m in (await week(a))["meals"] if m["day"] == str(third))
        assert again["ingredients"][0]["quantity"] == 360 and again["minutes"] == 0

        # One AI dish for a meal, around a food; the allergy of another member is kept out
        eggs = await add("Eggs", "Fresh")
        one = await client.post(f"/cook/plan/{tomorrow}/lunch/ai", headers=a, json={"entry_id": eggs})
        assert one.status_code == 200 and "uses Eggs" in asked[-1] and "Tomato" not in asked[-1].split("Kitchen (")[1]
        assert next(m for m in (await week(a))["meals"] if (m["day"], m["slot"]) == (str(tomorrow), "lunch"))["name"].startswith("AI ")
        assert (await client.post(f"/cook/plan/{tomorrow}/lunch/ai", headers=a, json={"entry_id": tomato})).status_code == 422  # use soon: only today
        assert (await client.delete(f"/cook/plan/{again['id']}", headers=b)).status_code == 204
        assert (await client.delete(f"/cook/plan/{again['id']}", headers=b)).status_code == 404

        # Arrange the dinners: own dishes, then one AI call for the rest; meals already there are left alone
        calls = len(asked)
        body = {"start": str(today), "end": str(week_end), "slots": ["dinner"]}
        got = (await client.post("/cook/plan/arrange", headers=a, json=body)).json()
        assert got["filled"] == 6 and got["empty"] == 0 and got["ai"] == "used" and len(asked) == calls + 1
        assert not any(m["name"].startswith("Shrimp") for m in got["meals"])
        assert (await client.post("/cook/plan/arrange", headers=a, json=body)).json()["ai"] == "not_needed"
        assert (await client.post("/cook/plan/arrange", headers=a, json={**body, "end": str(today + timedelta(days=7))})).status_code == 422
        fail = True
        assert (await client.post("/cook/plan/arrange", headers=b, json={**body, "start": str(tomorrow), "slots": ["breakfast"]})).status_code == 503
        # Two dishes of their own go in even though the AI is down
        fail = False
        assert (await client.post(f"/inventory/entries/{tomato}/consume", headers=b, json={"quantity_used": 1})).status_code == 200
        await add("Apple", "Fresh", 2)
        assert (await client.post("/cook/ideas", headers=b, json={})).status_code == 200
        fail = True
        half = (await client.post("/cook/plan/arrange", headers=b, json={**body, "start": str(tomorrow), "slots": ["lunch"]})).json()
        assert half["ai"] == "failed" and half["filled"] == 2 and half["empty"] > 0
    finally:
        await delete_accounts(an, binh)


async def test_yesterdays_dinner_confirmed_the_morning_after(client: httpx.AsyncClient) -> None:  # noqa: F811
    email = f"late-{uuid.uuid4().hex[:10]}@example.com"
    today = date.today()
    yesterday = today - timedelta(days=1)
    try:
        r = await sign_up(client, {"full_name": "La", "email": email, "password": "secret123"})
        auth = {"Authorization": f"Bearer {r.json()['access_token']}"}
        user_id, household_id = uuid.UUID(r.json()["user"]["id"]), uuid.UUID(r.json()["user"]["household_id"])
        shelf = (await client.get("/storage/locations", headers=auth)).json()[0]["sections"][0]["id"]

        async def add(name: str, days: int) -> str:
            body = {"storage_section_id": shelf, "quantity": 3, "custom_name": name, "unit": "pcs", "expiry_date": str(today + timedelta(days=days))}
            return str((await client.post("/inventory/entries", headers=auth, json=body)).json()["id"])

        tomato = await add("Tomato", 20)
        soup = Dish("Soup", "soup", 20, 2, "", [CookIngredient("Tomato", Decimal(2), "pcs", uuid.UUID(tomato), grams=120)], ["Cook"])
        async with SessionLocal() as s:
            repo = SqlPlanRepository(s, household_id)
            for day, slot in ((yesterday, "dinner"), (yesterday, "lunch"), (yesterday - timedelta(days=1), "dinner"), (today, "dinner")):
                assert await repo.put(user_id, (day, slot), soup)
            await repo.commit()

        async def week() -> dict[tuple[str, str], dict[str, Any]]:
            params = {"start": str(yesterday - timedelta(days=1)), "end": str(today)}
            return {(m["day"], m["slot"]): m for m in (await client.get("/cook/plan", headers=auth, params=params)).json()["meals"]}

        menu = await week()
        dinner, lunch, old = menu[(str(yesterday), "dinner")], menu[(str(yesterday), "lunch")], menu[(str(yesterday - timedelta(days=1)), "dinner")]
        assert dinner["ingredients"][0]["entry_id"] == tomato and dinner["ingredients"][0]["take"] == 2
        assert old["ingredients"][0]["entry_id"] is None  # too long ago to ask about
        body = {"uses": [{"entry_id": tomato, "quantity": 2}], "portions": 1}
        assert (await client.post(f"/cook/plan/{old['id']}/cooked", headers=auth, json=body)).status_code == 422
        assert (await client.delete(f"/cook/plan/{old['id']}", headers=auth)).status_code == 422
        assert (await client.post(f"/cook/plan/{dinner['id']}/cooked", headers=auth, json=body)).status_code == 200
        assert (await client.get("/meals", headers=auth, params={"day": str(yesterday)})).json()["meals"][0]["dish_name"] == "Soup"  # on its own day
        assert (await client.delete(f"/cook/plan/{lunch['id']}", headers=auth)).status_code == 204  # "not cooked"
        assert {k for k in await week()} == {(old["day"], "dinner"), (str(yesterday), "dinner"), (str(today), "dinner")}

        # Today's dinner is named in the reminder of the food it uses, and the assistant knows it
        milk = await add("Milk", 1)
        assert milk
        await client.patch(f"/inventory/entries/{tomato}", headers=auth, json={"freshness_state": "Semi-Fresh"})
        bell = [n["message"] for n in (await client.get("/advisory/notifications", headers=auth)).json()]
        assert any("Tomato" in m and m.endswith("Planned for today's dinner: Soup") for m in bell)
        assert any(m == "Milk expires tomorrow" for m in bell)
        async with SessionLocal() as s:
            assert await menu_of(s, household_id) == ["today, dinner: Soup"]
    finally:
        await delete_accounts(email)
