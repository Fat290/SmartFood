import uuid
from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Numeric,
    String,
    Text,
    false,
    func,
    text,
    true,
)
from sqlalchemy.dialects.postgresql import ARRAY, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base, UUIDPk, created_at, one_of

STORAGE_TYPES = ("refrigerator", "freezer", "pantry")
ENTRY_STATUSES = ("active", "consumed", "discarded")
UNITS = ("pcs", "g", "kg", "ml", "l", "pack", "bunch", "bulb")  # domain.entities.Unit
# The classifier's three states (CLAUDE.md rule 1); shared with the recognition context
FRESHNESS_LABELS = ("Fresh", "Semi-Fresh", "Rotten")
# Where a state came from: confirmed from a scan, set by hand, or confirmed again on a re-check (UC8)
EVENT_SOURCES = ("scan", "user", "recheck")


class StorageLocation(UUIDPk, Base):
    __tablename__ = "storage_locations"
    __table_args__ = (CheckConstraint(one_of("storage_type", STORAGE_TYPES), name="storage_type"),)

    household_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("households.id", ondelete="CASCADE"), index=True)
    name: Mapped[str] = mapped_column(String(80))
    storage_type: Mapped[str] = mapped_column(String(20))
    description: Mapped[str | None] = mapped_column(Text)


class StorageSection(UUIDPk, Base):
    __tablename__ = "storage_sections"

    storage_location_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("storage_locations.id", ondelete="CASCADE"), index=True)
    name: Mapped[str] = mapped_column(String(80))
    temperature: Mapped[Decimal | None] = mapped_column(Numeric(4, 1))  # degrees Celsius


class FoodCategory(UUIDPk, Base):
    __tablename__ = "food_categories"

    name: Mapped[str] = mapped_column(String(80), unique=True)
    description: Mapped[str | None] = mapped_column(Text)


class FoodItem(UUIDPk, Base):
    __tablename__ = "food_items"
    __table_args__ = (CheckConstraint(one_of("default_unit", UNITS), name="default_unit"),)

    category_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("food_categories.id", ondelete="RESTRICT"), index=True)
    name: Mapped[str] = mapped_column(String(120), unique=True)
    default_unit: Mapped[str] = mapped_column(String(20))
    # True only for the 7 foods the freshness classifier is trained on (freshness_routing.json)
    freshness_supported: Mapped[bool] = mapped_column(server_default=false())
    default_shelf_life_days: Mapped[int | None]
    is_active: Mapped[bool] = mapped_column(server_default=true())


class InventoryEntry(UUIDPk, Base):
    __tablename__ = "inventory_entries"
    __table_args__ = (
        CheckConstraint(one_of("status", ENTRY_STATUSES), name="status"),
        CheckConstraint(one_of("freshness_state", FRESHNESS_LABELS), name="freshness_state"),
        # Either a catalogue food or a name typed by the user
        CheckConstraint("food_item_id IS NOT NULL OR custom_name IS NOT NULL", name="has_name"),
        CheckConstraint("quantity >= 0", name="quantity_non_negative"),  # the last line of defence under rules.take
        CheckConstraint(one_of("unit", UNITS), name="unit"),
    )

    household_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("households.id", ondelete="CASCADE"), index=True)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)  # who added it
    food_item_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("food_items.id", ondelete="SET NULL"), index=True)
    storage_section_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("storage_sections.id", ondelete="CASCADE"), index=True)
    source_assessment_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("freshness_assessments.id", ondelete="SET NULL"))
    custom_name: Mapped[str | None] = mapped_column(String(120))
    custom_category: Mapped[str | None] = mapped_column(String(40))  # for typed or scanned foods outside the catalogue
    quantity: Mapped[Decimal] = mapped_column(Numeric(10, 2), server_default=text("1"))
    unit: Mapped[str] = mapped_column(String(20))
    image_url: Mapped[str | None] = mapped_column(Text)
    purchase_date: Mapped[date] = mapped_column(Date, server_default=func.current_date())
    expiry_date: Mapped[date | None] = mapped_column(Date)
    status: Mapped[str] = mapped_column(String(20), server_default=text("'active'"))
    # Current freshness for the urgency sort (UC3) and user overrides; NULL until assessed
    freshness_state: Mapped[str | None] = mapped_column(String(20))
    freshness_checked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))  # last time a state was set
    created_at: Mapped[datetime] = created_at()


