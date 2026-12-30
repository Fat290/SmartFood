import uuid
from collections import Counter
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from decimal import Decimal
from typing import Any

from app.core.exceptions import InvalidInput, NotFound
from app.modules.inventory.domain import rules
from app.modules.inventory.domain.entities import (
    CatalogItem,
    Category,
    DayOutcome,
    Entry,
    EntryStatus,
    Freshness,
    FreshnessEvent,
    Location,
    Outcome,
    Summary,
)
from app.modules.inventory.domain.repositories import (
    CatalogRepository,
    EntryRepository,
    StorageRepository,
)


@dataclass(frozen=True)
class NewEntry:
    storage_section_id: uuid.UUID
    quantity: Decimal
    food_item_id: uuid.UUID | None = None
    custom_name: str | None = None
    custom_category: str | None = None
    unit: str | None = None
    purchase_date: date | None = None
    expiry_date: date | None = None
    freshness_state: Freshness | None = None
    image_url: str | None = None
    source_assessment_id: uuid.UUID | None = None  # the AI assessment it came from (scan confirm)


async def list_storage(storage: StorageRepository, household_id: uuid.UUID) -> list[Location]:
    return await storage.list_tree(household_id)


async def list_categories(catalog: CatalogRepository) -> list[Category]:
    return await catalog.categories()


async def list_catalog_items(
    catalog: CatalogRepository, freshness_supported: bool | None, category_id: uuid.UUID | None
) -> list[CatalogItem]:
    return await catalog.items(freshness_supported, category_id)


async def list_entries(
    entries: EntryRepository,
    household_id: uuid.UUID,
    section_id: uuid.UUID | None = None,
    status: EntryStatus | None = "active",
    query: str | None = None,
    limit: int | None = None,
    offset: int = 0,
) -> list[Entry]:
    """UC3 order: Rotten, then Semi-Fresh, then by the nearest date. The page is cut after the sort, so it keeps
    that order (a household's stock is small enough to sort whole)."""
    ranked = sorted(await entries.list(household_id, section_id, status, query), key=rules.urgency_key)
    return ranked[offset : None if limit is None else offset + limit]


async def _owned_entry(entries: EntryRepository, household_id: uuid.UUID, entry_id: uuid.UUID) -> Entry:
    entry = await entries.get(household_id, entry_id)
    if entry is None:
        raise NotFound("Inventory entry not found")
    return entry


async def _check_section(storage: StorageRepository, household_id: uuid.UUID, section_id: uuid.UUID) -> None:
    if not await storage.owns_section(household_id, section_id):
        raise NotFound("Storage section not found")


async def create_entry(
    entries: EntryRepository,
    storage: StorageRepository,
    catalog: CatalogRepository,
    household_id: uuid.UUID,
    user_id: uuid.UUID,
    new: NewEntry,
    *,
    commit: bool = True,
) -> Entry:
    """commit=False lets a caller add several entries in one transaction (scan confirm) and commit once."""
    if new.food_item_id is None and not new.custom_name:
        raise InvalidInput("Give a food_item_id or a custom_name")
    await _check_section(storage, household_id, new.storage_section_id)
    item = await catalog.get_item(new.food_item_id) if new.food_item_id else None
    if new.food_item_id and item is None:
        raise NotFound("Food item not found")
    unit = new.unit or (item.default_unit if item else None)
    if not unit:
        raise InvalidInput("Give a unit for a food that is not in the catalogue")
    purchased = new.purchase_date or date.today()
    expiry = new.expiry_date
    if expiry is None and item and item.default_shelf_life_days is not None:
        # shortcut: catalogue default from the purchase day; advisory-3.3a replaces it with FoodKeeper per zone
        expiry = purchased + timedelta(days=item.default_shelf_life_days)
    entry_id = await entries.add(
        household_id,
        user_id,
        {
            "food_item_id": new.food_item_id,
            "custom_name": new.custom_name,
            "custom_category": new.custom_category,
            "storage_section_id": new.storage_section_id,
            "quantity": new.quantity,
            "unit": unit,
            "purchase_date": purchased,
            "expiry_date": expiry,
            "freshness_state": new.freshness_state,
            "freshness_checked_at": datetime.now().astimezone() if new.freshness_state else None,
            "image_url": new.image_url,
            "source_assessment_id": new.source_assessment_id,
        },
    )
    if new.freshness_state:
        await entries.add_event(entry_id, user_id, new.freshness_state, "scan" if new.source_assessment_id else "user")
    if commit:
        await entries.commit()
    return await _owned_entry(entries, household_id, entry_id)


