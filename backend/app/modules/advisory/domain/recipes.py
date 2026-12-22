"""Use-first recipe ranking (UC7), plain Python. Spoiled food never counts as an ingredient at home."""

import re
import unicodedata
import uuid
from collections.abc import Callable
from dataclasses import dataclass
from decimal import Decimal
from typing import Any

from app.modules.advisory.domain.shelf_life import plain

USE_SOON_DAYS = 3
URGENT_WEIGHT = 30  # one use-soon ingredient outweighs ~a third of the ingredient match
MIN_MATCH = 50  # below half the ingredients at home a recipe is not suggested


@dataclass(frozen=True)
class Ingredient:
    food_item_id: uuid.UUID | None  # None: not in the catalogue, matched by name only
    name: str
    quantity: Decimal | None
    unit: str | None
    staple: bool = False  # salt, fish sauce, oil...: assumed at home, left out of the match (user decision 2026-12-19)
    grams: Decimal | None = None  # for the whole recipe (base_servings)
    fdc_id: int | None = None  # its USDA FoodData Central row, if one matched on import


@dataclass(frozen=True)
class Recipe:
    id: uuid.UUID
    name: str
    description: str | None
    prep_time_minutes: int
    difficulty: str
    equipment: list[str]  # any one of them is enough
    styles: list[str]
    base_servings: int
    ingredients: list[Ingredient]
    instructions: list[str]
    source: str = "seed"  # seed, themealdb, bachhoaxanh, gemini (scripts.import_recipes)
    name_en: str | None = None
    image_url: str | None = None
    source_url: str | None = None
    nutrition: dict[str, Any] | None = None  # one serving, from USDA rows; None when they do not cover the dish


_SHOP = re.compile(r"bách\s*h(?:óa|oá)\s*xanh|bachhoaxanh", re.IGNORECASE)
_SENTENCE = re.compile(r"(?<=[.!?])\s+")


def tidy_steps(steps: list[str]) -> list[str]:
    """Steps as Bách hoá Xanh wrote them, made fit to cook from (user decision 2026-12-22): a "Thành phẩm" step only
    describes the finished dish and goes, and so does any sentence naming the shop. Other steps come back unchanged."""
    out = []
    for step in (unicodedata.normalize("NFC", s).strip() for s in steps):
        if step.lower().startswith("thành phẩm"):
            continue
        if _SHOP.search(step):
            step = " ".join(s for s in _SENTENCE.split(step) if not _SHOP.search(s))
        if step:
            out.append(step)
    return out or steps


@dataclass(frozen=True)
class Stock:
    """One active inventory entry, as the ranking needs it."""

    entry_id: uuid.UUID
    food_item_id: uuid.UUID | None
    freshness: str | None
    days_left: int | None
    name: str = ""


@dataclass(frozen=True)
class Use:
    ingredient: Ingredient
    entry_id: uuid.UUID | None  # None: missing at home
    use_soon: bool


@dataclass(frozen=True)
class Suggestion:
    recipe: Recipe
    match_percentage: int
    match_score: int
    uses: list[Use]
    servings: int


def _use_soon(s: Stock) -> bool:
    return s.freshness == "Semi-Fresh" or (s.days_left is not None and 0 <= s.days_left <= USE_SOON_DAYS)


def _fits(r: Recipe, equipment: set[str], styles: set[str], max_minutes: int | None) -> bool:
    return (
        (not r.equipment or not equipment or bool(set(r.equipment) & equipment))
        and (not styles or bool(set(r.styles) & styles))
        and (max_minutes is None or r.prep_time_minutes <= max_minutes)
    )


def _match(r: Recipe, usable: dict[uuid.UUID | str, Stock], servings: int, prioritize_expiring: bool, min_match: int = MIN_MATCH) -> Suggestion | None:
    """The recipe scored against what is usable, or None below `min_match` (or with no fresh ingredient at all)."""
    uses = []
    for ing in r.ingredients:
        if ing.staple:
            continue
        have = (usable.get(ing.food_item_id) if ing.food_item_id else None) or usable.get(name_key(ing.name))
        uses.append(Use(ing, have.entry_id if have else None, bool(have and _use_soon(have))))
    if not uses:
        return None
    match = round(100 * sum(u.entry_id is not None for u in uses) / len(uses))
    if match < min_match:
        return None
    urgent = sum(u.use_soon for u in uses)
    return Suggestion(r, match, match + (URGENT_WEIGHT * urgent if prioritize_expiring else 0), uses, servings)


def _best_first(found: list[Suggestion]) -> list[Suggestion]:
    return sorted(found, key=lambda s: (-s.match_score, s.recipe.prep_time_minutes, s.recipe.name))


def name_key(name: str) -> str:
    """A food name as matched against the kitchen: lower case, single spaces, no diacritics."""
    return " ".join(plain(name).lower().split())


