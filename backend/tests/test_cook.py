"""Cook tab (2026-12-05): AI dishes from the kitchen, checked by code; spoiled food is never an ingredient."""

import uuid
from dataclasses import replace
from decimal import Decimal

import httpx
import pytest

from app.modules.advisory.domain import cook
from app.modules.advisory.domain.cook import CookIngredient, Dish
from app.modules.advisory.domain.recipes import Stock
from tests.accounts import delete_accounts
from tests.test_api_flow import client  # noqa: F401  # the shared HTTP fixture

TOMATO, EGGS, MILK = (uuid.uuid4() for _ in range(3))
STOCK = [
    Stock(TOMATO, None, "Semi-Fresh", None, "Cà chua"),
    Stock(EGGS, None, "Fresh", 10, "Trứng"),
    Stock(MILK, None, "Rotten", None, "Sữa"),
]


def dish(name: str, *uses: tuple[str, uuid.UUID | None], summary: str = "") -> Dish:
    return Dish(name, "stirfry", 20, 2, summary, [CookIngredient(label, Decimal(1), "pcs", e) for label, e in uses], ["Nấu"])


def test_spoiled_food_is_never_an_ingredient() -> None:
    shown = cook.usable(STOCK)
    assert [s.name for s in shown] == ["Cà chua", "Trứng"]  # the model never sees the spoiled milk; use-soon first
    raw = [
        dish("Trứng sữa", ("Trứng", EGGS), ("Sữa", MILK)),  # points at the spoiled milk anyway
        dish("Bánh sữa", ("Sữa", MILK)),  # only spoiled food from the kitchen: nothing usable left
        dish("Gỏi tôm", ("Tôm", None), ("Cà chua", TOMATO)),  # allergen
        dish("Trứng xào cà chua", ("Trứng", EGGS), ("Cà chua", TOMATO), summary="Giàu protein, 300 kcal"),
        dish("trứng xào cà chua", ("Trứng", EGGS)),  # same name again
    ]
    out = cook.clean(raw, shown, ["tôm"], set())
    assert [d.name for d in out] == ["Trứng sữa", "Trứng xào cà chua"]
    assert out[0].ingredients[1].entry_id is None  # the milk becomes one to buy, never taken from the fridge
    assert out[1].summary == ""  # a nutrition claim from the model never reaches the user

    # Later the tomato spoils and the eggs are used up: neither counts as at home any more
    later = cook.Kitchen([replace(STOCK[0], freshness="Rotten"), Stock(uuid.uuid4(), None, "Fresh", 7, "trứng")])
    checked = cook.check(out[1], later)
    assert checked[0].entry_id == later.stock[1].entry_id  # eggs bought again: matched by name
    assert checked[1].entry_id is None  # the spoiled tomato is not used
    assert cook.stock_key(STOCK) != cook.stock_key([replace(STOCK[0], freshness="Rotten"), *STOCK[1:]])


def test_week_puts_use_soon_food_today() -> None:
    eggs_only = replace(dish("Trứng chiên", ("Trứng", EGGS)), id=uuid.uuid4())
    with_tomato = replace(dish("Trứng xào cà chua", ("Trứng", EGGS), ("Cà chua", TOMATO)), id=uuid.uuid4())
    days, left = cook.week([eggs_only, with_tomato], cook.Kitchen(STOCK))
    assert days[0] is not None and days[0].name == "Trứng xào cà chua"  # the Semi-Fresh tomato goes today
    assert all(d is None for d in days[1:])  # the eggs fed today's dinner; a second dish has nothing left
    assert left == []


async def test_ideas_saved_and_week(client: httpx.AsyncClient, monkeypatch: pytest.MonkeyPatch) -> None:  # noqa: F811
    email = f"c-{uuid.uuid4().hex[:10]}@example.com"
    prompts: list[str] = []

    class Fake:
        async def dishes(self, prompt: str, shown: list[Stock], servings: int) -> list[Dish]:
            prompts.append(prompt)
            n = len(prompts)
            return [
                Dish(f"Món {n}a", "soup", 15, servings, "", [CookIngredient(s.name, Decimal(1), "pcs", s.entry_id, usda_name="Tomatoes, red, ripe, raw", grams=120) for s in shown], ["Nấu"]),
                Dish(f"Món {n}c", "soup", 50, servings, "", [CookIngredient(shown[0].name, Decimal(1), "pcs", shown[0].entry_id)], ["Nấu"]),  # slow
                Dish(f"Món {n}b", "bogus", 999, servings, "", [CookIngredient("Thịt", Decimal(200), "g", None)], ["Nấu"]),  # nothing from the kitchen
            ]

    monkeypatch.setattr("app.modules.advisory.interfaces.cook_router.get_cook_writer", lambda: Fake())
    try:
        r = await client.post("/auth/register", json={"full_name": "Co", "email": email, "password": "secret123"})
        auth = {"Authorization": f"Bearer {r.json()['access_token']}", "Accept-Language": "vi"}
        shelf = next(s["id"] for loc in (await client.get("/storage/locations", headers=auth)).json() for s in loc["sections"] if s["name"] == "Upper Shelf")

        async def add(name: str, state: str) -> str:
            body = {"storage_section_id": shelf, "quantity": 3, "custom_name": name, "unit": "pcs", "freshness_state": state}
            return str((await client.post("/inventory/entries", headers=auth, json=body)).json()["id"])

        tomato = await add("Cà chua", "Semi-Fresh")
        await add("Sữa", "Rotten")
        assert (await client.get("/cook/ideas", headers=auth)).json() == {"dishes": [], "stale": True, "available": True}

        got = (await client.post("/cook/ideas", headers=auth, json={"servings": 3, "max_minutes": 30, "equipment": ["steamer"], "styles": ["soup"]})).json()
        assert "use no other): steamer" in prompts[0] and "wanted this time: soup or broth" in prompts[0]
        assert "Sữa" not in prompts[0] and "Cà chua" in prompts[0] and "Vietnamese" in prompts[0]
        assert [d["name"] for d in got["dishes"]] == ["Món 1a"] and got["stale"] is False
        first = got["dishes"][0]
        assert first["servings"] == 3 and first["ingredients"][0]["entry_id"] == tomato and first["ingredients"][0]["use_soon"]
        assert first["ingredients"][0]["quantity_left"] == 3

        saved = await client.patch(f"/cook/ideas/{first['id']}", headers=auth, json={"saved": True})
        assert saved.status_code == 200 and saved.json()["saved"] is True
        await add("Trứng", "Fresh")
        assert (await client.get("/cook/ideas", headers=auth)).json()["stale"] is True  # the kitchen changed
        again = (await client.post("/cook/ideas", headers=auth, json={})).json()
        assert [d["name"] for d in again["dishes"]] == ["Món 1a", "Món 2a", "Món 2c"]  # the saved dish stays, saved first
        assert "Món 1a" in prompts[1]  # and the model is told not to propose it again

        week = (await client.get("/cook/week", headers=auth)).json()
        assert len(week["days"]) == 7 and week["days"][0]["dish"]["name"] in ("Món 1a", "Món 2a")
        draft = (await client.get(f"/cook/ideas/{first['id']}/meal", headers=auth)).json()
        assert draft["dish"] == "Món 1a" and draft["ingredients"][0]["grams"] == 120  # one portion, edited in Meals
        assert (await client.patch(f"/cook/ideas/{uuid.uuid4()}", headers=auth, json={"saved": True})).status_code == 404
    finally:
        await delete_accounts(email)
