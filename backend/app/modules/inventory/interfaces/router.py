import uuid
from dataclasses import asdict
from datetime import date
from decimal import Decimal
from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Query, Response, status

from app.core import events
from app.core.deps import CurrentHouseholdId, CurrentUserId, PageOffset, SessionDep
from app.modules.advisory.infrastructure.scheduler import remind_now
from app.modules.inventory.application import shopping, use_cases
from app.modules.inventory.domain import rules
from app.modules.inventory.domain.entities import Entry, EntryStatus, Outcome
from app.modules.inventory.infrastructure.repository import (
    SqlCatalogRepository,
    SqlEntryRepository,
    SqlShoppingRepository,
    SqlStorageRepository,
)
from app.modules.inventory.interfaces.schemas import (
    CatalogItemRead,
    CategoryRead,
    EntryCreate,
    EntryRead,
    EntryUpdate,
    FreshnessEventRead,
    OutcomeRequest,
    StorageLocationRead,
    SummaryRead,
)

storage_router = APIRouter(prefix="/storage", tags=["storage"])
catalog_router = APIRouter(prefix="/catalog", tags=["catalog"])
inventory_router = APIRouter(prefix="/inventory", tags=["inventory"])


def entry_read(entry: Entry) -> EntryRead:
    """Domain entry -> API shape, with the hard-coded advice and the rule-1 day count. Shared with recognition."""
    return EntryRead(
        **{k: v for k, v in asdict(entry).items() if k not in ("category_name", "quantity")},
        category=entry.category_name,
        quantity=float(entry.quantity),
        advice=rules.advice(entry),
        days_left=rules.days_left(entry, date.today()),
    )


@storage_router.get("/locations", response_model=list[StorageLocationRead])
async def list_locations(session: SessionDep, household_id: CurrentHouseholdId) -> list[StorageLocationRead]:
    """The household's storage tree (Refrigerator, Pantry and their sections) with item counts, for the 3D anchors."""
    locations = await use_cases.list_storage(SqlStorageRepository(session), household_id)
    return [StorageLocationRead.model_validate(asdict(loc)) for loc in locations]


@catalog_router.get("/categories", response_model=list[CategoryRead])
async def list_categories(session: SessionDep) -> list[CategoryRead]:
    """Food categories."""
    return [CategoryRead.model_validate(asdict(c)) for c in await use_cases.list_categories(SqlCatalogRepository(session))]


@catalog_router.get("/items", response_model=list[CatalogItemRead])
async def list_items(
    session: SessionDep,
    freshness_supported: Annotated[bool | None, Query(description="true: the 7 classifier foods, false: the rest")] = None,
    category_id: Annotated[uuid.UUID | None, Query(description="Only this category")] = None,
) -> list[CatalogItemRead]:
    """Active catalogue foods."""
    items = await use_cases.list_catalog_items(SqlCatalogRepository(session), freshness_supported, category_id)
    return [CatalogItemRead.model_validate(asdict(i)) for i in items]


@inventory_router.get("/entries", response_model=list[EntryRead])
async def list_entries(
    session: SessionDep,
    household_id: CurrentHouseholdId,
    storage_section_id: Annotated[uuid.UUID | None, Query(description="Only this section")] = None,
    status: Annotated[EntryStatus | None, Query(description="Defaults to active; null for every status")] = "active",
    q: Annotated[str | None, Query(max_length=100, description="Name contains (case-insensitive)")] = None,
    # The app loads the whole stock at once (3D studio, calendar, score), so the default page is the largest one
    limit: Annotated[int, Query(ge=1, le=500, description="How many, at most 500")] = 500,
    offset: PageOffset = 0,
) -> list[EntryRead]:
    """Stock, most urgent first (UC3): Rotten, then Semi-Fresh, then the nearest date."""
    entries = await use_cases.list_entries(SqlEntryRepository(session), household_id, storage_section_id, status, q, limit, offset)
    return [entry_read(e) for e in entries]


