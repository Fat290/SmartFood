"""Cook tab (2026-12-05): AI dishes from the kitchen, checked by code; spoiled food is never an ingredient."""

import uuid
from dataclasses import replace
from decimal import Decimal

import httpx
import pytest
from sqlalchemy import delete

from app.core.db import SessionLocal
from app.modules.advisory.domain import cook
from app.modules.advisory.domain.cook import CookIngredient, Dish
from app.modules.advisory.domain.recipes import Stock
from app.modules.advisory.infrastructure.models import Recipe, RecipeIngredient
from tests.accounts import delete_accounts, sign_up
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


async def test_ideas_and_saved(client: httpx.AsyncClient, monkeypatch: pytest.MonkeyPatch) -> None:  # noqa: F811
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
        r = await sign_up(client, {"full_name": "Co", "email": email, "password": "secret123"})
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
        assert first["ingredients"][0]["take"] == 1 and first["ingredients"][0]["entry_unit"] == "pcs"

        saved = await client.patch(f"/cook/ideas/{first['id']}", headers=auth, json={"saved": True})
        assert saved.status_code == 200 and saved.json()["saved"] is True
        await add("Trứng", "Fresh")
        assert (await client.get("/cook/ideas", headers=auth)).json()["stale"] is True  # the kitchen changed
        again = (await client.post("/cook/ideas", headers=auth, json={})).json()
        assert [d["name"] for d in again["dishes"]] == ["Món 1a", "Món 2a", "Món 2c"]  # the saved dish stays, saved first
        assert "Món 1a" in prompts[1]  # and the model is told not to propose it again

        draft = (await client.get(f"/cook/ideas/{first['id']}/meal", headers=auth)).json()
        assert draft["dish"] == "Món 1a" and draft["ingredients"][0]["grams"] == 120  # one portion, edited in Meals
        assert (await client.patch(f"/cook/ideas/{uuid.uuid4()}", headers=auth, json={"saved": True})).status_code == 404
    finally:
        await delete_accounts(email)


