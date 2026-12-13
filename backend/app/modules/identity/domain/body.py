"""Body data and the daily kcal it suggests (user decisions 2026-12-13). Only its owner sees it: never in the kitchen
profile, which the other modules put into prompts. An estimate for healthy adults, not medical advice."""

from dataclasses import dataclass
from typing import Literal, get_args

Sex = Literal["female", "male"]
Activity = Literal["sedentary", "light", "moderate", "active", "very_active"]
SEXES: tuple[str, ...] = get_args(Sex)
# The usual factors that go with Mifflin-St Jeor
ACTIVITY_FACTORS: dict[Activity, float] = {"sedentary": 1.2, "light": 1.375, "moderate": 1.55, "active": 1.725, "very_active": 1.9}

ADULT = 18
STEP = 300  # a light loss or gain, about 0.3 kg a week
FLOOR: dict[Sex, int] = {"female": 1200, "male": 1500}
CEILING = 6000  # the most the kcal target accepts
UNDERWEIGHT = 18.5  # BMI


@dataclass(frozen=True)
class BodyProfile:
    height_cm: int | None = None
    weight_kg: float | None = None
    birth_year: int | None = None
    sex: Sex | None = None
    activity: Activity | None = None


@dataclass(frozen=True)
class KcalSuggestion:
    lose: int | None  # None: already underweight, losing more is not something to suggest
    keep: int
    gain: int


def suggest_kcal(body: BodyProfile, year: int) -> KcalSuggestion | None:
    """Mifflin-St Jeor times the activity factor, to the nearest 50. None while a figure is missing, and for anyone
    who may still be under 18 (only the birth year is known, so the youngest age it allows counts)."""
    if body.height_cm is None or body.weight_kg is None or body.birth_year is None or body.sex is None or body.activity is None:
        return None
    age = year - body.birth_year
    if age - 1 < ADULT:
        return None
    resting = 10 * body.weight_kg + 6.25 * body.height_cm - 5 * age + (5 if body.sex == "male" else -161)
    keep = round(resting * ACTIVITY_FACTORS[body.activity] / 50) * 50
    low = FLOOR[body.sex]
    lose, keep, gain = (min(CEILING, max(low, kcal)) for kcal in (keep - STEP, keep, keep + STEP))
    underweight = body.weight_kg / (body.height_cm / 100) ** 2 < UNDERWEIGHT
    return KcalSuggestion(None if underweight else lose, keep, gain)
