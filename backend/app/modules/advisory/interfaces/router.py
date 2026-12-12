import re
import uuid
from dataclasses import asdict
from datetime import date, timedelta
from typing import Annotated

from fastapi import APIRouter, Query

from app.core.deps import (
    CurrentHouseholdId,
    CurrentUserId,
    PageLimit,
    PageOffset,
    SessionDep,
)
from app.core.exceptions import InvalidInput
from app.modules.advisory.application import use_cases
from app.modules.advisory.domain.recipes import Suggestion, Use, scale
from app.modules.advisory.infrastructure import foodkeeper
from app.modules.advisory.infrastructure.ai import get_embedder
from app.modules.advisory.infrastructure.repository import SqlAdvisoryRepository
from app.modules.advisory.interfaces.schemas import (
    CalendarDay,
    CalendarOutcomeRead,
    CalendarRead,
    IngredientRead,
    MealPlanRead,
    MealPlanRequest,
    NotificationRead,
    PlannedDayRead,
    PredictionRead,
    PredictRequest,
    RecipeSuggestionRead,
    StorageAdviceRead,
    SuggestRequest,
    UnplannedRead,
    ZoneAdviceRead,
)
from app.modules.inventory.domain.rules import ADVICE
from app.modules.inventory.infrastructure.repository import (
    SqlCatalogRepository,
    SqlEntryRepository,
    SqlRecordRepository,
)
from app.modules.inventory.interfaces.router import entry_read

router = APIRouter(prefix="/advisory", tags=["advisory"])
recipes_router = APIRouter(prefix="/recipes", tags=["recipes"])


@router.post("/predictions/calculate", response_model=list[PredictionRead])
async def calculate_predictions(body: PredictRequest, session: SessionDep, household_id: CurrentHouseholdId) -> list[PredictionRead]:
    """Rule-based remaining shelf life from USDA FoodKeeper by storage zone, counted from the purchase day with the
    shortest time FoodKeeper gives. Semi-Fresh and Rotten get no date (rule 1). Without the FoodKeeper file the
    catalogue's sample shelf life is used, and `method` says so."""
    results = await use_cases.calculate_predictions(
        SqlAdvisoryRepository(session),
        SqlEntryRepository(session),
        SqlCatalogRepository(session),
        foodkeeper.records(),
        household_id,
        date.today(),
        body.entry_ids,
        embedder=get_embedder(),
    )
    out = []
    for e, p in results:
        s = p.snapshot
        source = f"{s['foodkeeper_name']} (record {s['foodkeeper_id']}), {s['window']}" if "foodkeeper_id" in s else None
        out.append(
            PredictionRead(
                entry_id=e.id,
                name=e.name,
                remaining_days=p.remaining_days,
                use_by=p.use_by,
                method=p.method,
                source=source,
            )
        )
    return out


@router.get("/entries/{entry_id}/storage", response_model=StorageAdviceRead)
async def storage_advice(entry_id: uuid.UUID, session: SessionDep, household_id: CurrentHouseholdId) -> StorageAdviceRead:
    """Preservation Inspector (fridge studio): what USDA FoodKeeper says for this food in each zone, with the date it
    gives there, so the user can see what moving it would change. Read-only, rule-based; Semi-Fresh and Rotten food
    gets its hard-coded advice and no zones (rule 1)."""
    entry, record, zones = await use_cases.storage_advice(
        SqlEntryRepository(session),
        SqlCatalogRepository(session),
        foodkeeper.records(),
        household_id,
        entry_id,
        date.today(),
        SqlAdvisoryRepository(session),
        get_embedder(),
    )
    return StorageAdviceRead(
        entry_id=entry.id,
        zone=entry.zone,
        advice=ADVICE[entry.freshness_state] if entry.freshness_state else None,
        record=(record.name + (f" ({record.subtitle})" if record.subtitle else "")) if record else None,
        record_id=record.id if record else None,
        zones=[ZoneAdviceRead.model_validate(asdict(z)) for z in zones],
    )


@router.get("/calendar", response_model=CalendarRead)
async def get_calendar(
    session: SessionDep,
    household_id: CurrentHouseholdId,
    month: Annotated[str, Query(description="YYYY-MM", examples=["2026-11"])],
) -> CalendarRead:
    """Active entries grouped by the day they reach their best-before (or predicted use-by) date; Use soon and
    Spoiled entries sit on today (rule 1: no day count for them). Also what was used and thrown away each day."""
    if not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", month):
        raise InvalidInput("month must look like 2026-11")
    year, mon = (int(x) for x in month.split("-"))
    due = await use_cases.calendar(
        SqlAdvisoryRepository(session),
        SqlEntryRepository(session),
        household_id,
        year,
        mon,
        date.today(),
    )
    # The records are in UTC in the database; the day is the user's, so a day more is read on each side
    first = date(year, mon, 1)
    gone: dict[tuple[date, str], list[CalendarOutcomeRead]] = {}
    for r in await SqlRecordRepository(session).outcome_rows(household_id, first - timedelta(days=1), first + timedelta(days=33)):
        day = r.at.astimezone().date()
        if (day.year, day.month) != (year, mon):
            continue
        seen = gone.setdefault((day, r.kind), [])
        if not any(o.name == r.name for o in seen):
            seen.append(CalendarOutcomeRead(name=r.name, reason=r.reason))
    return CalendarRead(
        month=month,
        days=[
            CalendarDay(
                day=d, entries=[entry_read(e) for e in due.get(d, [])],
                used=gone.get((d, "consumed"), []), discarded=gone.get((d, "discarded"), []),
            )
            for d in sorted({*due, *(day for day, _ in gone)})
        ],
    )  # fmt: skip


