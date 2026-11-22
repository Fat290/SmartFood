import uuid
from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal
from typing import Literal

Zone = Literal["Fridge", "Freezer", "Pantry"]
EntryStatus = Literal["active", "consumed", "discarded"]
Freshness = Literal["Fresh", "Semi-Fresh", "Rotten"]
Outcome = Literal["consumed", "discarded"]
EventSource = Literal["scan", "user", "recheck"]
# The units the app stores (catalogue, stock, shopping, recipes); the DB checks them too (UNITS in models.py)
Unit = Literal["pcs", "g", "kg", "ml", "l", "pack", "bunch", "bulb"]


@dataclass(frozen=True)
class Section:
    id: uuid.UUID
    name: str
    temperature: Decimal | None
    zone: Zone
    item_count: int  # active entries in it


@dataclass(frozen=True)
class Location:
    id: uuid.UUID
    name: str
    storage_type: str
    description: str | None
    sections: list[Section]


@dataclass(frozen=True)
class Category:
    id: uuid.UUID
    name: str
    description: str | None


@dataclass(frozen=True)
class CatalogItem:
    id: uuid.UUID
    category_id: uuid.UUID
    category_name: str
    name: str
    default_unit: str
    freshness_supported: bool
    default_shelf_life_days: int | None
    is_active: bool


@dataclass(frozen=True)
class Entry:
    id: uuid.UUID
    food_item_id: uuid.UUID | None
    name: str  # the catalogue name, or the name the user typed
    category_name: str | None
    storage_section_id: uuid.UUID
    section_name: str
    location_name: str
    zone: Zone
    quantity: Decimal
    unit: str
    image_url: str | None
    purchase_date: date
    expiry_date: date | None
    status: EntryStatus
    freshness_state: Freshness | None
    freshness_checked_at: datetime | None
    source_assessment_id: uuid.UUID | None
    created_at: datetime


@dataclass(frozen=True)
class FreshnessEvent:
    freshness_state: Freshness
    source: EventSource
    recorded_at: datetime


@dataclass(frozen=True)
class DayOutcome:
    day: date
    used: int
    discarded: int


@dataclass(frozen=True)
class Summary:
    total_items: int
    fresh_count: int
    semi_fresh_count: int
    rotten_count: int
    unassessed_count: int
    expiring_soon_count: int
    freshness_score: int | None
    last_7_days: list[DayOutcome]


ShoppingSource = Literal["manual", "used_up", "discarded", "recipe"]


@dataclass(frozen=True)
class ShoppingItem:
    id: uuid.UUID
    name: str
    food_item_id: uuid.UUID | None
    quantity: Decimal | None
    unit: str | None
    zone: Zone
    source: ShoppingSource
    is_done: bool
    done_at: datetime | None
    created_at: datetime


@dataclass(frozen=True)
class Finished:
    """An entry that was used up or thrown away recently: a candidate for the shopping list."""

    name: str
    food_item_id: uuid.UUID | None
    unit: str
    zone: Zone
    outcome: Outcome
    at: datetime


@dataclass(frozen=True)
class OutcomeRow:
    """One usage or waste record, for the waste report and its CSV."""

    at: datetime
    kind: Outcome
    name: str
    category: str | None
    quantity: Decimal
    unit: str
    reason: str | None


@dataclass(frozen=True)
class CategoryOutcome:
    category: str
    used: int
    discarded: int


@dataclass(frozen=True)
class WastedFood:
    name: str
    times: int


@dataclass(frozen=True)
class WeekOutcome:
    week_start: date
    used: int
    discarded: int


@dataclass(frozen=True)
class WasteReport:
    used: int
    discarded: int
    waste_rate: float | None  # discarded / (used + discarded); None with no records
    by_category: list[CategoryOutcome]
    top_discarded: list[WastedFood]
    weeks: list[WeekOutcome]


@dataclass(frozen=True)
class BarcodeLookup:
    code: str
    found: bool
    name: str | None
    brand: str | None
    quantity: str | None
    category: str | None
    image_url: str | None
