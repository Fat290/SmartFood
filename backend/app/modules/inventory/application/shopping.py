"""Shopping list, waste report and barcode lookup (inventory context)."""

import uuid
from collections import Counter
from collections.abc import Awaitable, Callable
from datetime import date, datetime, timedelta
from decimal import Decimal
from typing import Any

from app.core.exceptions import InvalidInput, NotFound
from app.modules.inventory.domain import reports
from app.modules.inventory.domain.entities import (
    Activity,
    BarcodeLookup,
    Finished,
    MemberActivity,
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
)
from app.modules.inventory.domain.shopping import merged

BARCODE_FRESH = timedelta(days=30)

ProductLookup = Callable[[str], Awaitable[BarcodeLookup]]


async def list_items(shopping: ShoppingRepository, household_id: uuid.UUID, limit: int = 100, offset: int = 0) -> list[ShoppingItem]:
    return await shopping.list(household_id, limit, offset)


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
    category: str | None = None,
) -> ShoppingItem:
    """The list is shared by the household: a food already open on it with a unit that converts (same name, any case)
    gets this amount added and this person among its adders, instead of a second row (2026-11-27)."""
    name = name.strip()
    if not name:
        raise InvalidInput("Give a name")
    for open_item in await shopping.find_open(household_id, name):
        total = merged(open_item.quantity, open_item.unit, quantity, unit)
        if total is None:
            continue
        adders = [*open_item.added_by, *([user_id] if user_id not in open_item.added_by else [])]
        await shopping.update(open_item.id, {"quantity": total, "unit": open_item.unit or unit, "added_by": adders})
        await shopping.commit()
        return await _item(shopping, household_id, open_item.id)
    food = await catalog.get_item(food_item_id) if food_item_id else None
    if food_item_id and food is None:
        raise NotFound("Food item not found")
    if food is None and category is None:
        category = await shopping.category_of(household_id, name)  # the catalogue's, or the household's own food's
    values = {
        "name": name,
        "food_item_id": food_item_id,
        "quantity": quantity,
        "unit": unit,
        "zone": zone,
        "source": source,
        "added_by": [user_id],
        "category": food.category_name if food else (category or "Other"),
    }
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


async def suggestions(
    records: RecordRepository, entries: EntryRepository, shopping: ShoppingRepository, household_id: uuid.UUID, today: date
) -> list[Finished]:
    finished = await records.finished_since(household_id, today - timedelta(days=reports.SUGGEST_DAYS))
    in_stock = {e.name.lower() for e in await entries.list(household_id, None, "active", None)}
    on_list = {i.name.lower() for i in await shopping.list(household_id) if not i.is_done}
    return reports.suggestions(finished, in_stock, on_list)


async def clear_bought(shopping: ShoppingRepository, household_id: uuid.UUID, names: set[str]) -> None:
    """These foods were stocked (a scan, a barcode, typed in): their bought items leave the list."""
    await shopping.clear_bought(household_id, {n.strip().lower() for n in names if n.strip()})
    await shopping.commit()


async def waste_report(records: RecordRepository, household_id: uuid.UUID, month: str) -> tuple[WasteReport, list[OutcomeRow]]:
    start, end = reports.month_range(month)
    rows = await records.outcome_rows(household_id, start, end)
    return reports.waste_report(rows, start, end), rows


FEED_DAYS, FEED_MAX, MEMBER_DAYS = 7, 200, 30


async def activity(records: RecordRepository, household_id: uuid.UUID, now: datetime) -> tuple[list[Activity], list[MemberActivity]]:
    """The shared kitchen's feed (7 days, newest first) and what each person did in 30 days. The shopping list is in the
    feed only: the counts are about food."""
    rows = await records.activity(household_id, now - timedelta(days=MEMBER_DAYS))
    counts: dict[uuid.UUID, Counter[str]] = {}
    for a in rows:
        if a.user_id and a.kind != "cart":
            counts.setdefault(a.user_id, Counter())[a.kind] += 1
    week = now - timedelta(days=FEED_DAYS)
    feed = [a for a in rows if a.at >= week][:FEED_MAX]
    return feed, [MemberActivity(u, c["added"], c["used"], c["discarded"]) for u, c in counts.items()]


async def barcode(cache: BarcodeCache, lookup: ProductLookup, code: str, now: datetime) -> BarcodeLookup:
    """Cached for 30 days, found or not, so a code is looked up at most once a month."""
    cached = await cache.get(code, now - BARCODE_FRESH)
    if cached:
        return cached
    found = await lookup(code)
    await cache.save(found)
    await cache.commit()
    return found
