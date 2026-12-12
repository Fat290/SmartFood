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

from app.modules.advisory.domain.recipes import Stock, _use_soon
from app.modules.advisory.domain.shopping_ideas import UNITS, _allergic
from app.modules.inventory.domain.shopping import converted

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
    breakfast: bool = False  # a dish the AI made for a breakfast of the week menu


@dataclass(frozen=True)
class Checked:
    """One ingredient against the kitchen now: the entry it would be taken from, if any."""

    ingredient: CookIngredient
    entry_id: uuid.UUID | None
    use_soon: bool
    quantity_left: Decimal | None = None  # how much that entry still holds, in its unit
    take: Decimal | None = None  # what the dish takes of it, in the entry's unit; None: the units do not convert
    entry_unit: str | None = None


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


def harmful(dish: Dish, allergies: list[str]) -> bool:
    return _allergic(dish.name, allergies) or any(_allergic(i.label, allergies) for i in dish.ingredients)


def clean(raw: list[Dish], shown: list[Stock], allergies: list[str], avoid: set[str], limit: int = MAX_DISHES, from_kitchen: bool = True) -> list[Dish]:
    """At most `limit` dishes the app may show, in the model's order. `shown` is the numbered list the model saw: an
    ingredient pointing outside it (or at food that is not there) becomes one to buy. `from_kitchen`: a dish must use
    something from the kitchen (the week menu also takes dishes to shop for)."""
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
            or not ingredients
            or (from_kitchen and not any(i.entry_id for i in ingredients))
            or harmful(replace(d, ingredients=ingredients), allergies)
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
        if len(out) == limit:
            break
    return out


def check(dish: Dish, kitchen: Kitchen, offset: int = 0, left: dict[uuid.UUID, Decimal] | None = None) -> list[Checked]:
    """Each ingredient against the kitchen. The entry the dish was made for if it is still there and not spoiled, else
    another non-spoiled entry of the same name (a saved dish after the next shop), else nothing: to buy.

    For a dish planned `offset` days from today, food past its date by then does not count, and neither does Semi-Fresh
    food, which is only for today (rule 1: no day count). `left`: what the meals before it leave of each entry; what
    this dish takes is taken off."""
    good = [
        s
        for s in usable(kitchen.stock)
        if (offset == 0 or (s.freshness != "Semi-Fresh" and (s.days_left is None or s.days_left >= offset)))
        and (left is None or left.get(s.entry_id, Decimal(1)) > 0)
    ]
    by_id = {s.entry_id: s for s in good}
    by_name: dict[str, Stock] = {}
    for s in good:
        by_name.setdefault(s.name.strip().lower(), s)
    out = []
    for i in dish.ingredients:
        hit = (by_id.get(i.entry_id) if i.entry_id else None) or (by_name.get(i.label.strip().lower()) if not i.staple else None)
        q = kitchen.quantities.get(hit.entry_id) if hit else None
        if hit is None or q is None:
            out.append(Checked(i, hit.entry_id if hit else None, bool(hit and _use_soon(hit))))
            continue
        there, unit = (left or {}).get(hit.entry_id, q[0]), q[1]
        need = converted(i.quantity, i.unit, unit) if i.quantity is not None else None
        take = min(need, there) if need is not None else None
        if left is not None:
            left[hit.entry_id] = there - (take or 0)
        out.append(Checked(i, hit.entry_id, _use_soon(hit), there, take, unit))
    return out
