import builtins
import uuid
from datetime import date, datetime
from decimal import Decimal
from typing import Any

from sqlalchemy import Date, Select, cast, delete, func, or_, select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import aliased

from app.modules.identity.infrastructure.models import User
from app.modules.inventory.domain import rules
from app.modules.inventory.domain.entities import (
    Activity,
    ActivityKind,
    BarcodeLookup,
    CatalogItem,
    Category,
    Entry,
    EntryStatus,
    EventSource,
    Finished,
    Freshness,
    FreshnessEvent,
    Location,
    Outcome,
    OutcomeRow,
    Section,
    ShoppingItem,
)
from app.modules.inventory.infrastructure.models import (
    BarcodeProduct,
    FoodCategory,
    FoodItem,
    InventoryEntry,
    StorageLocation,
    StorageSection,
    UsageRecord,
    WasteRecord,
)
from app.modules.inventory.infrastructure.models import (
    FreshnessEvent as EventRow,
)
from app.modules.inventory.infrastructure.models import (
    ShoppingItem as ShoppingRow,
)


class SqlStorageRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def list_tree(self, household_id: uuid.UUID) -> list[Location]:
        counts = (
            select(InventoryEntry.storage_section_id, func.count().label("n"))
            .where(InventoryEntry.household_id == household_id, InventoryEntry.status == "active")
            .group_by(InventoryEntry.storage_section_id)
            .subquery()
        )
        rows = (
            await self.session.execute(
                select(StorageLocation, StorageSection, func.coalesce(counts.c.n, 0))
                .join(StorageSection, StorageSection.storage_location_id == StorageLocation.id)
                .outerjoin(counts, counts.c.storage_section_id == StorageSection.id)
                .where(StorageLocation.household_id == household_id)
                .order_by(StorageLocation.name, StorageSection.name)
            )
        ).all()
        locations: dict[uuid.UUID, Location] = {}
        for loc, sec, n in rows:
            location = locations.setdefault(
                loc.id, Location(id=loc.id, name=loc.name, storage_type=loc.storage_type, description=loc.description, sections=[])
            )
            location.sections.append(
                Section(id=sec.id, name=sec.name, temperature=sec.temperature, zone=rules.zone_of(loc.storage_type, sec.temperature), item_count=n)
            )
        return list(locations.values())

    async def create_default(self, household_id: uuid.UUID) -> None:
        for name, storage_type, sections in rules.DEFAULT_STORAGE:
            location = StorageLocation(household_id=household_id, name=name, storage_type=storage_type)
            self.session.add(location)
            await self.session.flush()
            for section_name, temperature in sections:
                self.session.add(StorageSection(storage_location_id=location.id, name=section_name, temperature=temperature))
        await self.session.flush()

    async def owns_section(self, household_id: uuid.UUID, section_id: uuid.UUID) -> bool:
        found = await self.session.scalar(
            select(StorageSection.id)
            .join(StorageLocation, StorageSection.storage_location_id == StorageLocation.id)
            .where(StorageSection.id == section_id, StorageLocation.household_id == household_id)
        )
        return found is not None

    async def move_stock(self, source: uuid.UUID, target: uuid.UUID) -> None:
        """Every entry of `source` (any status, so history moves too) goes to the first section of `target` in the
        same zone, or its first section when it has no such zone; the shopping list moves too; then `source`'s storage
        is deleted."""
        into = [s for loc in await self.list_tree(target) for s in loc.sections]
        by_zone: dict[str, uuid.UUID] = {}
        for s in into:
            by_zone.setdefault(s.zone, s.id)
        for loc in await self.list_tree(source):
            for s in loc.sections:
                await self.session.execute(
                    update(InventoryEntry)
                    .where(InventoryEntry.storage_section_id == s.id)
                    .values(household_id=target, storage_section_id=by_zone.get(s.zone, into[0].id))
                )
        # The shopping list hangs off the household (ON DELETE CASCADE): move it before the caller deletes `source`
        await self.session.execute(update(ShoppingRow).where(ShoppingRow.household_id == source).values(household_id=target))
        await self.session.execute(delete(StorageLocation).where(StorageLocation.household_id == source))


class SqlCatalogRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    def _items(self) -> Select[FoodItem, str]:
        return select(FoodItem, FoodCategory.name).join(FoodCategory, FoodItem.category_id == FoodCategory.id)

    @staticmethod
    def _item(row: FoodItem, category: str) -> CatalogItem:
        return CatalogItem(
            id=row.id,
            category_id=row.category_id,
            category_name=category,
            name=row.name,
            default_unit=row.default_unit,
            freshness_supported=row.freshness_supported,
            default_shelf_life_days=row.default_shelf_life_days,
            is_active=row.is_active,
        )

    async def categories(self) -> list[Category]:
        rows = (await self.session.scalars(select(FoodCategory).order_by(FoodCategory.name))).all()
        return [Category(id=r.id, name=r.name, description=r.description) for r in rows]

    async def items(self, freshness_supported: bool | None, category_id: uuid.UUID | None) -> list[CatalogItem]:
        query = self._items().where(FoodItem.is_active.is_(True)).order_by(FoodItem.name)
        if freshness_supported is not None:
            query = query.where(FoodItem.freshness_supported.is_(freshness_supported))
        if category_id is not None:
            query = query.where(FoodItem.category_id == category_id)
        return [self._item(row, cat) for row, cat in (await self.session.execute(query)).all()]

    async def get_item(self, item_id: uuid.UUID) -> CatalogItem | None:
        found = (await self.session.execute(self._items().where(FoodItem.id == item_id))).first()
        return self._item(*found) if found else None


_name = func.coalesce(InventoryEntry.custom_name, FoodItem.name)


def _entries() -> Select[InventoryEntry, str, str | None, str, Decimal | None, str, str, str]:
    return (
        select(
            InventoryEntry,
            _name.label("name"),
            func.coalesce(FoodCategory.name, InventoryEntry.custom_category).label("category"),
            StorageSection.name.label("section"),
            StorageSection.temperature.label("temperature"),
            StorageLocation.name.label("location"),
            StorageLocation.storage_type.label("storage_type"),
            User.full_name.label("added_by"),
        )
        .join(StorageSection, InventoryEntry.storage_section_id == StorageSection.id)
        .outerjoin(User, InventoryEntry.user_id == User.id)
        .join(StorageLocation, StorageSection.storage_location_id == StorageLocation.id)
        .outerjoin(FoodItem, InventoryEntry.food_item_id == FoodItem.id)
        .outerjoin(FoodCategory, FoodItem.category_id == FoodCategory.id)
    )


def _entry(row: Any) -> Entry:
    e: InventoryEntry = row.InventoryEntry
    return Entry(
        id=e.id,
        food_item_id=e.food_item_id,
        name=row.name,
        category_name=row.category,
        storage_section_id=e.storage_section_id,
        section_name=row.section,
        location_name=row.location,
        zone=rules.zone_of(row.storage_type, row.temperature),
        quantity=e.quantity,
        unit=e.unit,
        image_url=e.image_url,
        purchase_date=e.purchase_date,
        expiry_date=e.expiry_date,
        status=e.status,  # type: ignore[arg-type]  # CHECK constraint keeps it to EntryStatus
        freshness_state=e.freshness_state,  # type: ignore[arg-type]  # CHECK constraint keeps it to Freshness
        freshness_checked_at=e.freshness_checked_at,
        source_assessment_id=e.source_assessment_id,
        created_at=e.created_at,
        added_by_id=e.user_id,
        added_by=row.added_by,
    )


Doer = aliased(User)  # who used or threw away, beside the entry's own adder


class SqlEntryRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def list(
        self, household_id: uuid.UUID, section_id: uuid.UUID | None, status: EntryStatus | None, query: str | None
    ) -> list[Entry]:
        q = _entries().where(InventoryEntry.household_id == household_id)
        if section_id is not None:
            q = q.where(InventoryEntry.storage_section_id == section_id)
        if status is not None:
            q = q.where(InventoryEntry.status == status)
        if query:
            q = q.where(_name.ilike(f"%{query}%"))  # bound parameter, not string SQL
        return [_entry(row) for row in (await self.session.execute(q)).all()]

    async def get(self, household_id: uuid.UUID, entry_id: uuid.UUID, *, lock: bool = False) -> Entry | None:
        """lock: SELECT ... FOR UPDATE of the entry row until the transaction ends, for read-modify-write (consume,
        discard). `of=` because the query outer-joins the catalogue, and Postgres cannot lock a nullable side."""
        q = _entries().where(InventoryEntry.id == entry_id, InventoryEntry.household_id == household_id)
        found = (await self.session.execute(q.with_for_update(of=InventoryEntry) if lock else q)).first()
        return _entry(found) if found else None

    async def add(self, household_id: uuid.UUID, user_id: uuid.UUID, values: dict[str, Any]) -> uuid.UUID:
        row = InventoryEntry(household_id=household_id, user_id=user_id, **values)
        self.session.add(row)
        await self.session.flush()
        return row.id

    async def update(self, entry_id: uuid.UUID, values: dict[str, Any]) -> None:
        await self.session.execute(update(InventoryEntry).where(InventoryEntry.id == entry_id).values(**values))

    async def delete(self, entry_id: uuid.UUID) -> None:
        await self.session.execute(delete(InventoryEntry).where(InventoryEntry.id == entry_id))

    async def add_outcome(
        self, kind: Outcome, user_id: uuid.UUID, entry_id: uuid.UUID, quantity: Decimal, unit: str, reason: str | None
    ) -> None:
        record = UsageRecord if kind == "consumed" else WasteRecord
        self.session.add(record(inventory_entry_id=entry_id, user_id=user_id, quantity=quantity, unit=unit, reason=reason))
        await self.session.flush()

    async def add_event(self, entry_id: uuid.UUID, user_id: uuid.UUID, state: Freshness, source: EventSource) -> None:
        self.session.add(EventRow(inventory_entry_id=entry_id, user_id=user_id, freshness_state=state, source=source))
        await self.session.flush()

    async def history(self, entry_id: uuid.UUID) -> builtins.list[FreshnessEvent]:
        """States set, then uses and throw-aways, oldest first, each with the person's name."""
        rows = await self.session.execute(
            select(EventRow, User.full_name).outerjoin(User, EventRow.user_id == User.id).where(EventRow.inventory_entry_id == entry_id)
        )
        out = [FreshnessEvent(r.freshness_state, r.source, r.recorded_at, "state", name) for r, name in rows]  # type: ignore[arg-type]  # CHECKs
        kinds: tuple[tuple[str, type[UsageRecord | WasteRecord]], ...] = (("used", UsageRecord), ("discarded", WasteRecord))
        for kind, record in kinds:
            done = await self.session.execute(
                select(record.recorded_at, record.quantity, record.unit, User.full_name)
                .outerjoin(User, record.user_id == User.id)
                .where(record.inventory_entry_id == entry_id)
            )
            out += [FreshnessEvent(None, None, d.recorded_at, kind, d.full_name, d.quantity, d.unit) for d in done]
        return sorted(out, key=lambda e: e.recorded_at)

    async def outcome_counts(self, household_id: uuid.UUID, since: date) -> dict[date, tuple[int, int]]:
        counts: dict[date, list[int]] = {}
        records: tuple[type[UsageRecord | WasteRecord], ...] = (UsageRecord, WasteRecord)
        for i, record in enumerate(records):
            day = cast(record.recorded_at, Date)
            rows = await self.session.execute(
                select(day, func.count())
                .join(InventoryEntry, InventoryEntry.id == record.inventory_entry_id)
                .where(InventoryEntry.household_id == household_id, day >= since)
                .group_by(day)
            )
            for d, n in rows.all():
                counts.setdefault(d, [0, 0])[i] = n
        return {d: (u, w) for d, (u, w) in counts.items()}

    async def commit(self) -> None:
        await self.session.commit()


def _shopping(r: ShoppingRow) -> ShoppingItem:
    return ShoppingItem(
        id=r.id,
        name=r.name,
        food_item_id=r.food_item_id,
        quantity=r.quantity,
        unit=r.unit,
        zone=r.zone,  # type: ignore[arg-type]  # CHECK keeps it to Zone
        source=r.source,  # type: ignore[arg-type]  # CHECK keeps it to ShoppingSource
        is_done=r.is_done,
        done_at=r.done_at,
        created_at=r.created_at,
        added_by=tuple(r.added_by or ()),
        category=r.category,
    )


class SqlShoppingRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def list(self, household_id: uuid.UUID, limit: int = 100, offset: int = 0) -> builtins.list[ShoppingItem]:
        rows = await self.session.scalars(
            select(ShoppingRow)
            .where(ShoppingRow.household_id == household_id)
            .order_by(ShoppingRow.is_done, ShoppingRow.done_at.desc(), ShoppingRow.created_at)
            .limit(limit)
            .offset(offset)
        )
        return [_shopping(r) for r in rows]

    async def get(self, household_id: uuid.UUID, item_id: uuid.UUID) -> ShoppingItem | None:
        row = await self.session.scalar(select(ShoppingRow).where(ShoppingRow.id == item_id, ShoppingRow.household_id == household_id))
        return _shopping(row) if row else None

    async def find_open(self, household_id: uuid.UUID, name: str) -> builtins.list[ShoppingItem]:
        rows = await self.session.scalars(
            select(ShoppingRow)
            .where(ShoppingRow.household_id == household_id, ShoppingRow.is_done.is_(False), func.lower(ShoppingRow.name) == name.lower())
            .order_by(ShoppingRow.created_at)
        )
        return [_shopping(r) for r in rows]

    async def category_of(self, household_id: uuid.UUID, name: str) -> str | None:
        lower = name.lower()
        found = await self.session.scalar(
            select(FoodCategory.name).join(FoodItem, FoodItem.category_id == FoodCategory.id).where(func.lower(FoodItem.name) == lower).limit(1)
        )
        if found:
            return found
        return await self.session.scalar(
            select(func.coalesce(InventoryEntry.custom_category, FoodCategory.name))
            .outerjoin(FoodItem, FoodItem.id == InventoryEntry.food_item_id)
            .outerjoin(FoodCategory, FoodCategory.id == FoodItem.category_id)
            .where(InventoryEntry.household_id == household_id, func.lower(func.coalesce(InventoryEntry.custom_name, FoodItem.name)) == lower)
            .order_by(InventoryEntry.created_at.desc())
            .limit(1)
        )

    async def names(self, user_ids: set[uuid.UUID]) -> dict[uuid.UUID, str]:
        if not user_ids:
            return {}
        rows = await self.session.execute(select(User.id, User.full_name).where(User.id.in_(user_ids)))
        return {r.id: r.full_name for r in rows}

    async def clear_bought(self, household_id: uuid.UUID, names: set[str]) -> None:
        """Also when the food stocked says more than the list did: "Sữa tươi Vinamilk" (a barcode) for "Sữa tươi"."""
        if names:
            starts = [func.starts_with(f"{n} ", func.lower(ShoppingRow.name) + " ") for n in names]
            await self.session.execute(delete(ShoppingRow).where(ShoppingRow.household_id == household_id, ShoppingRow.is_done.is_(True), or_(*starts)))

    async def add(self, household_id: uuid.UUID, user_id: uuid.UUID, values: dict[str, Any]) -> uuid.UUID:
        row = ShoppingRow(household_id=household_id, user_id=user_id, **values)
        self.session.add(row)
        await self.session.flush()
        return row.id

    async def update(self, item_id: uuid.UUID, values: dict[str, Any]) -> None:
        await self.session.execute(update(ShoppingRow).where(ShoppingRow.id == item_id).values(**values))

    async def delete(self, item_id: uuid.UUID) -> None:
        await self.session.execute(delete(ShoppingRow).where(ShoppingRow.id == item_id))

    async def commit(self) -> None:
        await self.session.commit()


class SqlRecordRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def outcome_rows(self, household_id: uuid.UUID, start: date, end: date) -> list[OutcomeRow]:
        out: list[OutcomeRow] = []
        kinds: tuple[tuple[Outcome, type[UsageRecord | WasteRecord]], ...] = (("consumed", UsageRecord), ("discarded", WasteRecord))
        for kind, record in kinds:
            day = cast(record.recorded_at, Date)
            q = (
                _entries()
                .add_columns(record.recorded_at, record.quantity, record.unit, record.reason, Doer.full_name.label("doer"))
                .join(record, record.inventory_entry_id == InventoryEntry.id)
                .outerjoin(Doer, record.user_id == Doer.id)
                .where(InventoryEntry.household_id == household_id, day >= start, day < end)
            )
            for row in (await self.session.execute(q)).all():
                out.append(OutcomeRow(row.recorded_at, kind, row.name, row.category, row.quantity, row.unit, row.reason, row.doer))
        return sorted(out, key=lambda r: r.at)

    async def finished_by(self, user_id: uuid.UUID) -> tuple[int, int]:
        """Foods this person finished, ever: used up, thrown away. A food counts once, by how it ended."""

        async def ended(status: Outcome, record: type[UsageRecord | WasteRecord]) -> int:
            q = (
                select(func.count(func.distinct(InventoryEntry.id)))
                .join(record, record.inventory_entry_id == InventoryEntry.id)
                .where(record.user_id == user_id, InventoryEntry.status == status)
            )
            return await self.session.scalar(q) or 0

        return await ended("consumed", UsageRecord), await ended("discarded", WasteRecord)

    async def finished_since(self, household_id: uuid.UUID, since: date) -> list[Finished]:
        out: list[Finished] = []
        kinds: tuple[tuple[Outcome, type[UsageRecord | WasteRecord]], ...] = (("consumed", UsageRecord), ("discarded", WasteRecord))
        for kind, record in kinds:
            q = (
                _entries()
                .add_columns(record.recorded_at)
                .join(record, record.inventory_entry_id == InventoryEntry.id)
                .where(InventoryEntry.household_id == household_id, InventoryEntry.status != "active", cast(record.recorded_at, Date) >= since)
            )
            for row in (await self.session.execute(q)).all():
                e = _entry(row)
                out.append(Finished(e.name, e.food_item_id, e.unit, e.zone, kind, row.recorded_at))
        return out

    async def activity(self, household_id: uuid.UUID, since: datetime) -> list[Activity]:
        """A removed entry takes its lines with it (its records cascade), and so does a bought item a scan stocked."""
        added = await self.session.execute(
            select(InventoryEntry.created_at, InventoryEntry.user_id, User.full_name, _name.label("name"))
            .outerjoin(User, InventoryEntry.user_id == User.id)
            .outerjoin(FoodItem, InventoryEntry.food_item_id == FoodItem.id)
            .where(InventoryEntry.household_id == household_id, InventoryEntry.created_at >= since)
        )
        out = [Activity(r.created_at, "added", r.user_id, r.full_name, r.name) for r in added]
        kinds: tuple[tuple[ActivityKind, type[UsageRecord | WasteRecord]], ...] = (("used", UsageRecord), ("discarded", WasteRecord))
        for kind, record in kinds:
            done = await self.session.execute(
                select(record.recorded_at, record.user_id, User.full_name, _name.label("name"), record.quantity, record.unit)
                .join(InventoryEntry, InventoryEntry.id == record.inventory_entry_id)
                .outerjoin(FoodItem, InventoryEntry.food_item_id == FoodItem.id)
                .outerjoin(User, record.user_id == User.id)
                .where(InventoryEntry.household_id == household_id, record.recorded_at >= since)
            )
            out += [Activity(r.recorded_at, kind, r.user_id, r.full_name, r.name, r.quantity, r.unit) for r in done]
        cart = await self.session.execute(
            select(ShoppingRow.created_at, ShoppingRow.user_id, User.full_name, ShoppingRow.name, ShoppingRow.quantity, ShoppingRow.unit)
            .outerjoin(User, ShoppingRow.user_id == User.id)
            .where(ShoppingRow.household_id == household_id, ShoppingRow.created_at >= since)
        )
        out += [Activity(r.created_at, "cart", r.user_id, r.full_name, r.name, r.quantity, r.unit) for r in cart]
        return sorted(out, key=lambda a: a.at, reverse=True)


class SqlBarcodeCache:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get(self, code: str, fresh_since: datetime) -> BarcodeLookup | None:
        r = await self.session.get(BarcodeProduct, code)
        if r is None or r.fetched_at < fresh_since:
            return None
        return BarcodeLookup(code, r.name is not None, r.name, r.brand, r.quantity_text, r.category, r.image_url)

    async def save(self, lookup: BarcodeLookup) -> None:
        await self.session.merge(
            BarcodeProduct(
                code=lookup.code,
                name=lookup.name,
                brand=lookup.brand,
                quantity_text=lookup.quantity,
                category=lookup.category,
                image_url=lookup.image_url,
                fetched_at=func.now(),
            )
        )
        await self.session.flush()

    async def commit(self) -> None:
        await self.session.commit()
