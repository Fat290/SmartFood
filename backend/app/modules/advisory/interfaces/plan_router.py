"""The kitchen's week menu (user decision 2026-12-12): breakfast, lunch and dinner, shared by every member. Dishes come
from the user's own (Cook tab), the ones they logged in Meals, a name typed in, or the AI; "arrange for me" fills the
free meals by code and asks the AI only for what is missing. Which food a meal may use is domain/plan.py's business."""

import uuid
from datetime import date, datetime, timedelta
from decimal import Decimal
from typing import Annotated, Literal, Self

from fastapi import APIRouter, Header, Query, status
from pydantic import BaseModel, Field, model_validator
from sqlalchemy import select

from app.core import events
from app.core.deps import CurrentHouseholdId, CurrentUserId, SessionDep
from app.core.exceptions import (
    Conflict,
    InvalidInput,
    NotFound,
    TooManyRequests,
    Unavailable,
)
from app.modules.advisory.domain import cook, meals, plan
from app.modules.advisory.infrastructure.cook_ai import ONE, WEEK
from app.modules.advisory.infrastructure.cook_repository import SqlCookRepository, _dish
from app.modules.advisory.infrastructure.meal_repository import SqlMealRepository
from app.modules.advisory.infrastructure.models import MealLog, PlannedMeal
from app.modules.advisory.infrastructure.plan_repository import (
    SqlPlanRepository,
    kitchen_of,
    meal_of,
)
from app.modules.advisory.interfaces import cook_router
from app.modules.advisory.interfaces.cook_router import (
    CookIngredientRead,
    Style,
    ask_ai,
    ingredient_read,
    with_usda,
)
from app.modules.advisory.interfaces.meal_schemas import MealIngredientIn
from app.modules.advisory.interfaces.meals_router import add_meal
from app.modules.identity.infrastructure.models import User
from app.modules.identity.infrastructure.repository import SqlHouseholdRepository
from app.modules.identity.interfaces.schemas import KitchenProfile
from app.modules.inventory.application import use_cases as inventory
from app.modules.inventory.infrastructure.repository import SqlEntryRepository

router = APIRouter(prefix="/cook", tags=["cook"])

MAX_DAYS = 42  # a month's grid of weeks
MAX_MEALS = 14  # dishes asked of the AI at once
AI_MINUTES = 60
PlanSlot = Literal["breakfast", "lunch", "dinner"]
Servings = Annotated[int, Field(ge=1, le=12, description="People to cook for")]


class Allergic(Conflict):
    """A member is allergic to something in the dish: the app asks before placing it anyway."""

    code = "allergic"


class AllergyRead(BaseModel):
    user_id: uuid.UUID
    name: str = Field(..., description="The member's name")
    allergy: str = Field(..., description="As the member typed it in their profile")


class PlannedMealRead(BaseModel):
    id: uuid.UUID
    day: date
    slot: PlanSlot
    name: str
    style: Style = Field(..., description="Picks the card's icon and colour")
    minutes: int = Field(..., description="Total time; 0: not known")
    servings: int
    summary: str
    ingredients: list[CookIngredientRead] = Field(..., description="Empty: only a name typed in. For a coming meal, checked against what the meals before it leave")
    steps: list[str]
    cooked: bool
    cooked_by: str | None = Field(None, description="Who said it was cooked; null: not cooked, or that person left")
    eaten: bool = Field(False, description="This person logged their portion in Meals")
    allergies: list[AllergyRead] = Field(default_factory=list, description="Members allergic to something in it: placed anyway, after a warning")


class UnplannedFoodRead(BaseModel):
    entry_id: uuid.UUID
    name: str
    freshness: str | None
    due: date | None = Field(..., description="The day it reaches its date; null: use soon, no day is promised")


class PlanRead(BaseModel):
    meals: list[PlannedMealRead] = Field(..., description="In time order; a day or meal not listed is free")
    unplanned: list[UnplannedFoodRead] = Field(..., description="Food to use soon or reaching its date by the last day asked for that no coming meal uses")


