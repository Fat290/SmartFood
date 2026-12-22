import uuid
from datetime import date
from decimal import Decimal

import pytest

from app.modules.advisory.domain import notifications, rag
from app.modules.advisory.domain.recipes import (
    Ingredient,
    Recipe,
    Stock,
    plan_week,
    suggest,
    tidy_steps,
)
from app.modules.advisory.domain.shelf_life import (
    FoodKeeperRecord,
    match_record,
    predict,
    suggest_zone,
    to_days,
    zone_advice,
)
from app.modules.advisory.infrastructure.foodkeeper import parse

TODAY = date(2026, 11, 19)

# The workbook shape of the FSIS export: sheets -> rows of one-key dicts
FOODKEEPER = {
    "sheets": [
        {"name": "Product", "data": [
            [{"ID": 1}, {"Name": "Tomatoes"}, {"Name_subtitle": None}, {"Keywords": "tomato"},
             {"Pantry_Min": 1}, {"Pantry_Max": 3}, {"Pantry_Metric": "Days"},
             {"DOP_Refrigerate_Min": 1}, {"DOP_Refrigerate_Max": 2}, {"DOP_Refrigerate_Metric": "Weeks"},
             {"Refrigerate_Min": 5}, {"Refrigerate_Max": 7}, {"Refrigerate_Metric": "Days"},
             {"Freeze_Min": 2}, {"Freeze_Max": 2}, {"Freeze_Metric": "Months"}, {"Refrigerate_tips": "Store unwashed."}],
            [{"ID": 2}, {"Name": "Milk"}, {"Keywords": "milk, dairy"}, {"Refrigerate_Metric": "Package use-by date"}],
            [{"ID": 3}, {"Name": None}],
            [{"ID": 4}, {"Name": "Butter"}, {"Refrigerate_Max": 2}, {"Refrigerate_Metric": "Weeks"}],  # Max only, as in the real file
        ]},
    ]
}


def test_parse_prefers_date_of_purchase_and_keeps_tips() -> None:
    tomatoes, milk, butter = parse(FOODKEEPER)
    assert butter.windows["Fridge"].min_days == 14 and butter.windows["Fridge"].label == "2 Weeks"
    assert tomatoes.windows["Fridge"].min_days == 7 and tomatoes.windows["Fridge"].label == "1-2 Weeks"  # DOP wins
    assert tomatoes.windows["Freezer"].min_days == 60 and tomatoes.tips["Fridge"] == "Store unwashed."
    assert milk.windows["Fridge"].min_days is None and milk.windows["Fridge"].label == "Package use-by date"
    assert "Pantry" not in milk.windows
    by_package = predict(freshness="Fresh", zone="Fridge", purchase_date=TODAY, today=TODAY, record=milk, catalog_days=7)
    assert by_package.use_by is None and by_package.snapshot["window"] == "Package use-by date"  # no invented number
    assert match_record("Tomato", [tomatoes, milk]) is tomatoes and match_record("Kiwi", [tomatoes, milk]) is None


def test_prediction_rules() -> None:
    tomatoes = parse(FOODKEEPER)[0]
    fresh = predict(freshness="Fresh", zone="Fridge", purchase_date=date(2026, 11, 15), today=TODAY, record=tomatoes, catalog_days=3)
    assert fresh.method == "foodkeeper_rule" and fresh.use_by == date(2026, 11, 22) and fresh.remaining_days == 3
    semi = predict(freshness="Semi-Fresh", zone="Fridge", purchase_date=TODAY, today=TODAY, record=tomatoes, catalog_days=3)
    assert semi.use_by is None and semi.remaining_days is None  # rule 1
    fallback = predict(freshness=None, zone="Pantry", purchase_date=TODAY, today=TODAY, record=None, catalog_days=10)
    assert fallback.method == "catalog_default" and fallback.remaining_days == 10
    assert to_days(1.5, "Weeks") == 10 and to_days(2, "fortnights") is None


