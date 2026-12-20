import logging
import uuid
from collections import defaultdict
from collections.abc import Awaitable, Callable
from datetime import date, datetime, timedelta
from typing import Protocol

from app.core.exceptions import NotFound
from app.modules.advisory.domain import notifications as notify
from app.modules.advisory.domain.plan import Meal
from app.modules.advisory.domain.rag import Embedder, Source
from app.modules.advisory.domain.recipes import (
    Recipe,
    Stock,
    Suggestion,
    browse,
    plan_week,
    suggest,
)
from app.modules.advisory.domain.shelf_life import (
    FoodKeeperRecord,
    Prediction,
    ZoneAdvice,
    match_record,
    predict,
    zone_advice,
)
from app.modules.advisory.domain.shopping_ideas import _allergic
from app.modules.inventory.domain import rules as inventory_rules
from app.modules.inventory.domain.entities import Entry
from app.modules.inventory.domain.repositories import CatalogRepository, EntryRepository
from app.modules.notification.infrastructure.models import Notification


class AdvisoryRepository(Protocol):
    async def save_prediction(self, entry_id: uuid.UUID, p: Prediction) -> None: ...
    async def latest_use_by(self, entry_ids: list[uuid.UUID]) -> dict[uuid.UUID, date]: ...
    async def members(
        self, household_id: uuid.UUID | None = None
    ) -> list[tuple[uuid.UUID, uuid.UUID, int, int]]: ...  # (user, household, days before, hour) of everyone, or one household
    async def notified_since(self, user_id: uuid.UUID, since: datetime) -> set[tuple[uuid.UUID, str]]: ...  # (entry, type) pairs
    async def add_notification(
        self,
        user_id: uuid.UUID,
        entry_id: uuid.UUID,
        type_: str,
        message: str,
        at: datetime,
    ) -> None: ...
    async def notifications(self, user_id: uuid.UUID, unread_only: bool, limit: int, offset: int = 0) -> list[Notification]: ...
    async def mark_read(self, user_id: uuid.UUID, notification_id: uuid.UUID) -> Notification | None: ...
    async def mark_all_read(self, user_id: uuid.UUID) -> int: ...
    async def recipes(self) -> list[Recipe]: ...
    async def search(self, vector: list[float], k: int) -> list[Source]: ...
    async def commit(self) -> None: ...


log = logging.getLogger(__name__)

# A food the name tables miss ("mướp đắng", "nhãn") is looked up by meaning in the FoodKeeper vectors. Stricter than
# the chat's MIN_SIMILARITY because the answer becomes a best-before date. shortcut: 0.65 picked by hand on a few
# names, cached per process; tune on the real names users type
SEMANTIC_MIN = 0.65
_semantic_cache: dict[str, int | None] = {}


async def find_record(
    name: str,
    records: tuple[FoodKeeperRecord, ...],
    advisory: AdvisoryRepository,
    embedder: Embedder | None,
) -> FoodKeeperRecord | None:
    """FoodKeeper record of a food: the name tables first, then the closest FoodKeeper chunk by meaning. None when
    nothing is close enough or the embedding call fails (no date is better than a guessed one)."""
    found = match_record(name, list(records))
    key = " ".join(name.lower().split())
    if found or embedder is None or not key:
        return found
    if key not in _semantic_cache:
        try:
            hits = await advisory.search(await embedder.embed_query(name), 1)
        except Exception:  # quota / network: no record now, try again next time
            log.warning("FoodKeeper search by meaning failed for %r", name, exc_info=True)
            return None
        best = hits[0] if hits else None
        ok = best is not None and best.similarity >= SEMANTIC_MIN and best.chunk_id.startswith("foodkeeper:")
        _semantic_cache[key] = int(best.chunk_id.split(":")[1]) if ok and best else None
    record_id = _semantic_cache[key]
    return next((r for r in records if r.id == record_id), None) if record_id is not None else None


