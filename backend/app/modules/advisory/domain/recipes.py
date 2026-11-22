"""Use-first recipe ranking (UC7), plain Python. Spoiled food never counts as an ingredient at home."""

import uuid
from dataclasses import dataclass
from decimal import Decimal

USE_SOON_DAYS = 3
URGENT_WEIGHT = 30  # one use-soon ingredient outweighs ~a third of the ingredient match
MIN_MATCH = 50  # below half the ingredients at home a recipe is not suggested


@dataclass(frozen=True)
class Ingredient:
    food_item_id: uuid.UUID
    name: str
    quantity: Decimal | None
    unit: str | None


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


def _match(r: Recipe, usable: dict[uuid.UUID, Stock], servings: int, prioritize_expiring: bool) -> Suggestion | None:
    """The recipe scored against what is usable, or None below MIN_MATCH."""
    uses = []
    for ing in r.ingredients:
        have = usable.get(ing.food_item_id)
        uses.append(Use(ing, have.entry_id if have else None, bool(have and _use_soon(have))))
    if not uses:
        return None
    match = round(100 * sum(u.entry_id is not None for u in uses) / len(uses))
    if match < MIN_MATCH:
        return None
    urgent = sum(u.use_soon for u in uses)
    return Suggestion(r, match, match + (URGENT_WEIGHT * urgent if prioritize_expiring else 0), uses, servings)


def _best_first(found: list[Suggestion]) -> list[Suggestion]:
    return sorted(found, key=lambda s: (-s.match_score, s.recipe.prep_time_minutes, s.recipe.name))


def _usable(stock: list[Stock]) -> dict[uuid.UUID, Stock]:
    """One entry per food, the most urgent first. Rule 1: Rotten is discarded, so it is never "at home" for a recipe."""
    usable: dict[uuid.UUID, Stock] = {}
    for s in sorted(stock, key=lambda s: (not _use_soon(s), s.days_left if s.days_left is not None else 10**6)):
        if s.food_item_id and s.freshness != "Rotten":
            usable.setdefault(s.food_item_id, s)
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
