import uuid
from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, Field, field_validator

from app.modules.inventory.domain.entities import (
    ActivityKind,
    EntryStatus,
    EventSource,
    Freshness,
    Outcome,
    ShoppingSource,
    Unit,
    Zone,
)

# Quantities and temperatures are Decimal in the database and plain numbers in JSON (TypeScript `number`)
MAX_QUANTITY = 10_000  # any amount a request sets; more is a typo, not a kitchen
MAX_NAME = 100  # food names typed by the user; also the longest search


class StorageSectionRead(BaseModel):
    id: uuid.UUID = Field(..., description="Section id, used as storage_section_id")
    name: str = Field(..., description="e.g. Freezer, Upper Shelf, Crisper Drawer, Dry Rack")
    temperature: float | None = Field(..., description="Set temperature in degrees Celsius")
    zone: Zone = Field(..., description="UI zone and 3D anchor: Fridge, Freezer or Pantry")
    item_count: int = Field(..., description="Active inventory entries in this section")


class StorageLocationRead(BaseModel):
    id: uuid.UUID = Field(..., description="Location id")
    name: str = Field(..., description="e.g. Refrigerator, Pantry")
    storage_type: str = Field(..., description="refrigerator, freezer or pantry")
    description: str | None = Field(..., description="Free text")
    sections: list[StorageSectionRead] = Field(..., description="Sections in this location")


class CategoryRead(BaseModel):
    id: uuid.UUID = Field(..., description="Category id")
    name: str = Field(..., description="e.g. Vegetables, Dry Goods")
    description: str | None = Field(..., description="Free text")


class CatalogItemRead(BaseModel):
    id: uuid.UUID = Field(..., description="Food item id")
    category_id: uuid.UUID = Field(..., description="Category id")
    category_name: str = Field(..., description="Category name")
    name: str = Field(..., description="Food name")
    default_unit: Unit = Field(..., description="Unit used when an entry gives none, e.g. pcs, g, l")
    freshness_supported: bool = Field(..., description="True for the 7 foods the freshness classifier is trained on")
    default_shelf_life_days: int | None = Field(..., description="Sample shelf life; FoodKeeper replaces it (advisory-3.3a)")


class EntryRead(BaseModel):
    id: uuid.UUID = Field(..., description="Entry id")
    food_item_id: uuid.UUID | None = Field(..., description="Catalogue food, if any")
    name: str = Field(..., description="Catalogue name or the name the user typed")
    category: str | None = Field(..., description="Catalogue category, else the one given when it was added")
    storage_section_id: uuid.UUID = Field(..., description="Where it is kept")
    section_name: str = Field(..., description="Section name")
    location_name: str = Field(..., description="Location name")
    zone: Zone = Field(..., description="Fridge, Freezer or Pantry")
    quantity: float = Field(..., description="Amount left")
    unit: Unit = Field(..., description="Unit of quantity")
    image_url: str | None = Field(..., description="Photo, if any")
    purchase_date: date = Field(..., description="Day it was bought")
    expiry_date: date | None = Field(..., description="Best-before date")
    status: EntryStatus = Field(..., description="active, consumed or discarded")
    freshness_state: Freshness | None = Field(..., description="Fresh, Semi-Fresh, Rotten; null until assessed")
    freshness_checked_at: datetime | None = Field(..., description="Last time a state was set or confirmed (UC8)")
    advice: str | None = Field(..., description="Hard-coded advice for the state (food-safety rule), never generated")
    days_left: int | None = Field(..., description="Days to the date; always null for Semi-Fresh and Rotten (rule 1)")
    source_assessment_id: uuid.UUID | None = Field(..., description="AI assessment it came from, if scanned")
    created_at: datetime = Field(..., description="When it was added")
    added_by_id: uuid.UUID | None = Field(..., description="Who put it in the kitchen (whose it is)")
    added_by: str | None = Field(..., description="Their full name")


class EntryCreate(BaseModel):
    storage_section_id: uuid.UUID = Field(..., description="Section to keep it in")
    quantity: float = Field(..., gt=0, le=MAX_QUANTITY, description="Amount")
    food_item_id: uuid.UUID | None = Field(None, description="Catalogue food; give this or custom_name")
    custom_name: str | None = Field(None, min_length=1, max_length=MAX_NAME, description="Name for a food not in the catalogue")
    custom_category: str | None = Field(None, max_length=40, description="Category for a food not in the catalogue")
    unit: Unit | None = Field(None, description="Defaults to the catalogue unit")
    purchase_date: date | None = Field(None, description="Defaults to today")
    expiry_date: date | None = Field(None, description="Defaults to purchase date + catalogue shelf life")
    freshness_state: Freshness | None = Field(None, description="Known state, e.g. confirmed after a scan")
    image_url: str | None = Field(None, description="Photo URL")