class ArrangedRead(PlanRead):
    filled: int = Field(..., description="Meals filled")
    empty: int = Field(..., description="Meals still free")
    ai: Literal["not_needed", "used", "failed", "unavailable"] = Field(..., description="Whether the AI made up for missing dishes")


class PlanPut(BaseModel):
    """Exactly one of the three."""

    idea_id: uuid.UUID | None = Field(None, description="One of the user's dishes in the Cook tab")
    meal_id: uuid.UUID | None = Field(None, description="A dish from the user's meal log (GET /cook/eaten)")
    name: str | None = Field(None, max_length=120, description="Only a name, e.g. 'Eating out'")
    servings: Servings = 2
    allow_allergens: bool = Field(False, description="Place it although a member is allergic to something in it (409 `allergic` otherwise)")

    @model_validator(mode="after")
    def one_source(self) -> Self:
        self.name = (self.name or "").strip() or None
        if sum(x is not None for x in (self.idea_id, self.meal_id, self.name)) != 1:
            raise ValueError("Send exactly one of idea_id, meal_id and name")
        return self


class PlanMove(BaseModel):
    day: date
    slot: PlanSlot


class ArrangeRequest(BaseModel):
    start: date = Field(..., description="First day to fill; days already past are skipped")
    end: date = Field(..., description="Last day, at most 7 days")
    slots: list[PlanSlot] = Field(..., min_length=1, max_length=3)
    servings: Servings = 2


class AiDishRequest(BaseModel):
    servings: Servings = 2
    entry_id: uuid.UUID | None = Field(None, description="Kitchen food the dish should use")


class FoodUse(BaseModel):
    entry_id: uuid.UUID
    quantity: float = Field(..., gt=0, description="In the entry's unit")


class CookedRequest(BaseModel):
    uses: list[FoodUse] = Field(default_factory=list, max_length=cook.MAX_INGREDIENTS, description="What was taken from the kitchen, as the user confirmed it")
    portions: float | None = Field(None, gt=0, le=10, description="Portions this person ate, logged in their Meals; null: not logged")


class AteRequest(BaseModel):
    portions: float = Field(1, gt=0, le=10, description="Portions this person ate")


class EatenDishRead(BaseModel):
    meal_id: uuid.UUID
    name: str
    eaten_on: date
    photo_url: str | None
    ingredients: list[str]


async def _people(session: SessionDep, household_id: uuid.UUID) -> list[User]:
    return list(await session.scalars(select(User).where(User.household_id == household_id).order_by(User.created_at)))


def _allergies(people: list[User]) -> list[tuple[uuid.UUID, str, list[str]]]:
    return [(u.id, u.full_name, KitchenProfile.model_validate(u.kitchen_profile or {}).allergies) for u in people]


async def _plan(session: SessionDep, household_id: uuid.UUID, user_id: uuid.UUID, start: date, end: date) -> PlanRead:
    """The days asked for. The meals before them are laid too: the food they take is gone by then. Each meal says who
    cooked it, whether this person logged their portion, and which members are allergic to something in it."""
    today = date.today()
    found = await SqlPlanRepository(session, household_id).between(min(start, today), max(end, today))
    people = await _people(session, household_id)
    names, allergies = {u.id: u.full_name for u in people}, _allergies(people)
    eaten = set(await session.scalars(select(MealLog.planned_meal_id).where(MealLog.user_id == user_id, MealLog.planned_meal_id.in_([m.id for m in found]))))
    kitchen = await kitchen_of(session, household_id)
    laid, _ = plan.lay(found, kitchen, today)
    shown = plan.late(found, kitchen, today) | laid
    loose = plan.unplanned(kitchen.stock, laid, (end - today).days) if end >= today else []
    return PlanRead(
        meals=[
            PlannedMealRead(
                id=m.id, day=m.day, slot=m.slot, name=m.dish.name, style=m.dish.style, minutes=m.dish.minutes, servings=m.dish.servings,  # type: ignore[arg-type]
                summary=m.dish.summary, steps=m.dish.steps, cooked=m.cooked, cooked_by=names.get(m.cooked_by) if m.cooked_by else None, eaten=m.id in eaten,
                allergies=[AllergyRead(user_id=i, name=n, allergy=a) for i, n, a in plan.allergic(m.dish, allergies)],
                ingredients=[ingredient_read(c) for c in shown.get(m.id) or [cook.Checked(i, None, False) for i in m.dish.ingredients]],
            )
            for m in sorted(found, key=lambda m: plan.order((m.day, m.slot)))
            if start <= m.day <= end
        ],
        unplanned=[
            UnplannedFoodRead(entry_id=s.entry_id, name=s.name, freshness=s.freshness, due=today + timedelta(days=s.days_left) if s.days_left is not None else None)
            for s in loose
        ],
    )  # fmt: skip