@inventory_router.post("/entries", response_model=EntryRead, status_code=status.HTTP_201_CREATED)
async def create_entry(
    body: EntryCreate, background: BackgroundTasks, session: SessionDep, household_id: CurrentHouseholdId, user_id: CurrentUserId
) -> EntryRead:
    """Add food to a section. Unit and best-before default from the catalogue."""
    new = use_cases.NewEntry(**{**body.model_dump(), "quantity": Decimal(str(body.quantity))})
    entry = await use_cases.create_entry(
        SqlEntryRepository(session), SqlStorageRepository(session), SqlCatalogRepository(session), household_id, user_id, new
    )
    await shopping.clear_bought(SqlShoppingRepository(session), household_id, {entry.name})  # as a scan of the shopping does
    events.publish(household_id, user_id, "stock", "added", entry.name)
    background.add_task(remind_now, household_id, user_id, [entry.id])
    return entry_read(entry)


@inventory_router.patch("/entries/{entry_id}", response_model=EntryRead)
async def update_entry(
    entry_id: uuid.UUID,
    body: EntryUpdate,
    background: BackgroundTasks,
    session: SessionDep,
    household_id: CurrentHouseholdId,
    user_id: CurrentUserId,
) -> EntryRead:
    """Change the fields sent, e.g. a freshness override or a move to another section."""
    changes = body.model_dump(exclude_unset=True, exclude={"rechecked"})
    if changes.get("quantity") is not None:
        changes["quantity"] = Decimal(str(changes["quantity"]))
    entry = await use_cases.update_entry(
        SqlEntryRepository(session), SqlStorageRepository(session), household_id, user_id, entry_id, changes, rechecked=body.rechecked
    )
    events.publish(household_id, user_id, "stock", "updated", entry.name)
    if changes.keys() & {"freshness_state", "expiry_date"}:
        background.add_task(remind_now, household_id, user_id, [entry_id])
    return entry_read(entry)


@inventory_router.get("/entries/{entry_id}/history", response_model=list[FreshnessEventRead])
async def entry_history(entry_id: uuid.UUID, session: SessionDep, household_id: CurrentHouseholdId) -> list[FreshnessEventRead]:
    """UC8: every state this entry has had, oldest first."""
    events = await use_cases.history(SqlEntryRepository(session), household_id, entry_id)
    return [FreshnessEventRead.model_validate(asdict(e)) for e in events]


@inventory_router.delete("/entries/{entry_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_entry(entry_id: uuid.UUID, session: SessionDep, household_id: CurrentHouseholdId, user_id: CurrentUserId) -> Response:
    """Remove an entry added by mistake. To record eating or throwing it away, use consume or discard."""
    await use_cases.delete_entry(SqlEntryRepository(session), household_id, entry_id)
    events.publish(household_id, user_id, "stock", "removed")
    return Response(status_code=status.HTTP_204_NO_CONTENT)


async def _outcome(
    kind: Outcome, entry_id: uuid.UUID, body: OutcomeRequest, session: SessionDep, household_id: uuid.UUID, user_id: uuid.UUID
) -> EntryRead:
    entry = await use_cases.record_outcome(
        SqlEntryRepository(session), household_id, user_id, entry_id, kind, Decimal(str(body.quantity_used)), body.reason
    )
    events.publish(household_id, user_id, "stock", "used" if kind == "consumed" else "discarded", entry.name)
    return entry_read(entry)


@inventory_router.post("/entries/{entry_id}/consume", response_model=EntryRead)
async def consume_entry(
    entry_id: uuid.UUID, body: OutcomeRequest, session: SessionDep, household_id: CurrentHouseholdId, user_id: CurrentUserId
) -> EntryRead:
    """UC5: eat some or all of it. Logged in usage_records; at zero the entry becomes consumed."""
    return await _outcome("consumed", entry_id, body, session, household_id, user_id)


@inventory_router.post("/entries/{entry_id}/discard", response_model=EntryRead)
async def discard_entry(
    entry_id: uuid.UUID, body: OutcomeRequest, session: SessionDep, household_id: CurrentHouseholdId, user_id: CurrentUserId
) -> EntryRead:
    """UC9: throw some or all of it away. Logged in waste_records; at zero the entry becomes discarded."""
    return await _outcome("discarded", entry_id, body, session, household_id, user_id)


@inventory_router.get("/summary", response_model=SummaryRead)
async def get_summary(session: SessionDep, household_id: CurrentHouseholdId) -> SummaryRead:
    """KPIs for the Overview: counts by state, freshness score, used vs discarded over the last 7 days."""
    result = await use_cases.summary(SqlEntryRepository(session), household_id, date.today())
    return SummaryRead.model_validate(asdict(result))