async def calculate_predictions(
    advisory: AdvisoryRepository,
    entries: EntryRepository,
    catalog: CatalogRepository,
    records: tuple[FoodKeeperRecord, ...],
    household_id: uuid.UUID,
    today: date,
    entry_ids: list[uuid.UUID] | None = None,
    set_expiry_for: set[uuid.UUID] | None = None,
    embedder: Embedder | None = None,
) -> list[tuple[Entry, Prediction]]:
    """One prediction row per active entry (or the given ones). For entries in `set_expiry_for` (no date from the
    user) a predicted use-by date also becomes the entry's best-before date."""
    active = await entries.list(household_id, None, "active", None)
    chosen = [e for e in active if entry_ids is None or e.id in entry_ids]
    out = []
    for e in chosen:
        item = await catalog.get_item(e.food_item_id) if e.food_item_id else None
        p = predict(
            freshness=e.freshness_state,
            zone=e.zone,
            purchase_date=e.purchase_date,
            today=today,
            record=await find_record(e.name, records, advisory, embedder) if records else None,
            catalog_days=item.default_shelf_life_days if item else None,
        )
        await advisory.save_prediction(e.id, p)
        if set_expiry_for and e.id in set_expiry_for and p.use_by:
            await entries.update(e.id, {"expiry_date": p.use_by})
        out.append((e, p))
    await advisory.commit()
    return out


async def storage_advice(
    entries: EntryRepository,
    catalog: CatalogRepository,
    records: tuple[FoodKeeperRecord, ...],
    household_id: uuid.UUID,
    entry_id: uuid.UUID,
    today: date,
    advisory: AdvisoryRepository | None = None,
    embedder: Embedder | None = None,
) -> tuple[Entry, FoodKeeperRecord | None, list[ZoneAdvice]]:
    """Read-only (nothing is saved): the FoodKeeper record of one entry and what it says per zone, for the fridge
    studio's Preservation Inspector and its "move to" buttons."""
    entry = await entries.get(household_id, entry_id)
    if entry is None:
        raise NotFound("Inventory entry not found")
    item = await catalog.get_item(entry.food_item_id) if entry.food_item_id else None
    record = (
        (await find_record(entry.name, records, advisory, embedder) if advisory else match_record(entry.name, list(records))) if records else None
    )
    zones = zone_advice(
        freshness=entry.freshness_state, zone=entry.zone, purchase_date=entry.purchase_date, today=today, record=record,
        catalog_days=item.default_shelf_life_days if item else None,
    )  # fmt: skip
    return entry, record, zones


async def calendar(
    advisory: AdvisoryRepository,
    entries: EntryRepository,
    household_id: uuid.UUID,
    year: int,
    month: int,
    today: date,
) -> dict[date, list[Entry]]:
    """Active entries by the day they reach their date: the best-before date, else the latest predicted use-by.
    Semi-Fresh and Rotten sit on today: their state comes from a photo and no day count is promised (rule 1)."""
    active = await entries.list(household_id, None, "active", None)
    predicted = await advisory.latest_use_by([e.id for e in active if e.expiry_date is None])
    days: dict[date, list[Entry]] = defaultdict(list)
    for e in sorted(active, key=inventory_rules.urgency_key):
        day = today if e.freshness_state in ("Semi-Fresh", "Rotten") else e.expiry_date or predicted.get(e.id)
        if day and day.year == year and day.month == month:
            days[day].append(e)
    return dict(sorted(days.items()))


# Port to the notification context: deliver one message (language -> text) to the user's devices (Web Push); failures
# never raise
Push = Callable[[uuid.UUID, dict[str, str]], Awaitable[None]]