def _not_past(day: date) -> None:
    today = date.today()
    if day < today:
        raise InvalidInput("Past days can only be looked at")
    if day > today + timedelta(days=MAX_DAYS):
        raise InvalidInput("That day is too far ahead")


def _week(day: date) -> tuple[date, date]:
    monday = day - timedelta(days=day.weekday())
    return monday, monday + timedelta(days=6)


def _eaten(m: MealLog, servings: int) -> cook.Dish:
    """A logged meal as a dish for `servings` people: one person ate these grams."""
    return cook.Dish(
        m.dish_name, "other", 0, servings, "",
        [cook.CookIngredient(i["label"], Decimal(str(round(i["grams"] * servings, 2))), "g", None, grams=i["grams"], fdc_id=i.get("fdc_id")) for i in m.ingredients],
        [],
    )  # fmt: skip


async def _everyone(session: SessionDep, household_id: uuid.UUID, user_id: uuid.UUID) -> tuple[dict[str, list[str]], list[str]]:
    """What a dish for the whole kitchen must respect, as the prompt names it, and every member's allergies."""
    profiles = {u.id: KitchenProfile.model_validate(u.kitchen_profile or {}) for u in await _people(session, household_id)}
    mine = profiles.get(user_id) or KitchenProfile.model_validate({})
    kitchen = KitchenProfile.model_validate(await SqlHouseholdRepository(session).kitchen(household_id))

    def union(lists: list[list[str]]) -> list[str]:
        return list(dict.fromkeys(x for items in lists for x in items))

    tools: list[str] = list(kitchen.equipment)
    return (
        {"Tools for this meal (use no other)": tools, "Kind of dish wanted this time": [], "Diet rules": union([p.diet for p in profiles.values()]), "Usual tastes": mine.tastes},
        union([p.allergies for p in profiles.values()]),
    )


@router.get("/plan", response_model=PlanRead)
async def get_plan(
    session: SessionDep,
    household_id: CurrentHouseholdId,
    user_id: CurrentUserId,
    start: Annotated[date, Query(description="First day, YYYY-MM-DD")],
    end: Annotated[date, Query(description="Last day, at most 42 days")],
) -> PlanRead:
    """The kitchen's menu for some days, each coming meal checked against the food the meals before it leave, and the
    food to use soon that no meal uses yet."""
    if end < start or (end - start).days >= MAX_DAYS:
        raise InvalidInput(f"Pick a range of 1 to {MAX_DAYS} days")
    return await _plan(session, household_id, user_id, start, end)


@router.get("/eaten", response_model=list[EatenDishRead])
async def list_eaten(session: SessionDep, user_id: CurrentUserId) -> list[EatenDishRead]:
    """Dishes this person logged in Meals, each once, newest first: to plan one again."""
    return [
        EatenDishRead(meal_id=m.id, name=m.dish_name, eaten_on=m.eaten_on, photo_url=m.photo_url, ingredients=[i["label"] for i in m.ingredients])
        for m in await SqlMealRepository(session).eaten(user_id, 30)
    ]