@router.get("/notifications", response_model=list[NotificationRead])
async def list_notifications(
    session: SessionDep,
    user_id: CurrentUserId,
    unread_only: Annotated[bool, Query(description="Only unread ones")] = False,
    limit: PageLimit = 20,
    offset: PageOffset = 0,
) -> list[NotificationRead]:
    """Reminders raised by the hourly job: spoiled food, food to use soon, dates within 2 days. Newest first."""
    rows = await use_cases.list_notifications(SqlAdvisoryRepository(session), user_id, unread_only, limit, offset)
    return [NotificationRead.model_validate(r, from_attributes=True) for r in rows]


@router.patch("/notifications/{notification_id}/read", response_model=NotificationRead)
async def mark_notification_read(notification_id: uuid.UUID, session: SessionDep, user_id: CurrentUserId) -> NotificationRead:
    """Mark one reminder as read."""
    row = await use_cases.mark_read(SqlAdvisoryRepository(session), user_id, notification_id)
    return NotificationRead.model_validate(row, from_attributes=True)


@router.post("/notifications/read-all", response_model=int)
async def mark_all_notifications_read(session: SessionDep, user_id: CurrentUserId) -> int:
    """Mark every unread reminder of the caller as read; returns how many changed."""
    return await use_cases.mark_all_read(SqlAdvisoryRepository(session), user_id)


def _suggestion(s: Suggestion) -> RecipeSuggestionRead:
    r = s.recipe

    def ing(u: Use) -> IngredientRead:
        i = u.ingredient
        return IngredientRead(
            food_item_id=i.food_item_id,
            name=i.name,
            quantity=scale(i.quantity, r.base_servings, s.servings),
            unit=i.unit,
            entry_id=u.entry_id,
            use_soon=u.use_soon,
        )

    return RecipeSuggestionRead(
        recipe_id=r.id,
        name=r.name,
        description=r.description,
        prep_time_minutes=r.prep_time_minutes,
        difficulty=r.difficulty,
        required_equipment=r.equipment,
        styles=r.styles,
        servings=s.servings,
        match_percentage=s.match_percentage,
        match_score=s.match_score,
        matched_ingredients=[ing(u) for u in s.uses if u.entry_id],
        missing_ingredients=[ing(u) for u in s.uses if not u.entry_id],
        instructions=r.instructions,
    )


@recipes_router.post("/suggest", response_model=list[RecipeSuggestionRead])
async def suggest(body: SuggestRequest, session: SessionDep, household_id: CurrentHouseholdId) -> list[RecipeSuggestionRead]:
    """Recipe Wizard (UC7): recipes for the tools and styles given, ranked by the share of ingredients at home plus a
    bonus for each Semi-Fresh or soon-dated one. Spoiled food is never counted as available."""
    found = await use_cases.suggest_recipes(
        SqlAdvisoryRepository(session),
        SqlEntryRepository(session),
        household_id,
        date.today(),
        equipment=set(body.available_equipment),
        styles=set(body.cuisine_style),
        max_minutes=body.max_prep_time,
        servings=body.servings,
        prioritize_expiring=body.prioritize_expiring,
    )
    return [_suggestion(s) for s in found]


@recipes_router.post("/plan", response_model=MealPlanRead)
async def plan_week(body: MealPlanRequest, session: SessionDep, household_id: CurrentHouseholdId) -> MealPlanRead:
    """Week menu: one dinner a day, today first, each picked to use up what spoils first. Semi-Fresh food is only
    planned for today, dated food only up to its date, spoiled food never. Not stored: ask again after the stock changes."""
    days, left = await use_cases.plan_meals(
        SqlAdvisoryRepository(session),
        SqlEntryRepository(session),
        household_id,
        date.today(),
        equipment=set(body.available_equipment),
        styles=set(body.cuisine_style),
        max_minutes=body.max_prep_time,
        servings=body.servings,
        days=body.days,
    )
    return MealPlanRead(
        days=[PlannedDayRead(day=d, meal=_suggestion(m) if m else None) for d, m in days],
        unplanned=[UnplannedRead(entry_id=s.entry_id, name=s.name, freshness=s.freshness) for s in left],
    )