class FreshnessEvent(UUIDPk, Base):
    """UC8: every state an entry has had; the entry itself keeps only the latest."""

    __tablename__ = "freshness_events"
    __table_args__ = (
        CheckConstraint(one_of("freshness_state", FRESHNESS_LABELS), name="freshness_state"),
        CheckConstraint(one_of("source", EVENT_SOURCES), name="source"),
    )

    inventory_entry_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("inventory_entries.id", ondelete="CASCADE"), index=True)
    user_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))  # who set it
    freshness_state: Mapped[str] = mapped_column(String(20))
    source: Mapped[str] = mapped_column(String(10))
    recorded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class UsageRecord(UUIDPk, Base):
    """UC5: what was eaten."""

    __tablename__ = "usage_records"
    __table_args__ = (CheckConstraint(one_of("unit", UNITS), name="unit"),)

    inventory_entry_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("inventory_entries.id", ondelete="CASCADE"), index=True)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    quantity: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    unit: Mapped[str] = mapped_column(String(20))
    reason: Mapped[str | None] = mapped_column(Text)
    recorded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class WasteRecord(UUIDPk, Base):
    """UC9: what was thrown away."""

    __tablename__ = "waste_records"
    __table_args__ = (CheckConstraint(one_of("unit", UNITS), name="unit"),)

    inventory_entry_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("inventory_entries.id", ondelete="CASCADE"), index=True)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    quantity: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    unit: Mapped[str] = mapped_column(String(20))
    reason: Mapped[str | None] = mapped_column(Text)
    recorded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


ZONES = ("Fridge", "Freezer", "Pantry")
SHOPPING_SOURCES = ("manual", "used_up", "discarded", "recipe")


class ShoppingItem(UUIDPk, Base):
    """The household's shared shopping list. Ticking an item off only marks it bought; a scan of what was bought puts
    it into stock and takes it off the list (2026-11-27)."""

    __tablename__ = "shopping_items"
    __table_args__ = (
        CheckConstraint(one_of("source", SHOPPING_SOURCES), name="source"),
        CheckConstraint(one_of("zone", ZONES), name="zone"),
        CheckConstraint(one_of("unit", UNITS), name="unit"),
    )

    household_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("households.id", ondelete="CASCADE"), index=True)
    user_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))  # who added it first
    # Everyone who put it on the shared list (2026-11-27): adding the same food again sums the amount and adds the
    # person here, so the one who shops sees who wants what
    added_by: Mapped[list[uuid.UUID]] = mapped_column(ARRAY(UUID(as_uuid=True)), server_default=text("'{}'"))
    category: Mapped[str | None] = mapped_column(String(40))  # the aisle it is grouped under; null: from the catalogue item
    food_item_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("food_items.id", ondelete="SET NULL"))
    name: Mapped[str] = mapped_column(String(120))
    quantity: Mapped[Decimal | None] = mapped_column(Numeric(10, 2))
    unit: Mapped[str | None] = mapped_column(String(20))
    zone: Mapped[str] = mapped_column(String(10), server_default=text("'Fridge'"))  # where it goes once bought
    source: Mapped[str] = mapped_column(String(10), server_default=text("'manual'"))
    is_done: Mapped[bool] = mapped_column(server_default=false())
    done_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = created_at()


class BarcodeProduct(Base):
    """Cache of Open Food Facts lookups, so a barcode is fetched once. name None: the code is not in the database."""

    __tablename__ = "barcode_products"

    code: Mapped[str] = mapped_column(String(32), primary_key=True)
    name: Mapped[str | None] = mapped_column(String(200))
    brand: Mapped[str | None] = mapped_column(String(120))
    quantity_text: Mapped[str | None] = mapped_column(String(60))
    category: Mapped[str | None] = mapped_column(String(40))
    image_url: Mapped[str | None] = mapped_column(Text)
    fetched_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