def test_zone_advice_for_the_inspector() -> None:
    tomatoes = parse(FOODKEEPER)[0]
    bought = date(2026, 11, 15)
    zones = zone_advice(freshness="Fresh", zone="Fridge", purchase_date=bought, today=TODAY, record=tomatoes, catalog_days=3)
    # Current zone first; each zone's date is purchase + the shortest FoodKeeper time there
    assert [(z.zone, z.window, z.use_by) for z in zones] == [
        ("Fridge", "1-2 Weeks", date(2026, 11, 22)), ("Pantry", "1-3 Days", date(2026, 11, 16)), ("Freezer", "2 Months", date(2027, 1, 14)),
    ]  # fmt: skip
    assert zones[0].tip == "Store unwashed."
    assert suggest_zone(zones) == "Fridge"  # 1-2 weeks beats 1-3 days in the pantry; the freezer is never the default
    assert suggest_zone(zones[2:]) == "Freezer" and suggest_zone([]) == "Fridge"
    # Rule 1: food turning or spoiled gets no storage time anywhere
    assert zone_advice(freshness="Rotten", zone="Fridge", purchase_date=bought, today=TODAY, record=tomatoes, catalog_days=3) == []
    # No FoodKeeper record: only the current zone, with the catalogue default
    assert [(z.zone, z.remaining_days) for z in zone_advice(freshness=None, zone="Pantry", purchase_date=TODAY, today=TODAY, record=None, catalog_days=10)] == [("Pantry", 10)]


def test_notifications_are_hard_coded_by_state() -> None:
    assert notifications.due("Milk", "Rotten", 5).message == "Milk is spoiled: don't eat it, throw it away"  # type: ignore[union-attr]
    assert notifications.due("Milk", "Rotten", 5).vi == "Milk đã hỏng: đừng ăn, bỏ đi"  # type: ignore[union-attr]
    assert notifications.due("Tomato", "Semi-Fresh", 9).message == "Tomato: use soon"  # type: ignore[union-attr]
    assert notifications.due("Eggs", "Fresh", 1).message == "Eggs expires tomorrow"  # type: ignore[union-attr]
    assert notifications.due("Rice", None, 30) is None


def _recipe(name: str, foods: list[uuid.UUID], equipment: list[str], styles: list[str]) -> Recipe:
    return Recipe(uuid.uuid4(), name, None, 10, "easy", equipment, styles, 2, [Ingredient(f, f"f{i}", Decimal(1), "pcs") for i, f in enumerate(foods)], [])


def test_recipes_use_first_and_never_spoiled() -> None:
    tomato, egg, rice, beef = (uuid.uuid4() for _ in range(4))
    soup = _recipe("Soup", [tomato, egg], ["hob"], ["soup"])
    bowl = _recipe("Bowl", [rice, egg], ["ricecooker"], ["light"])
    stew = _recipe("Stew", [beef, rice], ["hob"], ["stirfry"])
    stock = [
        Stock(uuid.uuid4(), tomato, "Semi-Fresh", None),
        Stock(uuid.uuid4(), egg, "Fresh", 20),
        Stock(uuid.uuid4(), rice, None, 300),
        Stock(uuid.uuid4(), beef, "Rotten", None),
    ]
    found = suggest([soup, bowl, stew], stock, equipment={"hob", "ricecooker"}, styles=set(), max_minutes=None, servings=2, prioritize_expiring=True)
    assert [s.recipe.name for s in found] == ["Soup", "Bowl", "Stew"]  # Soup uses the Semi-Fresh tomato
    assert found[2].match_percentage == 50  # the Rotten beef is not "at home"
    only_rice_cooker = suggest([soup, bowl], stock, equipment={"ricecooker"}, styles=set(), max_minutes=None, servings=2, prioritize_expiring=True)
    assert [s.recipe.name for s in only_rice_cooker] == ["Bowl"]
    assert suggest([soup, bowl], stock, equipment=set(), styles={"soup"}, max_minutes=None, servings=2, prioritize_expiring=False)[0].recipe is soup


def test_imported_recipes_skip_staples_and_match_typed_food_by_name() -> None:
    """User decision 2026-12-19: seasonings never count, food outside the catalogue matches by its name."""
    pork_e, onion_e = uuid.uuid4(), uuid.uuid4()
    ribs = Recipe(uuid.uuid4(), "Sườn xào chua ngọt", None, 50, "easy", ["pan"], [], 4, [
        Ingredient(None, "sườn non", Decimal(500), "g"),
        Ingredient(None, "Hành tây", Decimal(1), "pcs"),
        Ingredient(None, "chanh", Decimal(1), "pcs"),
        *(Ingredient(None, n, None, None, staple=True) for n in ("muối", "đường", "nước mắm", "tiêu", "dầu ăn", "tỏi", "hành tím")),
    ], [])  # fmt: skip
    stock = [
        Stock(pork_e, None, "Fresh", 2, "Sườn Non"),  # typed in by hand: no catalogue id
        Stock(onion_e, None, None, 10, "hanh tay"),  # typed without diacritics
        Stock(uuid.uuid4(), None, "Rotten", None, "Chanh"),  # rule 1: spoiled is never at home
    ]
    found = suggest([ribs], stock, equipment=set(), styles=set(), max_minutes=None, servings=4, prioritize_expiring=False)
    assert found and found[0].match_percentage == 67  # 2 of 3 fresh foods; the 7 staples are left out
    assert [(u.ingredient.name, u.entry_id) for u in found[0].uses] == [("sườn non", pork_e), ("Hành tây", onion_e), ("chanh", None)]
    only_staples = Recipe(uuid.uuid4(), "Nước chấm", None, 5, "easy", [], [], 2, [Ingredient(None, "nước mắm", None, None, staple=True)], [])
    assert suggest([only_staples], stock, equipment=set(), styles=set(), max_minutes=None, servings=2, prioritize_expiring=False) == []



