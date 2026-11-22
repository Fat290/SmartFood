"""Shopping list, waste report and barcode lookup (inventory context)."""

import uuid
from collections.abc import Awaitable, Callable
from datetime import date, datetime, timedelta
from decimal import Decimal
from typing import Any

from app.core.exceptions import Conflict, InvalidInput, NotFound
from app.modules.inventory.application.use_cases import NewEntry, create_entry
from app.modules.inventory.domain import reports
from app.modules.inventory.domain.entities import (
    BarcodeLookup,
    Entry,
    Finished,
    OutcomeRow,
    ShoppingItem,
    ShoppingSource,
    WasteReport,
    Zone,
)
from app.modules.inventory.domain.repositories import (
    BarcodeCache,
    CatalogRepository,
    EntryRepository,
    RecordRepository,
    ShoppingRepository,
    StorageRepository,
)

DONE_VISIBLE = timedelta(hours=12)  # ticked-off items stay on the list this long, so a mis-tap can be seen
BARCODE_FRESH = timedelta(days=30)

ProductLookup = Callable[[str], Awaitable[BarcodeLookup]]


async def list_items(
    shopping: ShoppingRepository, household_id: uuid.UUID, now: datetime, limit: int = 100, offset: int = 0
) -> list[ShoppingItem]:
    return await shopping.list(household_id, now - DONE_VISIBLE, limit, offset)


async def _item(shopping: ShoppingRepository, household_id: uuid.UUID, item_id: uuid.UUID) -> ShoppingItem:
    item = await shopping.get(household_id, item_id)
    if item is None:
        raise NotFound("Shopping item not found")
    return item


async def add_item(
    shopping: ShoppingRepository,
    catalog: CatalogRepository,
    household_id: uuid.UUID,
    user_id: uuid.UUID,
    *,
    name: str,
    food_item_id: uuid.UUID | None = None,
    quantity: Decimal | None = None,
    unit: str | None = None,
    zone: Zone = "Fridge",
    source: ShoppingSource = "manual",
) -> ShoppingItem:
    """Adding a food that is already on the list returns the open item instead of a duplicate."""
    name = name.strip()
    if not name:
        raise InvalidInput("Give a name")
    existing = await shopping.find_open(household_id, name)
    if existing:
        return existing
    if food_item_id and await catalog.get_item(food_item_id) is None:
        raise NotFound("Food item not found")
    values = {"name": name, "food_item_id": food_item_id, "quantity": quantity, "unit": unit, "zone": zone, "source": source}
    item_id = await shopping.add(household_id, user_id, values)
    await shopping.commit()
    return await _item(shopping, household_id, item_id)


async def update_item(shopping: ShoppingRepository, household_id: uuid.UUID, item_id: uuid.UUID, changes: dict[str, Any], now: datetime) -> ShoppingItem:
    """Name, amount, zone, or ticking off / back on without stocking it."""
    await _item(shopping, household_id, item_id)
    if "is_done" in changes:
        changes["done_at"] = now if changes["is_done"] else None
    if changes:
        await shopping.update(item_id, changes)
        await shopping.commit()
    return await _item(shopping, household_id, item_id)


async def delete_item(shopping: ShoppingRepository, household_id: uuid.UUID, item_id: uuid.UUID) -> None:
    await _item(shopping, household_id, item_id)
    await shopping.delete(item_id)
    await shopping.commit()


async def buy_item(
    shopping: ShoppingRepository,
    entries: EntryRepository,
    storage: StorageRepository,
    catalog: CatalogRepository,
    household_id: uuid.UUID,
    user_id: uuid.UUID,
    item_id: uuid.UUID,
    expiry_date: date | None,
    now: datetime,
) -> Entry:
    """Tick off and put into stock in one transaction: a new entry in the item's zone, not yet checked for freshness."""
    item = await _item(shopping, household_id, item_id)
    if item.is_done:
        raise Conflict(f"{item.name} is already ticked off")
    sections = [s for loc in await storage.list_tree(household_id) for s in loc.sections]
    section = next((s for s in sections if s.zone == item.zone), sections[0] if sections else None)
    if section is None:
        raise InvalidInput("This kitchen has no storage to put it in")
    new = NewEntry(
        storage_section_id=section.id,
        quantity=item.quantity or Decimal(1),
        food_item_id=item.food_item_id,
        custom_name=None if item.food_item_id else item.name,
        unit=item.unit or (None if item.food_item_id else "pcs"),
        expiry_date=expiry_date,
    )
    entry = await create_entry(entries, storage, catalog, household_id, user_id, new, commit=False)
    await shopping.update(item.id, {"is_done": True, "done_at": now})
    await shopping.commit()
    return entry


async def suggestions(
    records: RecordRepository, entries: EntryRepository, shopping: ShoppingRepository, household_id: uuid.UUID, today: date, now: datetime
) -> list[Finished]:
    finished = await records.finished_since(household_id, today - timedelta(days=reports.SUGGEST_DAYS))
    in_stock = {e.name.lower() for e in await entries.list(household_id, None, "active", None)}
    on_list = {i.name.lower() for i in await shopping.list(household_id, now) if not i.is_done}
    return reports.suggestions(finished, in_stock, on_list)


async def waste_report(records: RecordRepository, household_id: uuid.UUID, month: str) -> tuple[WasteReport, list[OutcomeRow]]:
    start, end = reports.month_range(month)
    rows = await records.outcome_rows(household_id, start, end)
    return reports.waste_report(rows, start, end), rows


async def barcode(cache: BarcodeCache, lookup: ProductLookup, code: str, now: datetime) -> BarcodeLookup:
    """Cached for 30 days, found or not, so a code is looked up at most once a month."""
    cached = await cache.get(code, now - BARCODE_FRESH)
    if cached:
        return cached
    found = await lookup(code)
    await cache.save(found)
    await cache.commit()
    return found