async def update_entry(
    entries: EntryRepository,
    storage: StorageRepository,
    household_id: uuid.UUID,
    user_id: uuid.UUID,
    entry_id: uuid.UUID,
    changes: dict[str, Any],
    *,
    rechecked: bool = False,
) -> Entry:
    """Partial update of the fields sent. A manual freshness change is the user's override (rule 1, HITL); every
    state set, or confirmed again on a re-check, is added to the entry's history (UC8)."""
    before = await _owned_entry(entries, household_id, entry_id)
    if before.status != "active":  # eaten or thrown away: its records stay as they were
        raise InvalidInput(f"This entry is already {before.status}")
    if "custom_name" in changes and changes["custom_name"] is None and before.food_item_id is None:
        raise InvalidInput("A food typed by hand needs a name")
    if changes.get("storage_section_id"):
        await _check_section(storage, household_id, changes["storage_section_id"])
    state = changes.get("freshness_state")
    if rechecked and state is None:
        raise InvalidInput("A re-check needs the state you found")
    if state and (rechecked or state != before.freshness_state):
        changes["freshness_checked_at"] = datetime.now().astimezone()
        await entries.add_event(entry_id, user_id, state, "recheck" if rechecked else "user")
    if changes:
        await entries.update(entry_id, changes)
        await entries.commit()
    return await _owned_entry(entries, household_id, entry_id)


async def history(entries: EntryRepository, household_id: uuid.UUID, entry_id: uuid.UUID) -> list[FreshnessEvent]:
    await _owned_entry(entries, household_id, entry_id)
    return await entries.history(entry_id)


async def delete_entry(entries: EntryRepository, household_id: uuid.UUID, entry_id: uuid.UUID) -> None:
    await _owned_entry(entries, household_id, entry_id)
    await entries.delete(entry_id)
    await entries.commit()


async def take_outcome(
    entries: EntryRepository,
    household_id: uuid.UUID,
    user_id: uuid.UUID,
    entry_id: uuid.UUID,
    kind: Outcome,
    quantity_used: Decimal,
    reason: str | None,
) -> Entry:
    """UC5 / UC9: take some or all of an entry. The rest stays active; at zero it becomes consumed or discarded.
    The row is locked while it is read and written: two members (or a double tap) taking from the same entry at once
    queue up instead of both reading the old quantity and logging the food twice. Not committed, so a cooked meal can
    take several foods in one go; returns the entry as it was."""
    entry = await entries.get(household_id, entry_id, lock=True)
    if entry is None:
        raise NotFound("Inventory entry not found")
    if entry.status != "active":
        raise InvalidInput(f"This entry is already {entry.status}")
    left = rules.take(entry.quantity, quantity_used)
    await entries.add_outcome(kind, user_id, entry_id, quantity_used, entry.unit, reason)
    await entries.update(entry_id, {"quantity": left, **({"status": kind} if left == 0 else {})})
    return entry


async def record_outcome(
    entries: EntryRepository,
    household_id: uuid.UUID,
    user_id: uuid.UUID,
    entry_id: uuid.UUID,
    kind: Outcome,
    quantity_used: Decimal,
    reason: str | None,
) -> Entry:
    """take_outcome for one food on its own."""
    await take_outcome(entries, household_id, user_id, entry_id, kind, quantity_used, reason)
    await entries.commit()
    return await _owned_entry(entries, household_id, entry_id)


async def summary(entries: EntryRepository, household_id: uuid.UUID, today: date) -> Summary:
    active = await entries.list(household_id, None, "active", None)
    states = Counter(e.freshness_state for e in active)
    since = today - timedelta(days=29)
    counts = await entries.outcome_counts(household_id, since)
    month = [
        DayOutcome(day=d, used=counts.get(d, (0, 0))[0], discarded=counts.get(d, (0, 0))[1])
        for d in (since + timedelta(days=i) for i in range(30))
    ]
    return Summary(
        total_items=len(active),
        fresh_count=states["Fresh"],
        semi_fresh_count=states["Semi-Fresh"],
        rotten_count=states["Rotten"],
        unassessed_count=states[None],
        expiring_soon_count=sum(rules.is_expiring_soon(e, today) for e in active),
        freshness_score=rules.freshness_score(e.freshness_state for e in active),
        last_7_days=month[-7:],
        last_30_days=month,
    )