async def test_recipe_library_and_copies(client: httpx.AsyncClient) -> None:  # noqa: F811
    """User decision 2026-12-19: the Cook tab lists library recipes in place of AI dishes; opening one copies it."""
    email, tag = f"l-{uuid.uuid4().hex[:10]}@example.com", uuid.uuid4().hex[:6]
    names = [f"Canh cà chua {tag}", f"Gỏi tôm {tag}", f"Trứng hấp {tag}"]
    async with SessionLocal() as s:
        rows = [
            Recipe(name=names[0], prep_time_minutes=20, difficulty="easy", styles=["soup"], base_servings=2, instructions=["Nấu."], source="gemini",
                   image_url="https://x/1.jpg", nutrition={"per_serving": {"energy_kcal": [120.0, "kcal"]}}),
            Recipe(name=names[1], prep_time_minutes=10, difficulty="easy", base_servings=2, instructions=["Trộn."], source="bachhoaxanh"),
            Recipe(name=names[2], prep_time_minutes=15, difficulty="easy", base_servings=2, instructions=["Hấp."], source="themealdb"),
        ]  # fmt: skip
        s.add_all(rows)
        await s.flush()
        s.add_all([
            RecipeIngredient(recipe_id=rows[0].id, name="cà chua", quantity=Decimal(2), unit="pcs", grams=Decimal(240)),
            RecipeIngredient(recipe_id=rows[0].id, name="hành lá", quantity=Decimal(1), unit="bunch"),
            RecipeIngredient(recipe_id=rows[0].id, name="muối", staple=True),
            RecipeIngredient(recipe_id=rows[1].id, name="tôm", quantity=Decimal(200), unit="g"),
            RecipeIngredient(recipe_id=rows[2].id, name="trứng", quantity=Decimal(3), unit="pcs"),
        ])  # fmt: skip
        await s.commit()
        ids = [r.id for r in rows]
    try:
        r = await sign_up(client, {"full_name": "Li", "email": email, "password": "secret123"})
        auth = {"Authorization": f"Bearer {r.json()['access_token']}"}
        assert (await client.patch("/users/me/kitchen-profile", headers=auth, json={"allergies": ["tôm"]})).status_code == 200
        shelf = next(s["id"] for loc in (await client.get("/storage/locations", headers=auth)).json() for s in loc["sections"] if s["name"] == "Upper Shelf")
        body = {"storage_section_id": shelf, "quantity": 3, "custom_name": "Ca chua", "unit": "pcs", "freshness_state": "Semi-Fresh"}
        tomato = (await client.post("/inventory/entries", headers=auth, json=body)).json()["id"]

        got = (await client.get("/cook/library", headers=auth, params={"q": tag, "equipment": []})).json()
        cards = {c["name"]: c for c in got["items"]}
        assert list(cards) == [names[0], names[2]] and got["total"] == 2  # the allergen dish is left out; use-soon first
        soup = cards[names[0]]
        assert (soup["have"], soup["need"], soup["use_soon"], soup["kcal"], soup["style"], soup["vietnamese"]) == (1, 2, 1, 120.0, "soup", True)
        assert cards[names[2]]["vietnamese"] is False and cards[names[2]]["kcal"] is None
        only_vi = (await client.get("/cook/library", headers=auth, params={"q": tag, "vietnamese": True, "equipment": []})).json()
        assert [c["name"] for c in only_vi["items"]] == [names[0]]

        dish = (await client.post(f"/cook/library/{ids[0]}", headers=auth)).json()
        assert (dish["recipe_id"], dish["image_url"], dish["nutrition"]) == (str(ids[0]), "https://x/1.jpg", {"energy_kcal": [120.0, "kcal"]})
        tomato_line = dish["ingredients"][0]
        assert tomato_line["entry_id"] == tomato and tomato_line["grams"] == 120  # matched without diacritics; one serving
        assert (await client.post(f"/cook/library/{ids[0]}", headers=auth)).json()["id"] == dish["id"]  # opened again: the same copy
        other = (await client.post(f"/cook/library/{ids[2]}", headers=auth)).json()
        assert [d["id"] for d in (await client.get("/cook/ideas", headers=auth)).json()["dishes"]] == [other["id"]]  # unsaved copy replaced
        await client.patch(f"/cook/ideas/{other['id']}", headers=auth, json={"saved": True})
        await client.post(f"/cook/library/{ids[0]}", headers=auth)
        assert len((await client.get("/cook/ideas", headers=auth)).json()["dishes"]) == 2  # the hearted one stays
        assert (await client.post(f"/cook/library/{uuid.uuid4()}", headers=auth)).status_code == 404
    finally:
        await delete_accounts(email)
        async with SessionLocal() as s:
            await s.execute(delete(Recipe).where(Recipe.id.in_(ids)))
            await s.commit()


def test_choose_keeps_valid_picks_drops_figures_and_fills_by_code() -> None:
    ids = [uuid.uuid4() for _ in range(20)]
    raw = [(3, "  Dùng  cà chua sắp hỏng "), (3, "again"), (0, "none"), (99, "none"), (1, "Chỉ 15 phút"), (2, "Ít calo, giảm cân"), (4, "Canh rau bổ dưỡng")]
    got = cook.choose(raw, ids)
    assert got[:4] == [(ids[2], "Dùng cà chua sắp hỏng"), (ids[0], ""), (ids[1], ""), (ids[3], "")]  # a figure or a health word: no reason
    assert [rid for rid, _ in got[4:]] == ids[4:15] and len(got) == cook.PICKS  # the code's order fills the rest
    assert cook.choose([], ids[:4]) == [(rid, "") for rid in ids[:4]]


class FakePicker:
    def __init__(self, picks: list[tuple[int, str]] | Exception) -> None:
        self.reply = picks
        self.prompts: list[str] = []

    async def picks(self, prompt: str) -> list[tuple[int, str]]:
        self.prompts.append(prompt)
        if isinstance(self.reply, Exception):
            raise self.reply
        return self.reply