class EntryUpdate(BaseModel):
    """Partial update: only the fields sent change."""

    storage_section_id: uuid.UUID | None = Field(None, description="Move to another section")
    # gt, not ge: 0 left means eaten or thrown away, which only consume / discard record (status + usage / waste log)
    quantity: float | None = Field(None, gt=0, le=MAX_QUANTITY, description="Corrected amount; to use it up, call consume or discard")
    custom_name: str | None = Field(None, min_length=1, max_length=MAX_NAME, description="Corrected name")
    unit: Unit | None = Field(None, description="Corrected unit")
    expiry_date: date | None = Field(None, description="Corrected best-before date")
    freshness_state: Freshness | None = Field(None, description="User override of the state (human-in-the-loop)")
    custom_category: str | None = Field(None, max_length=40, description="Corrected category")
    rechecked: bool = Field(False, description="UC8: the state was checked again (e.g. a new photo); recorded even if unchanged")

    @field_validator("storage_section_id", "quantity", "unit")
    @classmethod
    def _not_emptied(cls, v: object) -> object:
        """Left out keeps the value; sent as null would empty a column that must have one (a 500 from the database)."""
        if v is None:
            raise ValueError("this field cannot be empty")
        return v


class FreshnessEventRead(BaseModel):
    kind: Literal["state", "used", "discarded"] = Field(..., description="A state set, or some used or thrown away")
    freshness_state: Freshness | None = Field(..., description="State set at that time (kind state)")
    source: EventSource | None = Field(..., description="scan (confirmed from a scan), user (set by hand) or recheck")
    recorded_at: datetime = Field(..., description="When")
    by: str | None = Field(..., description="Who did it")
    quantity: float | None = Field(..., description="How much was used or thrown away")
    unit: Unit | None = Field(..., description="Unit of quantity")


class OutcomeRequest(BaseModel):
    quantity_used: float = Field(..., gt=0, le=MAX_QUANTITY, description="How much was eaten or thrown away; at most what is left")
    reason: str | None = Field(None, max_length=500, description="Optional note, e.g. spoiled, leftovers")


class DayOutcomeRead(BaseModel):
    day: date = Field(..., description="Calendar day (UTC)")
    used: int = Field(..., description="Usage records that day")
    discarded: int = Field(..., description="Waste records that day")


class SummaryRead(BaseModel):
    total_items: int = Field(..., description="Active entries")
    fresh_count: int = Field(..., description="Active entries assessed Fresh")
    semi_fresh_count: int = Field(..., description="Active entries assessed Semi-Fresh (use soon)")
    rotten_count: int = Field(..., description="Active entries assessed Rotten (discard)")
    unassessed_count: int = Field(..., description="Active entries without a freshness state")
    expiring_soon_count: int = Field(..., description="Fresh or unassessed entries whose date is within 3 days")
    freshness_score: int | None = Field(
        ..., description="0-100: mean of Fresh 100, Semi-Fresh 50, Rotten 0 over assessed entries; null if none"
    )
    last_7_days: list[DayOutcomeRead] = Field(..., description="Used vs discarded per day, oldest first, today last")
    last_30_days: list[DayOutcomeRead] = Field(..., description="The same over 30 days (the chart's longer range)")


class ShoppingItemRead(BaseModel):
    id: uuid.UUID = Field(..., description="Item id")
    name: str = Field(..., description="What to buy")
    food_item_id: uuid.UUID | None = Field(..., description="Catalogue food, if any")
    quantity: float | None = Field(..., description="How much, if given")
    unit: Unit | None = Field(..., description="Unit of quantity")
    zone: Zone = Field(..., description="Where it goes once bought")
    source: ShoppingSource = Field(..., description="manual, used_up, discarded or recipe")
    is_done: bool = Field(..., description="Bought (ticked off); it stays until it is stocked or removed")
    done_at: datetime | None = Field(..., description="When it was ticked off")
    created_at: datetime = Field(..., description="When it was added")
    category: str = Field(..., description="Aisle it is grouped under: the catalogue category, or Other")
    added_by: list[str] = Field(..., description="Full names of everyone who added it to the shared list")


class ShoppingItemCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=MAX_NAME, description="What to buy")
    food_item_id: uuid.UUID | None = Field(None, description="Catalogue food, if any")
    quantity: float | None = Field(None, gt=0, le=MAX_QUANTITY, description="How much")
    unit: Unit | None = Field(None, description="Unit of quantity")
    zone: Zone = Field("Fridge", description="Where it goes once bought")
    source: ShoppingSource = Field("manual", description="Why it is on the list")


class ShoppingItemUpdate(BaseModel):
    """Partial update: only the fields sent change."""

    name: str | None = Field(None, min_length=1, max_length=MAX_NAME, description="What to buy")
    quantity: float | None = Field(None, gt=0, le=MAX_QUANTITY, description="How much")
    unit: Unit | None = Field(None, description="Unit of quantity")
    zone: Zone | None = Field(None, description="Where it goes once bought")
    is_done: bool | None = Field(None, description="Mark bought (or not); it leaves the list once stocked")


class SuggestionRead(BaseModel):
    name: str = Field(..., description="Food that ran out or was thrown away")
    food_item_id: uuid.UUID | None = Field(..., description="Catalogue food, if any")
    unit: Unit = Field(..., description="Unit it was kept in")
    zone: Zone = Field(..., description="Where it was kept")
    outcome: Outcome = Field(..., description="consumed (used up) or discarded")
    at: datetime = Field(..., description="When it ran out")


class CategoryOutcomeRead(BaseModel):
    category: str = Field(..., description="Food category")
    used: int = Field(..., description="Usage records")
    discarded: int = Field(..., description="Waste records")


class WastedFoodRead(BaseModel):
    name: str = Field(..., description="Food")
    times: int = Field(..., description="How many times some was thrown away")


class WeekOutcomeRead(BaseModel):
    week_start: date = Field(..., description="Monday of the week")
    used: int = Field(..., description="Usage records that week")
    discarded: int = Field(..., description="Waste records that week")


class MemberOutcomeRead(BaseModel):
    name: str = Field(..., description="Who")
    used: int = Field(..., description="Usage records they made")
    discarded: int = Field(..., description="Waste records they made")


class WasteReportRead(BaseModel):
    month: str = Field(..., description="YYYY-MM")
    used: int = Field(..., description="Usage records in the month")
    discarded: int = Field(..., description="Waste records in the month")
    waste_rate: float | None = Field(..., description="0-1: discarded / (used + discarded); null with no records")
    by_category: list[CategoryOutcomeRead] = Field(..., description="Most discarded first")
    top_discarded: list[WastedFoodRead] = Field(..., description="Foods thrown away most often, at most 5")
    weeks: list[WeekOutcomeRead] = Field(..., description="Per week touching the month, oldest first")
    by_member: list[MemberOutcomeRead] = Field(..., description="Uses and throw-aways per person (counts, no rank)")


class ActivityRead(BaseModel):
    at: datetime = Field(..., description="When")
    kind: ActivityKind = Field(..., description="added (put in the kitchen), used, discarded, or cart (put on the shopping list)")
    user_id: uuid.UUID | None = Field(..., description="Who did it")
    by: str | None = Field(..., description="Their full name")
    name: str = Field(..., description="The food")
    quantity: float | None = Field(..., description="How much was used, thrown away or is to buy; null for an added food")
    unit: Unit | None = Field(..., description="Unit of quantity")


class MemberActivityRead(BaseModel):
    user_id: uuid.UUID = Field(..., description="Who")
    added: int = Field(..., description="Foods they put in the kitchen")
    used: int = Field(..., description="Usage records they made")
    discarded: int = Field(..., description="Waste records they made")


class KitchenActivityRead(BaseModel):
    events: list[ActivityRead] = Field(..., description="The last 7 days, newest first, at most 200")
    members: list[MemberActivityRead] = Field(..., description="Per person over the last 30 days (counts, no rank); nobody with nothing")


class BarcodeRead(BaseModel):
    code: str = Field(..., description="The barcode looked up")
    found: bool = Field(..., description="Open Food Facts knows this product")
    name: str | None = Field(..., description="Product name")
    brand: str | None = Field(..., description="First brand")
    quantity: str | None = Field(..., description="Pack size as printed, e.g. 1 L")
    category: str | None = Field(..., description="Our category for it")
    image_url: str | None = Field(..., description="Small front photo from Open Food Facts")