def test_week_plan_uses_up_what_spoils_first() -> None:
    tomato, egg, rice, beef, milk = (uuid.uuid4() for _ in range(5))
    soup = _recipe("Soup", [tomato, egg], ["hob"], [])
    bowl = _recipe("Bowl", [rice, egg], ["ricecooker"], [])
    stew = _recipe("Stew", [beef, rice], ["hob"], [])
    latte = _recipe("Latte", [milk], ["hob"], [])
    tomato_e, egg_e, milk_e = uuid.uuid4(), uuid.uuid4(), uuid.uuid4()
    stock = [
        Stock(tomato_e, tomato, "Semi-Fresh", None, "Tomato"),
        Stock(egg_e, egg, "Fresh", 20, "Egg"),
        Stock(uuid.uuid4(), rice, None, 300, "Rice"),
        Stock(uuid.uuid4(), beef, "Rotten", None, "Beef"),
        Stock(milk_e, milk, "Fresh", 1, "Milk"),  # one day left: tomorrow at the latest
    ]
    meals, left = plan_week([soup, bowl, stew, latte], stock, equipment=set(), styles=set(), max_minutes=None, servings=2, days=4)
    names = [m.recipe.name if m else None for m in meals]
    # Today Soup: the Semi-Fresh tomato cannot wait (Latte scores the same, but the milk keeps until tomorrow).
    # Tomorrow Latte, on the milk's last day. Then Bowl without the egg Soup used; Stew would need the rice Bowl
    # took and the Rotten beef never counts, so day 4 is empty. Every recipe once
    assert names == ["Soup", "Latte", "Bowl", None]
    assert meals[2] and meals[2].match_percentage == 50 and meals[2].uses[1].entry_id is None  # one entry, one meal
    assert left == []
    # Rule 1: Semi-Fresh food is only planned for today; if today's meal cannot use it, it is reported, not postponed
    meals, left = plan_week([bowl, soup], [stock[0], stock[2], Stock(egg_e, egg, "Fresh", 20, "Egg")], equipment={"ricecooker"}, styles=set(), max_minutes=None, servings=2, days=2)
    assert [m.recipe.name if m else None for m in meals] == ["Bowl", None]
    assert [s.name for s in left] == ["Tomato"]


def test_kitchen_lines() -> None:
    # Rule 1: no day count for use-soon or spoiled food, even when a date is known
    assert rag.kitchen_line("Milk", "Fridge", "Rotten", 3, "Discard, do not eat") == "Milk (Fridge): spoiled, advice: Discard, do not eat"
    assert "day" not in rag.kitchen_line("Banana", "Pantry", "Semi-Fresh", 4, "Use soon").replace("no day count", "")
    assert rag.kitchen_line("Eggs", "Fridge", "Fresh", 5, "Fresh") == "Eggs (Fridge): fresh, 5 days to its best-before date"
    assert rag.kitchen_line("Rice", "Pantry", None, -1, None) == "Rice (Pantry): not checked yet, past its best-before date"


def test_rate_limit_is_recognised_on_both_sdk_surfaces() -> None:
    from app.core.gemini import is_rate_limited

    class RateLimitError(Exception):  # the interactions API raises one named like this
        pass

    class ClientError(Exception):
        code = 429

    assert is_rate_limited(RateLimitError()) and is_rate_limited(ClientError()) and not is_rate_limited(ValueError())


def test_overload_is_recognised() -> None:
    from app.core.gemini import is_overloaded

    class InternalServerError(Exception):  # interactions API: 503 "high demand" (seen 2026-11-21)
        status_code = 503

    class ClientError(Exception):
        code = 429

    assert is_overloaded(InternalServerError()) and not is_overloaded(ClientError()) and not is_overloaded(ValueError())