async def generate_notifications(
    advisory: AdvisoryRepository,
    entries: EntryRepository,
    user_id: uuid.UUID,
    household_id: uuid.UUID,
    today: date,
    push: Push | None = None,
    remind_days: int = notify.REMIND_DAYS,
    only: set[uuid.UUID] | None = None,
    reached_today: bool = False,
    planned: dict[uuid.UUID, Meal] | None = None,
) -> list[notify.Due]:
    """UC4: one reminder per user, entry and type per day at most; each household member gets their own. `only`: just
    these entries (they were added or changed this moment). `reached_today`: just food whose day has come today.
    `planned`: the coming meal that uses each food, named in its reminder.
    Returns what was created; all of it goes out as one push."""
    start = datetime.combine(today, datetime.min.time()).astimezone()
    created: list[notify.Due] = []
    done = await advisory.notified_since(user_id, start)  # one query, not one per entry
    for e in await entries.list(household_id, None, "active", None):
        left = inventory_rules.days_left(e, today)
        if (only is not None and e.id not in only) or (reached_today and not notify.just_reached(e.freshness_state, left, remind_days)):
            continue
        checked = (today - e.freshness_checked_at.date()).days if e.freshness_checked_at else None
        d = notify.due(
            e.name,
            e.freshness_state,
            left,
            checked,
            remind_days,
        )
        if d and (e.id, d.type) not in done:
            if planned and (meal := planned.get(e.id)):
                d = notify.with_meal(d, meal.day, meal.slot, meal.dish.name, today)
            await advisory.add_notification(user_id, e.id, d.type, d.message, datetime.now().astimezone())
            created.append(d)
    await advisory.commit()
    if push and created:
        await push(user_id, notify.digest(created))
    return created


async def list_notifications(
    advisory: AdvisoryRepository,
    user_id: uuid.UUID,
    unread_only: bool,
    limit: int = 20,
    offset: int = 0,
) -> list[Notification]:
    return await advisory.notifications(user_id, unread_only, limit, offset)


async def mark_read(advisory: AdvisoryRepository, user_id: uuid.UUID, notification_id: uuid.UUID) -> Notification:
    found = await advisory.mark_read(user_id, notification_id)
    if found is None:
        raise NotFound("Notification not found")
    await advisory.commit()
    return found


async def mark_all_read(advisory: AdvisoryRepository, user_id: uuid.UUID) -> int:
    count = await advisory.mark_all_read(user_id)
    await advisory.commit()
    return count


async def _stock(entries: EntryRepository, household_id: uuid.UUID, today: date) -> list[Stock]:
    return [
        Stock(
            e.id,
            e.food_item_id,
            e.freshness_state,
            inventory_rules.days_left(e, today),
            e.name,
        )
        for e in await entries.list(household_id, None, "active", None)
    ]


async def suggest_recipes(
    advisory: AdvisoryRepository,
    entries: EntryRepository,
    household_id: uuid.UUID,
    today: date,
    *,
    equipment: set[str],
    styles: set[str],
    max_minutes: int | None,
    servings: int,
    prioritize_expiring: bool,
) -> list[Suggestion]:
    stock = await _stock(entries, household_id, today)
    return suggest(
        await advisory.recipes(),
        stock,
        equipment=equipment,
        styles=styles,
        max_minutes=max_minutes,
        servings=servings,
        prioritize_expiring=prioritize_expiring,
    )


async def browse_recipes(
    advisory: AdvisoryRepository,
    entries: EntryRepository,
    household_id: uuid.UUID,
    today: date,
    *,
    query: str,
    equipment: set[str],
    max_minutes: int | None,
    allergies: list[str],
) -> list[Suggestion]:
    """The Cook tab's library ranking (allergens left out, kitchen food first, dishes not at home too) for the
    assistant (2026-12-20: it only knew the few recipes half at home and never checked allergens)."""
    return browse(
        await advisory.recipes(), await _stock(entries, household_id, today), query=query, equipment=equipment,
        styles=set(), max_minutes=max_minutes, vietnamese=False, allergic=lambda name: _allergic(name, allergies),
    )  # fmt: skip


async def plan_meals(
    advisory: AdvisoryRepository,
    entries: EntryRepository,
    household_id: uuid.UUID,
    today: date,
    *,
    equipment: set[str],
    styles: set[str],
    max_minutes: int | None,
    servings: int,
    days: int,
) -> tuple[list[tuple[date, Suggestion | None]], list[Stock]]:
    """A dinner for each of the next `days` days, using up what spoils first (see recipes.plan_week)."""
    meals, left = plan_week(
        await advisory.recipes(),
        await _stock(entries, household_id, today),
        equipment=equipment,
        styles=styles,
        max_minutes=max_minutes,
        servings=servings,
        days=days,
    )
    return [(today + timedelta(days=i), m) for i, m in enumerate(meals)], left