def _usable(stock: list[Stock]) -> dict[uuid.UUID | str, Stock]:
    """One entry per food, the most urgent first, found by catalogue id or by its name (typed-in food has no id).
    Rule 1: Rotten is discarded, so it is never "at home" for a recipe.
    shortcut: names match only when equal without diacritics ("sườn non" is not "sườn non heo"); match by word if
    imported recipes are seldom suggested."""
    usable: dict[uuid.UUID | str, Stock] = {}
    for s in sorted(stock, key=lambda s: (not _use_soon(s), s.days_left if s.days_left is not None else 10**6)):
        if s.freshness == "Rotten":
            continue
        if s.food_item_id:
            usable.setdefault(s.food_item_id, s)
        if s.name:
            usable.setdefault(name_key(s.name), s)
    return usable


def suggest(
    recipes: list[Recipe],
    stock: list[Stock],
    *,
    equipment: set[str],
    styles: set[str],
    max_minutes: int | None,
    servings: int,
    prioritize_expiring: bool,
    limit: int = 5,
) -> list[Suggestion]:
    usable = _usable(stock)
    found = [m for r in recipes if _fits(r, equipment, styles, max_minutes) and (m := _match(r, usable, servings, prioritize_expiring))]
    return _best_first(found)[:limit]


VIETNAMESE = ("bachhoaxanh", "gemini")  # sources of Vietnamese dishes; TheMealDB's are translated, not Vietnamese


def browse(
    recipes: list[Recipe],
    stock: list[Stock],
    *,
    query: str,
    equipment: set[str],
    styles: set[str],
    max_minutes: int | None,
    vietnamese: bool,
    allergic: Callable[[str], bool],
) -> list[Suggestion]:
    """The recipe library of the Cook tab (user decision 2026-12-19): every imported recipe that fits, whether or not the
    kitchen has its food, those using food to use soon first, then the share at home, then the quickest. `query`
    matches the name in either language without diacritics; `allergic(name)` drops a recipe naming an allergen."""
    usable = _usable(stock)
    key = name_key(query)
    found = []
    for r in recipes:
        if r.source == "seed" or (vietnamese and r.source not in VIETNAMESE) or not _fits(r, equipment, styles, max_minutes):
            continue
        if key and key not in name_key(r.name) and key not in name_key(r.name_en or ""):
            continue
        if allergic(r.name) or any(allergic(i.name) for i in r.ingredients):
            continue
        if m := _match(r, usable, r.base_servings, True, min_match=0):
            found.append(m)
    return sorted(found, key=lambda s: (-sum(u.use_soon for u in s.uses), -s.match_percentage, s.recipe.prep_time_minutes, s.recipe.name))


def _plannable(s: Stock, day: int, claimed: set[uuid.UUID]) -> bool:
    if s.entry_id in claimed or (s.freshness == "Semi-Fresh" and day > 0):
        return False
    return s.days_left is None or s.days_left >= day


def plan_week(
    recipes: list[Recipe],
    stock: list[Stock],
    *,
    equipment: set[str],
    styles: set[str],
    max_minutes: int | None,
    servings: int,
    days: int = 7,
) -> tuple[list[Suggestion | None], list[Stock]]:
    """One meal a day for `days` days, today first, greedily using up what spoils first. Each entry feeds one meal
    and each recipe appears once. Semi-Fresh food is only planned for today (rule 1: use soon, no day count promised)
    and dated food only up to its date. Returns the meal of each day (None: nothing fits) and the use-soon entries
    no meal uses, so the app can still warn about them.
    shortcut: an entry counts as enough for one recipe whatever its quantity; compare amounts if plans run short."""
    fitting = [r for r in recipes if _fits(r, equipment, styles, max_minutes)]
    claimed: set[uuid.UUID] = set()
    meals: list[Suggestion | None] = []
    for day in range(days):
        usable = _usable([s for s in stock if _plannable(s, day, claimed)])
        # Food on its last plannable day goes first: tomorrow it can no longer be planned (milk with 1 day left waits
        # for tomorrow, a Semi-Fresh tomato cannot)
        last_day = {s.entry_id for s in usable.values() if (s.freshness == "Semi-Fresh" and day == 0) or s.days_left == day}
        found = [m for r in fitting if (m := _match(r, usable, servings, True))]
        found = sorted(_best_first(found), key=lambda m: -sum(u.entry_id in last_day for u in m.uses))  # stable
        meal = found[0] if found else None
        meals.append(meal)
        if meal:
            fitting.remove(meal.recipe)
            claimed |= {u.entry_id for u in meal.uses if u.entry_id}
    left = [s for s in stock if _use_soon(s) and s.freshness != "Rotten" and s.entry_id not in claimed]
    return meals, left


def scale(quantity: Decimal | None, base_servings: int, servings: int) -> float | None:
    return float(quantity * servings / base_servings) if quantity is not None and base_servings else None