def test_raw_fish_and_meat_names_match_raw_records() -> None:
    """The detector says "fish", Gemini "Tuna": never a smoked or canned record (food safety)."""
    from app.modules.advisory.infrastructure import foodkeeper

    records = list(foodkeeper.records())
    if not records:
        pytest.skip("FoodKeeper data not downloaded")
    for name in ("fish", "Fish", "tilapia", "tuna", "salmon", "shrimp"):
        record = match_record(name, records)
        assert record is not None and record.windows["Fridge"].max_days is not None and record.windows["Fridge"].max_days <= 3, name
    assert match_record("mutton", records) is not None


def test_vietnamese_names_reach_foodkeeper() -> None:
    """Typed Vietnamese names (2026-12-01): every table entry resolves; ground meat and the vague names land on the
    shorter-keeping record; unaccented spellings work unless they are ambiguous; leading words never go unaccented."""
    from app.modules.advisory.domain.shelf_life import VI_NAMES
    from app.modules.advisory.infrastructure import foodkeeper

    records = list(foodkeeper.records())
    if not records:
        pytest.skip("FoodKeeper data not downloaded")
    missing = [vi for vi in VI_NAMES if match_record(vi, records) is None]
    assert not missing, missing
    by_id = {r.id: r for r in records}
    assert match_record("Thịt bò xay", records) is by_id[43] and match_record("ground beef", records) is by_id[43]
    assert match_record("cà chua", records) is match_record("ca chua", records) is match_record("tomatoes", records)
    assert match_record("gà ta", records) is match_record("chicken", records)  # longest leading words
    assert match_record("bo", records) is None and match_record("ca phao", records) is None  # bò/bơ, cá/cà: ambiguous
    for name in ("thịt heo xay", "cá", "tôm", "thịt gà"):
        window = match_record(name, records).windows["Fridge"]  # type: ignore[union-attr]
        assert window.max_days is not None and window.max_days <= 3, name   # raw meat / fish: 1-3 days


def test_semantic_fallback_needs_a_close_foodkeeper_chunk() -> None:
    """A name the tables miss takes the closest FoodKeeper chunk only above SEMANTIC_MIN; a failing embedder gives no
    record instead of an error."""
    import asyncio

    from app.modules.advisory.application import use_cases
    from app.modules.advisory.domain.rag import Source

    melon = FoodKeeperRecord(264, "Melons", None, ("melon",), {}, {})

    class Embedder:
        def __init__(self, fail: bool = False) -> None:
            self.fail = fail

        async def embed_query(self, text: str) -> list[float]:
            if self.fail:
                raise RuntimeError("quota")
            return [0.0]

    class Advisory:
        def __init__(self, similarity: float) -> None:
            self.similarity = similarity

        async def search(self, vector: list[float], k: int) -> list[Source]:
            return [Source("foodkeeper:264", "Melons", "", self.similarity)]

    use_cases._semantic_cache.clear()
    find = use_cases.find_record
    assert asyncio.run(find("mướp đắng", (melon,), Advisory(0.8), Embedder())) is melon  # type: ignore[arg-type]
    assert asyncio.run(find("nhãn", (melon,), Advisory(0.5), Embedder())) is None  # type: ignore[arg-type]
    assert asyncio.run(find("chôm chôm", (melon,), Advisory(0.9), Embedder(fail=True))) is None  # type: ignore[arg-type]


def test_tidy_steps_drops_the_finished_dish_and_the_shop() -> None:
    steps = [
        "Sơ chế nguyên liệu: Rửa sạch rau. Luộc trứng.",
        "Thành phẩm: Món ăn thơm ngon, hấp dẫn.",
        "Nấu canh: Đun sôi nước. Chúc bạn thành công với món ngon từ Bách hoá Xanh! Nêm vừa ăn.",
        "  Bày ra dĩa. Bách hóa XANH",
    ]
    assert tidy_steps(steps) == ["Sơ chế nguyên liệu: Rửa sạch rau. Luộc trứng.", "Nấu canh: Đun sôi nước. Nêm vừa ăn.", "Bày ra dĩa."]
    assert tidy_steps(["Boil the pasta.", "Serve."]) == ["Boil the pasta.", "Serve."]
    assert tidy_steps(["Thành phẩm: chỉ có mỗi bước này"]) == ["Thành phẩm: chỉ có mỗi bước này"]  # never left with no steps
