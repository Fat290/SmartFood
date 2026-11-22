"""Inventory rules, plain Python so they are tested without a database."""

from collections.abc import Iterable
from datetime import date
from decimal import Decimal

from app.core.exceptions import InvalidInput
from app.modules.inventory.domain.entities import Entry, Freshness, Zone

# The fridge and pantry every new account starts with: location, storage_type, sections with temperature (C)
DEFAULT_STORAGE: tuple[tuple[str, str, tuple[tuple[str, Decimal], ...]], ...] = (
    # The four compartments of the fridge studio (pins 01-04, 2026-11-21: the door shelf added)
    ("Refrigerator", "refrigerator", (("Freezer", Decimal(-18)), ("Upper Shelf", Decimal(4)), ("Crisper Drawer", Decimal(6)), ("Door Shelf", Decimal(7)))),
    ("Pantry", "pantry", (("Dry Rack", Decimal(25)),)),
)

# Food-safety rule 1: advice is hard-coded from the state, never generated. Same text as the frontend ADVICE table
ADVICE: dict[Freshness, str] = {"Rotten": "Discard, do not eat", "Semi-Fresh": "Use soon", "Fresh": "Fresh"}

EXPIRING_SOON_DAYS = 3

# UC3 urgency: Rotten, then Semi-Fresh, then everything else by the nearest date
_RANK: dict[Freshness | None, int] = {"Rotten": 0, "Semi-Fresh": 1, "Fresh": 2, None: 2}
_SCORE: dict[Freshness, int] = {"Fresh": 100, "Semi-Fresh": 50, "Rotten": 0}


def urgency_key(entry: Entry) -> tuple[int, date, str]:
    return (_RANK[entry.freshness_state], entry.expiry_date or date.max, entry.name.lower())


def zone_of(storage_type: str, temperature: Decimal | None) -> Zone:
    """The UI zone of a section: the pantry, anything at or below 0 C, or the fridge."""
    if storage_type == "pantry":
        return "Pantry"
    if storage_type == "freezer" or (temperature is not None and temperature <= 0):
        return "Freezer"
    return "Fridge"


def freshness_score(states: Iterable[Freshness | None]) -> int | None:
    """Mean of Fresh 100, Semi-Fresh 50, Rotten 0 over assessed items. An aggregate of states, never a day count."""
    scores = [_SCORE[s] for s in states if s is not None]
    return round(sum(scores) / len(scores)) if scores else None


def days_left(entry: Entry, today: date) -> int | None:
    """Food-safety rule 1: Semi-Fresh and Rotten never get a day count, only their advice. Fresh items and items
    without an assessment (dry goods, typed by hand) count down to their date."""
    if entry.freshness_state not in ("Fresh", None) or entry.expiry_date is None:
        return None
    return (entry.expiry_date - today).days


def advice(entry: Entry) -> str | None:
    return ADVICE[entry.freshness_state] if entry.freshness_state else None


def take(quantity: Decimal, used: Decimal) -> Decimal:
    """What is left after using or throwing away `used`. Never below zero, never more than there is."""
    if used <= 0:
        raise InvalidInput("Quantity must be more than 0")
    if used > quantity:
        raise InvalidInput(f"Only {quantity.normalize()} left")
    return quantity - used


def is_expiring_soon(entry: Entry, today: date) -> bool:
    left = days_left(entry, today)
    return left is not None and 0 <= left <= EXPIRING_SOON_DAYS