@router.put("/plan/{day}/{slot}", response_model=PlanRead)
async def put_meal(day: date, slot: PlanSlot, body: PlanPut, session: SessionDep, household_id: CurrentHouseholdId, user_id: CurrentUserId) -> PlanRead:
    """Put a dish on a meal, in place of the one there. Returns that week."""
    _not_past(day)
    if body.idea_id:
        row = await SqlCookRepository(session).get(user_id, body.idea_id)
        if row is None:
            raise NotFound("Dish not found")
        dish = plan.scaled(_dish(row), body.servings)
    elif body.meal_id:
        meal = await SqlMealRepository(session).get(user_id, body.meal_id)
        if meal is None:
            raise NotFound("Meal not found")
        dish = _eaten(meal, body.servings)
    else:
        dish = cook.Dish(body.name or "", "other", 0, body.servings, "", [], [])
    hits = plan.allergic(dish, _allergies(await _people(session, household_id)))
    if hits and not body.allow_allergens:
        raise Allergic(", ".join(f"{name} ({allergy})" for _, name, allergy in hits))
    return await _put(session, household_id, user_id, (day, slot), dish)


async def _put(session: SessionDep, household_id: uuid.UUID, user_id: uuid.UUID, slot: plan.Slot, dish: cook.Dish) -> PlanRead:
    repo = SqlPlanRepository(session, household_id)
    if not await repo.put(user_id, slot, dish):
        raise Conflict("This meal is already cooked")
    await repo.commit()
    events.publish(household_id, user_id, "plan", "planned", dish.name)
    return await _plan(session, household_id, user_id, *_week(slot[0]))


@router.post("/plan/{day}/{slot}/ai", response_model=PlanRead)
async def ask_one_dish(
    day: date, slot: PlanSlot, body: AiDishRequest, session: SessionDep, household_id: CurrentHouseholdId, user_id: CurrentUserId,
    accept_language: str | None = Header(None),
) -> PlanRead:  # fmt: skip
    """One AI dish for a meal, from the food still free that day, in place of the one there. Returns that week."""
    _not_past(day)
    today = date.today()
    offset = (day - today).days
    kitchen = await kitchen_of(session, household_id)
    planned = await SqlPlanRepository(session, household_id).between(today, max(day, today) + timedelta(days=7))
    others = [m for m in planned if (m.day, m.slot) != (day, slot)]
    _, left = plan.lay(others, kitchen, today)
    free = _free(kitchen, left, offset)
    wanted = next((s for s in free.stock if s.entry_id == body.entry_id), None)
    if body.entry_id and wanted is None:
        raise InvalidInput("That food cannot go on this meal")
    profile, allergies = await _everyone(session, household_id, user_id)
    task = ONE.format(meal=slot, servings=body.servings, focus=f" and uses {wanted.name}" if wanted else "")
    raw, shown = await ask_ai(session, user_id, task, free, body.servings, AI_MINUTES, [m.dish.name for m in planned], accept_language, profile, allergies)
    found = cook.clean(raw, shown, allergies, {m.dish.name for m in planned}, limit=1, from_kitchen=False)
    if not found:
        raise Unavailable("The AI could not suggest dishes now; try again")
    return await _put(session, household_id, user_id, (day, slot), (await with_usda(session, found))[0])


def _free(kitchen: cook.Kitchen, left: dict[uuid.UUID, Decimal], offset: int) -> cook.Kitchen:
    """What the AI may use for a meal `offset` days away: not taken by other meals, not past its date by then."""
    stock = [
        s
        for s in kitchen.stock
        if left.get(s.entry_id, Decimal(0)) > 0 and (offset == 0 or (s.freshness != "Semi-Fresh" and (s.days_left is None or s.days_left >= offset)))
    ]
    return cook.Kitchen(stock, {s.entry_id: (left[s.entry_id], kitchen.quantities[s.entry_id][1]) for s in stock})


