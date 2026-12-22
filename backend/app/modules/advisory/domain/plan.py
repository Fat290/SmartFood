"""The kitchen's week menu (user decision 2026-12-12): breakfast, lunch and dinner of each day, shared by the kitchen.
Everything about which food a meal may use is decided here, by code.

Rule 1: spoiled food is in no meal, and food to use soon (Semi-Fresh) only in one of today's: the app never says how
many days it has left. Food with a date is only counted for days up to that date. Meals are laid in time order and each
takes its amounts from what the ones before it leave, so the same two eggs never feed three dinners."""

import uuid
from dataclasses import dataclass, replace
from datetime import date, datetime, timedelta
from decimal import Decimal

from app.modules.advisory.domain.cook import Checked, Dish, Kitchen, check, harmful
from app.modules.advisory.domain.recipes import Stock

SLOTS = ("breakfast", "lunch", "dinner")
Slot = tuple[date, str]
BREAKFAST_MINUTES = 15  # a dish not made for breakfast may still be one when it is this quick
MIN_AT_HOME = 0.5  # a dish the user already has is only placed when half of it is in the kitchen
_OVER = {"breakfast": 10, "lunch": 14}  # the hour today's meal is past, so "arrange for me" leaves it alone


@dataclass(frozen=True)
class Meal:
    id: uuid.UUID
    day: date
    slot: str
    dish: Dish  # without ingredients: only a name the user typed ("Eating out")
    cooked: bool = False
    cooked_by: uuid.UUID | None = None  # who said so; None also when that person left the app


def allergic(dish: Dish, people: list[tuple[uuid.UUID, str, list[str]]]) -> list[tuple[uuid.UUID, str, str]]:
    """Who of the kitchen (id, name, allergies) is allergic to something in the dish, and to what. A warning, not a
    refusal: the dish may go on the menu anyway (user decision 2026-12-22)."""
    return [(i, name, a) for i, name, allergies in people for a in allergies if harmful(dish, [a])]


def order(slot: Slot) -> tuple[date, int]:
    return slot[0], SLOTS.index(slot[1])


def lay(meals: list[Meal], kitchen: Kitchen, today: date) -> tuple[dict[uuid.UUID, list[Checked]], dict[uuid.UUID, Decimal]]:
    """What each coming meal takes from the kitchen, and what they all leave. Cooked and past meals take nothing more."""
    left = {e: q for e, (q, _) in kitchen.quantities.items()}
    coming = sorted((m for m in meals if not m.cooked and m.day >= today), key=lambda m: order((m.day, m.slot)))
    return {m.id: check(m.dish, kitchen, (m.day - today).days, left) for m in coming}, left


def late(meals: list[Meal], kitchen: Kitchen, today: date) -> dict[uuid.UUID, list[Checked]]:
    """Yesterday's meals nobody marked as cooked, each against what the kitchen holds now (2026-12-13: a dinner is often
    confirmed the morning after). They set nothing aside: nobody knows yet whether they were cooked."""
    return {m.id: check(m.dish, kitchen) for m in meals if not m.cooked and m.day == today - timedelta(days=1)}


def meal_by_food(meals: list[Meal], kitchen: Kitchen, today: date) -> dict[uuid.UUID, Meal]:
    """The first coming meal that uses each food of the kitchen."""
    laid, _ = lay(meals, kitchen, today)
    out: dict[uuid.UUID, Meal] = {}
    for m in sorted(meals, key=lambda m: order((m.day, m.slot))):
        for c in laid.get(m.id, []):
            if c.entry_id:
                out.setdefault(c.entry_id, m)
    return out


def menu_lines(meals: list[Meal], kitchen: Kitchen, today: date) -> list[str]:
    """Today's and the coming meals for the assistant's prompt, with what each still needs buying for."""
    laid, _ = lay(meals, kitchen, today)
    out = []
    for m in sorted((m for m in meals if m.day >= today), key=lambda m: order((m.day, m.slot))):
        buy = [c.ingredient.label for c in laid.get(m.id, []) if c.entry_id is None and not c.ingredient.staple]
        note = " (already cooked)" if m.cooked else f" (to buy: {', '.join(buy)})" if buy else ""
        out.append(f"{'today' if m.day == today else f'{m.day:%A} {m.day}'}, {m.slot}: {m.dish.name}{note}")
    return out


def unplanned(stock: list[Stock], laid: dict[uuid.UUID, list[Checked]], until: int) -> list[Stock]:
    """Food to use soon, or reaching its date within `until` days, that no coming meal uses."""
    used = {c.entry_id for checked in laid.values() for c in checked}
    due = [
        s
        for s in stock
        if s.entry_id not in used
        and (s.freshness == "Semi-Fresh" or (s.freshness != "Rotten" and s.days_left is not None and 0 <= s.days_left <= until))
    ]
    return sorted(due, key=lambda s: (s.days_left if s.days_left is not None else -1, s.name))


def empty_slots(meals: list[Meal], start: date, end: date, slots: list[str], now: datetime) -> list[Slot]:
    """The free meals from now on, in time order; today's breakfast is not offered in the afternoon."""
    taken = {(m.day, m.slot) for m in meals}
    today = now.date()
    days = [start + timedelta(days=n) for n in range((end - start).days + 1)]
    return [
        (d, s)
        for d in days
        for s in SLOTS
        if s in slots and d >= today and (d, s) not in taken and (d > today or now.hour < _OVER.get(s, 24))
    ]


def scaled(dish: Dish, servings: int) -> Dish:
    """The dish for another number of people (the grams per person stay)."""
    if servings == dish.servings:
        return dish
    by = Decimal(servings) / Decimal(max(dish.servings, 1))
    ingredients = [replace(i, quantity=(i.quantity * by).quantize(Decimal("0.01"))) if i.quantity is not None else i for i in dish.ingredients]
    return replace(dish, servings=servings, ingredients=ingredients)


def fill(
    free: list[Slot], dishes: list[Dish], kitchen: Kitchen, left: dict[uuid.UUID, Decimal], taken: set[str], today: date, strict: bool = True
) -> dict[Slot, Dish]:
    """A dish for each free meal, in time order, from what the kitchen has `left` (taken off as it goes): the one using
    the most food on its last day, then the most food to use soon, then the most food at home, saved dishes first when
    equal. `taken`: names already on the week's menu. `strict`: only dishes half of which is at home."""
    by_id = {s.entry_id: s for s in kitchen.stock}
    names = {n.strip().lower() for n in taken}
    out: dict[Slot, Dish] = {}
    for day, slot in free:
        offset = (day - today).days
        best: tuple[tuple[float, ...], Dish] | None = None
        for n, dish in enumerate(dishes):
            if dish.name.strip().lower() in names or not dish.ingredients:
                continue
            if not (dish.breakfast or dish.minutes <= BREAKFAST_MINUTES) if slot == "breakfast" else dish.breakfast:
                continue
            needed = [c for c in check(dish, kitchen, offset, dict(left)) if not c.ingredient.staple]
            home = [by_id[c.entry_id] for c in needed if c.entry_id]
            share = len(home) / len(needed) if needed else 0.0
            if strict and share < MIN_AT_HOME:
                continue
            last_day = sum(s.freshness == "Semi-Fresh" or s.days_left == offset for s in home)
            score = (last_day, sum(c.use_soon for c in needed), share, dish.saved, -n)
            if best is None or score > best[0]:
                best = (score, dish)
        if best:
            check(best[1], kitchen, offset, left)  # this time for real: the food is spoken for
            names.add(best[1].name.strip().lower())
            out[(day, slot)] = best[1]
    return out