async def test_ai_picks_from_the_library(client: httpx.AsyncClient, monkeypatch: pytest.MonkeyPatch) -> None:  # noqa: F811
    """User decisions 2026-12-20: the AI picks 15 of the code's best fits with a reason; the code's order without it."""
    from app.core.rate_limit import Limit
    from app.modules.advisory.interfaces import cook_router

    email, tag = f"p-{uuid.uuid4().hex[:10]}@example.com", uuid.uuid4().hex[:6]
    picker = FakePicker([(2, "Hợp với món canh bạn muốn"), (1, "Có 2 quả cà")])
    monkeypatch.setattr(cook_router, "get_cook_writer", lambda: picker)
    # Its own soups: CI starts from an empty catalogue (the imported library is in the dev database only)
    async with SessionLocal() as s:
        soups = [
            Recipe(name=f"Canh {i} {tag}", prep_time_minutes=20, difficulty="easy", styles=["soup"], base_servings=2, instructions=["Nấu."], source="gemini")
            for i in range(16)
        ]  # fmt: skip
        s.add_all(soups)
        await s.flush()
        s.add_all([RecipeIngredient(recipe_id=r.id, name="bí đao", quantity=Decimal(300), unit="g") for r in soups])  # a recipe with no fresh food is never listed
        await s.commit()
        soup_ids = [r.id for r in soups]
    try:
        r = await sign_up(client, {"full_name": "Pi", "email": email, "password": "secret123"})
        auth = {"Authorization": f"Bearer {r.json()['access_token']}"}
        assert (await client.get("/cook/picks", headers=auth)).json() == {"items": [], "ask": None, "note": None, "stale": False}
        await client.patch("/users/me/kitchen-profile", headers=auth, json={"daily_kcal_target": 1800, "diet": ["no pork"]})
        ask = {"styles": ["soup"], "max_minutes": 30, "wish": "món canh chua"}
        order = [c["recipe_id"] for c in (await client.get("/cook/library", headers=auth, params={"styles": ["soup"], "max_minutes": 30, "limit": 60})).json()["items"]]

        got = (await client.post("/cook/picks", headers=auth, json=ask)).json()
        ids = [c["recipe_id"] for c in got["items"]]
        assert ids[:2] == [order[1], order[0]] and ids[2:] == order[2:15]
        assert [c["reason"] for c in got["items"][:3]] == ["Hợp với món canh bạn muốn", "", ""]  # "2 quả": a figure, dropped
        assert got["note"] is None and got["stale"] is False and got["ask"]["wish"] == "món canh chua"
        prompt = picker.prompts[0]
        assert '"món canh chua"' in prompt and "1800 kcal" in prompt and "no pork" in prompt and "soup or broth" in prompt
        assert (await client.get("/cook/picks", headers=auth)).json() == got  # kept for the next visit

        shelf = next(s["id"] for loc in (await client.get("/storage/locations", headers=auth)).json() for s in loc["sections"] if s["name"] == "Upper Shelf")
        await client.post("/inventory/entries", headers=auth, json={"storage_section_id": shelf, "quantity": 1, "custom_name": "Bí", "unit": "pcs"})
        assert (await client.get("/cook/picks", headers=auth)).json()["stale"] is True

        order = [c["recipe_id"] for c in (await client.get("/cook/library", headers=auth, params={"styles": ["soup"], "max_minutes": 30, "limit": 60})).json()["items"]]
        monkeypatch.setattr(cook_router, "PICK_ASKS", Limit(0, 60, "used up"))
        limited = (await client.post("/cook/picks", headers=auth, json=ask)).json()
        assert limited["note"] == "limit" and [c["recipe_id"] for c in limited["items"]] == order[:15] and limited["stale"] is False
        monkeypatch.setattr(cook_router, "PICK_ASKS", Limit(10, 60, "used up"))
        monkeypatch.setattr(cook_router, "get_cook_writer", lambda: FakePicker(RuntimeError("down")))
        assert (await client.post("/cook/picks", headers=auth, json=ask)).json()["note"] == "failed"
        monkeypatch.setattr(cook_router, "get_cook_writer", lambda: None)
        assert (await client.post("/cook/picks", headers=auth, json=ask)).json()["note"] == "unavailable"
        assert (await client.post("/cook/picks", headers=auth, json={**ask, "wish": "x" * 201})).status_code == 422
    finally:
        await delete_accounts(email)
        async with SessionLocal() as s:
            await s.execute(delete(Recipe).where(Recipe.id.in_(soup_ids)))
            await s.commit()