@router.post("/plan/arrange", response_model=ArrangedRead)
async def arrange(
    body: ArrangeRequest, session: SessionDep, household_id: CurrentHouseholdId, user_id: CurrentUserId, accept_language: str | None = Header(None)
) -> ArrangedRead:
    """Fill the free meals: the user's own dishes first (food to use soon today, food with a date before it), then one
    AI call for the meals still free. Meals already there are left alone, and a failed AI call keeps what was filled."""
    if body.end < body.start or (body.end - body.start).days >= 7:
        raise InvalidInput("Pick a range of 1 to 7 days")
    now = datetime.now()
    today = now.date()
    repo = SqlPlanRepository(session, household_id)
    planned = await repo.between(min(body.start, today), body.end + timedelta(days=7))
    free = [s for s in plan.empty_slots(planned, body.start, body.end, list(body.slots), now) if s[0] <= today + timedelta(days=MAX_DAYS)]
    kitchen = await kitchen_of(session, household_id)
    _, left = plan.lay(planned, kitchen, today)
    profile, allergies = await _everyone(session, household_id, user_id)
    mine = [plan.scaled(d, body.servings) for d in await SqlCookRepository(session).all(user_id) if not cook.harmful(d, allergies)]
    names = {m.dish.name for m in planned}
    filled = plan.fill(free, mine, kitchen, left, names, today)
    missing = [s for s in free if s not in filled][:MAX_MEALS]
    ai: Literal["not_needed", "used", "failed", "unavailable"] = "not_needed"
    if missing:
        names |= {d.name for d in filled.values()}
        breakfasts = sum(slot == "breakfast" for _, slot in missing)
        task = WEEK.format(count=len(missing), servings=body.servings, breakfasts=breakfasts, mains=len(missing) - breakfasts)
        try:
            raw, shown = await ask_ai(
                session, user_id, task, _free(kitchen, left, (missing[0][0] - today).days), body.servings, AI_MINUTES, sorted(names), accept_language, profile, allergies
            )  # fmt: skip
            made = await with_usda(session, cook.clean(raw, shown, allergies, names, limit=len(missing), from_kitchen=False))
            filled |= plan.fill(missing, made, kitchen, left, names, today, strict=False)
            ai = "used"
        except (Unavailable, TooManyRequests):
            if not filled:
                raise
            ai = "failed" if cook_router.get_cook_writer() else "unavailable"
    added = await repo.add_free(user_id, filled)
    await repo.commit()
    if added:
        events.publish(household_id, user_id, "plan", "arranged", count=added)
    week = await _plan(session, household_id, user_id, body.start, body.end)
    return ArrangedRead(meals=week.meals, unplanned=week.unplanned, filled=added, empty=len(free) - added, ai=ai)


@router.patch("/plan/{meal_id}", response_model=PlanRead)
async def move_meal(meal_id: uuid.UUID, body: PlanMove, session: SessionDep, household_id: CurrentHouseholdId, user_id: CurrentUserId) -> PlanRead:
    """Move a meal to another day or slot; a meal already there takes its place. Returns the week it went to."""
    _not_past(body.day)
    repo = SqlPlanRepository(session, household_id)
    row = await repo.get(meal_id)
    if row is None:
        raise NotFound("Meal not found")
    if row.cooked_at is not None:
        raise Conflict("This meal is already cooked")
    _not_past(row.day)
    if not await repo.move(row, (body.day, body.slot)):
        raise Conflict("The meal there is already cooked")
    name = row.name
    await repo.commit()
    events.publish(household_id, user_id, "plan", "moved", name)
    return await _plan(session, household_id, user_id, *_week(body.day))


