"""AI dishes for the Cook tab (user decision 2026-12-05): Gemini proposes dishes from what is in the kitchen; this
module decides, by code, what may be shown and what each dish takes from the fridge.

Rule 1: spoiled food is never an ingredient. The model is only shown food that is not Rotten, an ingredient may only
point at such an entry, and when the kitchen is checked again (`check`) an entry that turned Rotten or is gone no
longer counts as at home. Figures about nutrition never come from the model: a summary that mentions them is dropped."""

import hashlib
import re
import uuid
from dataclasses import dataclass, field, replace
from decimal import Decimal

from app.modules.advisory.domain.recipes import (
    Ingredient,
    Recipe,
    Stock,
    Suggestion,
    _use_soon,
    plan_week,
)
from app.modules.advisory.domain.shopping_ideas import UNITS, _allergic

STYLES = ("soup", "stirfry", "braise", "steam", "grill", "salad", "rice_noodle", "other")
MAX_DISHES = 6
MAX_STEPS = 12
MAX_INGREDIENTS = 15
_NUTRITION = re.compile(r"kcal|calo|protein|chất đạm|vitamin|chất xơ|cholesterol|giảm cân|lose weight", re.IGNORECASE)


@dataclass(frozen=True)
class CookIngredient:
    label: str  # in the user's language
    quantity: Decimal | None  # for the dish's servings; for a fridge entry in that entry's unit
    unit: str | None
    entry_id: uuid.UUID | None  # the fridge entry it comes from; None: to buy, or a staple
    staple: bool = False  # salt, oil, fish sauce...: assumed at home, never put on the list
    usda_name: str = ""  # USDA FoodData Central style name, to count the meal's figures if it is logged
    grams: float = 0  # edible grams in one serving, for the meal log
    fdc_id: int | None = None  # set when a USDA food matched usda_name


@dataclass(frozen=True)
class Dish:
    name: str
    style: str
    minutes: int
    servings: int
    summary: str
    ingredients: list[CookIngredient]
    steps: list[str]
    id: uuid.UUID | None = None
    saved: bool = False
    photo_url: str | None = None


@dataclass(frozen=True)
class Checked:
    """One ingredient against the kitchen now: the entry it would be taken from, if any."""

    ingredient: CookIngredient
    entry_id: uuid.UUID | None
    use_soon: bool
    quantity_left: Decimal | None = None  # how much that entry still holds, in its unit


@dataclass(frozen=True)
class Kitchen:
    """Active entries, as cooking needs them."""

    stock: list[Stock]
    quantities: dict[uuid.UUID, tuple[Decimal, str]] = field(default_factory=dict)  # entry -> (quantity, unit)


def stock_key(stock: list[Stock]) -> str:
    """Changes when food is added, used up, removed or changes state; not when some of it is used."""
    parts = sorted(f"{s.entry_id}:{s.freshness or ''}" for s in stock)
    return hashlib.sha256("|".join(parts).encode()).hexdigest()[:32]


def usable(stock: list[Stock]) -> list[Stock]:
    """What the model may be shown: never Rotten (rule 1), use-soon food first."""
    return sorted((s for s in stock if s.freshness != "Rotten"), key=lambda s: (not _use_soon(s), s.days_left if s.days_left is not None else 10**6, s.name))


def clean(raw: list[Dish], shown: list[Stock], allergies: list[str], avoid: set[str]) -> list[Dish]:
    """At most six dishes the app may show, in the model's order. `shown` is the numbered list the model saw: an
    ingredient pointing outside it (or at food that is not there) becomes one to buy."""
    allowed = {s.entry_id for s in shown if s.freshness != "Rotten"}
    seen = {a.strip().lower() for a in avoid}
    out: list[Dish] = []
    for d in raw:
        name = d.name.strip()[:120]
        ingredients = [
            replace(
                i,
                label=i.label.strip()[:80],
                entry_id=i.entry_id if i.entry_id in allowed else None,
                unit=i.unit if i.unit in UNITS else None,
                quantity=i.quantity.quantize(Decimal("0.01")) if i.quantity and i.quantity > 0 else None,
                grams=min(max(float(i.grams), 0), 2000),
            )
            for i in d.ingredients[:MAX_INGREDIENTS]
            if i.label.strip()
        ]
        if (
            not name
            or name.lower() in seen
            or not any(i.entry_id for i in ingredients)  # a dish must use something from the kitchen
            or any(_allergic(i.label, allergies) for i in ingredients)
            or _allergic(name, allergies)
        ):
            continue
        seen.add(name.lower())
        summary = d.summary.strip()[:200]
        out.append(
            replace(
                d,
                name=name,
                style=d.style if d.style in STYLES else "other",
                minutes=min(max(d.minutes, 5), 240),
                servings=min(max(d.servings, 1), 12),
                summary="" if _NUTRITION.search(summary) else summary,
                ingredients=ingredients,
                steps=[s.strip()[:400] for s in d.steps[:MAX_STEPS] if s.strip()],
            )
        )
        if len(out) == MAX_DISHES:
            break
    return out


def check(dish: Dish, kitchen: Kitchen) -> list[Checked]:
    """Each ingredient against the kitchen now. The entry the dish was made for if it is still there and not spoiled,
    else another non-spoiled entry of the same name (a saved dish after the next shop), else nothing: to buy."""
    by_id = {s.entry_id: s for s in kitchen.stock if s.freshness != "Rotten"}
    by_name: dict[str, Stock] = {}
    for s in usable(kitchen.stock):
        by_name.setdefault(s.name.strip().lower(), s)
    out = []
    for i in dish.ingredients:
        hit = (by_id.get(i.entry_id) if i.entry_id else None) or (by_name.get(i.label.strip().lower()) if not i.staple else None)
        q = kitchen.quantities.get(hit.entry_id) if hit else None
        out.append(Checked(i, hit.entry_id if hit else None, bool(hit and _use_soon(hit)), q[0] if q else None))
    return out


def week(dishes: list[Dish], kitchen: Kitchen, days: int = 7) -> tuple[list[Dish | None], list[Stock]]:
    """The AI's dishes laid over the next dinners by the use-first planner (recipes.plan_week): food that spoils first
    is eaten first, Semi-Fresh food only today, spoiled food never. Each fridge entry is one ingredient key, so a dish
    only counts what it was made from (or the same food bought again)."""
    recipes: list[Recipe] = []
    by_recipe: dict[uuid.UUID, Dish] = {}
    for d in dishes:
        rid = d.id or uuid.uuid4()
        uses = [
            Ingredient(c.entry_id or uuid.uuid4(), c.ingredient.label, c.ingredient.quantity, c.ingredient.unit)
            for c in check(d, kitchen)
            if not c.ingredient.staple
        ]
        recipes.append(Recipe(rid, d.name, d.summary, d.minutes, "easy", [], [d.style], d.servings, uses, d.steps))
        by_recipe[rid] = d
    keyed = [replace(s, food_item_id=s.entry_id) for s in kitchen.stock]
    meals, left = plan_week(recipes, keyed, equipment=set(), styles=set(), max_minutes=None, servings=1, days=days)
    return [by_recipe[m.recipe.id] if isinstance(m, Suggestion) else None for m in meals], left
