"""Meal log arithmetic (meal-3.7). Every figure comes from a USDA FoodData Central row (per 100 g) times the grams
the user confirmed; the vision model only names the dish and guesses ingredients and grams, it never gives a figure
(root CLAUDE.md rule 4.1: figures cite a tool source)."""

from datetime import date, timedelta
from typing import Any, Literal

# What the meal log shows, in this order. FoodData Central keeps more; these are the ones a meal summary needs
SHOWN = ("energy_kcal", "protein", "fat", "carbohydrate", "fiber", "sugars", "sodium")
MAX_GRAMS = 3000.0  # one ingredient of one meal; anything above is a typo

Nutrients = dict[str, list[Any]]  # {"protein": [12.3, "g"], ...}

# Which meal of the day (user decision 2026-12-05). The client guesses it from the local hour; the user can change it
MealType = Literal["breakfast", "lunch", "dinner", "snack"]


def streak(logged: set[date], today: date) -> int:
    """Days in a row with at least one meal logged, ending today; a day not logged yet today does not break it."""
    day = today if today in logged else today - timedelta(days=1)
    count = 0
    while day in logged:
        count += 1
        day -= timedelta(days=1)
    return count


def portion(per_100g: Nutrients, grams: float) -> Nutrients:
    """The shown nutrients of `grams` of a food; a nutrient USDA does not list for it stays out (never guessed)."""
    return {k: [round(per_100g[k][0] * grams / 100, 1), per_100g[k][1]] for k in SHOWN if k in per_100g}


def total(parts: list[Nutrients]) -> Nutrients:
    """Sum per nutrient. USDA uses one unit per nutrient, so units never mix."""
    out: Nutrients = {}
    for part in parts:
        for k in SHOWN:
            if k in part:
                amount = out[k][0] if k in out else 0.0
                out[k] = [round(amount + part[k][0], 1), part[k][1]]
    return out


# Words about state or preparation, not about which food it is: a match may differ in these ("Pork, fresh, belly,
# cooked" -> "Pork, fresh, belly, raw" is the same food)
STATE_WORDS = frozenset(
    ["raw", "cooked", "boiled", "braised", "broiled", "roasted", "fried", "grilled", "steamed", "baked", "stewed", "simmered", "pan", "fresh", "frozen", "canned", "drained", "solids", "ready", "serve", "prepared", "unprepared", "heated", "unheated", "with", "without", "salt", "added", "and", "the", "or", "all", "grades", "regular", "style", "plain", "whole"]
)


def _words(text: str) -> set[str]:
    out = set()
    for w in "".join(c if c.isalnum() else " " for c in text.lower()).split():
        out.add(w[:-1] if len(w) > 3 and w.endswith("s") else w)  # "beans" and "bean" are one word here
    return out


def same_food(query: str, description: str) -> bool:
    """Does a USDA description name the food the query names? Every word of the query that is not about state must
    be in it: "Pork, ..., by-products, blood, cooked" is not "Pork, ..., by-products, brain, cooked, braised"."""
    core = {w for w in _words(query) if len(w) > 2 and w not in STATE_WORDS}
    return core <= _words(description)