@router.delete("/plan/{meal_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_meal(meal_id: uuid.UUID, session: SessionDep, household_id: CurrentHouseholdId, user_id: CurrentUserId) -> None:
    """Take a meal off the menu, also yesterday's that was not cooked after all; a cooked or older one stays as a record."""
    repo = SqlPlanRepository(session, household_id)
    row = await repo.get(meal_id)
    if row is None:
        raise NotFound("Meal not found")
    if row.cooked_at is not None:
        raise Conflict("This meal is already cooked")
    if row.day < date.today() - timedelta(days=1):
        raise InvalidInput("Past days can only be looked at")
    name = row.name
    await repo.delete(meal_id)
    await repo.commit()
    events.publish(household_id, user_id, "plan", "removed", name)


@router.post("/plan/{meal_id}/cooked", response_model=PlanRead)
async def meal_cooked(meal_id: uuid.UUID, body: CookedRequest, session: SessionDep, household_id: CurrentHouseholdId, user_id: CurrentUserId) -> PlanRead:
    """Today's meal, or yesterday's when nobody said so in time, is cooked: the food used leaves the kitchen and, if
    wanted, this person's portion goes to their Meals with figures from USDA. All of it or none."""
    repo = SqlPlanRepository(session, household_id)
    row = await repo.get(meal_id)
    if row is None:
        raise NotFound("Meal not found")
    if row.cooked_at is not None:
        raise Conflict("This meal is already cooked")
    if not date.today() - timedelta(days=1) <= row.day <= date.today():
        raise InvalidInput("Only a meal of today or yesterday can be marked as cooked")
    if not row.ingredients:
        raise InvalidInput("This meal is only a note")
    entries = SqlEntryRepository(session)
    for use in sorted(body.uses, key=lambda u: u.entry_id):  # one order for everybody, so two meals never wait for each other
        quantity = Decimal(str(use.quantity)).quantize(Decimal("0.01"))
        if quantity == 0:
            continue
        taken = await inventory.take_outcome(entries, household_id, user_id, use.entry_id, "consumed", quantity, row.name)
        if taken.freshness_state == "Rotten":  # rule 1; nothing is committed
            raise InvalidInput(f"{taken.name} is spoiled: throw it away")
    if body.portions:
        await _log_portion(session, user_id, row, body.portions)
    row.cooked_at, row.cooked_by = datetime.now().astimezone(), user_id
    name, day = row.name, row.day
    await repo.commit()
    events.publish(household_id, user_id, "plan", "cooked", name)
    return await _plan(session, household_id, user_id, *_week(day))


async def _log_portion(session: SessionDep, user_id: uuid.UUID, row: PlannedMeal, portions: float) -> bool:
    """This person's portions of a menu meal into their Meals, with figures from USDA. Not committed."""
    eaten = [
        MealIngredientIn(label=i.label, grams=min(meals.MAX_GRAMS, max(1.0, round(i.grams * portions))), fdc_id=i.fdc_id)
        for i in meal_of(row).dish.ingredients
        if i.grams > 0
    ]
    if eaten:
        await add_meal(SqlMealRepository(session), user_id, row.day, row.name, row.slot, eaten, row.id)
    return bool(eaten)


@router.post("/plan/{meal_id}/ate", response_model=PlanRead)
async def meal_eaten(meal_id: uuid.UUID, body: AteRequest, session: SessionDep, household_id: CurrentHouseholdId, user_id: CurrentUserId) -> PlanRead:
    """Another member logs their portion of a menu meal someone cooked, today's or yesterday's, once (user decision
    2026-12-22: nobody logs a meal for someone else). Returns that week."""
    repo = SqlPlanRepository(session, household_id)
    row = await repo.get(meal_id)
    if row is None:
        raise NotFound("Meal not found")
    if row.cooked_at is None:
        raise InvalidInput("This meal is not cooked yet")
    if not date.today() - timedelta(days=1) <= row.day <= date.today():
        raise InvalidInput("Only a meal of today or yesterday can be logged here")
    if await session.scalar(select(MealLog.id).where(MealLog.user_id == user_id, MealLog.planned_meal_id == row.id)):
        raise Conflict("You logged this meal already")
    if not await _log_portion(session, user_id, row, body.portions):
        raise InvalidInput("This meal has nothing to log")
    day = row.day
    await repo.commit()
    return await _plan(session, household_id, user_id, *_week(day))
