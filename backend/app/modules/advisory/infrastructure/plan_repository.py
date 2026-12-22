import uuid
from dataclasses import replace
from datetime import date, timedelta
from typing import Any

from sqlalchemy import delete, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.advisory.domain.cook import Dish, Kitchen
from app.modules.advisory.domain.plan import Meal, Slot, meal_by_food, menu_lines
from app.modules.advisory.domain.recipes import Stock, tidy_steps
from app.modules.advisory.infrastructure.cook_repository import (
    ingredient_json,
    ingredients_of,
)
from app.modules.advisory.infrastructure.models import PlannedMeal
from app.modules.advisory.infrastructure.repository import SqlAdvisoryRepository
from app.modules.inventory.infrastructure.repository import SqlEntryRepository

_ASIDE = date(1, 1, 1)  # where a meal waits while two swap places: a kitchen holds one meal per day and slot


def meal_of(r: PlannedMeal) -> Meal:
    dish = Dish(r.name, r.style, r.minutes, r.servings, r.summary, ingredients_of(r.ingredients), tidy_steps(r.steps), r.id)
    return Meal(r.id, r.day, r.slot, dish, r.cooked_at is not None, r.cooked_by)


class SqlPlanRepository:
    """One kitchen's week menu, shared by its members."""

    def __init__(self, session: AsyncSession, household_id: uuid.UUID) -> None:
        self.session = session
        self.household_id = household_id

    async def between(self, start: date, end: date) -> list[Meal]:
        rows = await self.session.scalars(
            select(PlannedMeal).where(PlannedMeal.household_id == self.household_id, PlannedMeal.day >= start, PlannedMeal.day <= end)
        )
        return [meal_of(r) for r in rows]

    def _values(self, user_id: uuid.UUID, slot: Slot, dish: Dish) -> dict[str, Any]:
        return {
            "household_id": self.household_id, "added_by": user_id, "day": slot[0], "slot": slot[1], "name": dish.name[:120], "style": dish.style,
            "minutes": dish.minutes, "servings": dish.servings, "summary": dish.summary,
            "ingredients": [ingredient_json(i) for i in dish.ingredients], "steps": dish.steps,
        }  # fmt: skip

    async def put(self, user_id: uuid.UUID, slot: Slot, dish: Dish) -> bool:
        """The meal of that day and slot, in place of the one there; False when that one is already cooked."""
        values = self._values(user_id, slot, dish)
        add = insert(PlannedMeal).values(values)
        done = await self.session.scalar(
            add.on_conflict_do_update(
                constraint="uq_planned_meals_household_day_slot", set_={k: add.excluded[k] for k in values}, where=PlannedMeal.cooked_at.is_(None)
            ).returning(PlannedMeal.id)
        )
        return done is not None

    async def add_free(self, user_id: uuid.UUID, dishes: dict[Slot, Dish]) -> int:
        """Add each dish to its meal unless somebody filled it meanwhile; returns how many went in."""
        if not dishes:
            return 0
        rows = [self._values(user_id, slot, replace(d, id=None)) for slot, d in dishes.items()]
        added = await self.session.scalars(insert(PlannedMeal).values(rows).on_conflict_do_nothing().returning(PlannedMeal.id))
        return len(added.all())

    async def get(self, meal_id: uuid.UUID) -> PlannedMeal | None:
        """Locked until the commit: two people tapping "Cooked" take the food once."""
        return await self.session.scalar(
            select(PlannedMeal).where(PlannedMeal.id == meal_id, PlannedMeal.household_id == self.household_id).with_for_update()
        )

    async def move(self, meal: PlannedMeal, slot: Slot) -> bool:
        """The meal to another day or slot; the one there, if any, takes its place. False when that one is cooked."""
        there = await self.session.scalar(
            select(PlannedMeal)
            .where(PlannedMeal.household_id == self.household_id, PlannedMeal.day == slot[0], PlannedMeal.slot == slot[1], PlannedMeal.id != meal.id)
            .with_for_update()
        )
        if there is None:
            meal.day, meal.slot = slot
            return True
        if there.cooked_at is not None:
            return False
        old = (meal.day, meal.slot)
        meal.day = _ASIDE
        await self.session.flush()
        there.day, there.slot = old
        await self.session.flush()
        meal.day, meal.slot = slot
        return True

    async def delete(self, meal_id: uuid.UUID) -> bool:
        result = await self.session.execute(
            delete(PlannedMeal).where(PlannedMeal.id == meal_id, PlannedMeal.household_id == self.household_id)
        )
        return bool(result.rowcount)  # type: ignore[attr-defined]

    async def commit(self) -> None:
        await self.session.commit()


async def kitchen_of(session: AsyncSession, household_id: uuid.UUID) -> Kitchen:
    """The stock with the same dates the calendar shows: the best-before, else the predicted use-by; never a day count
    for Semi-Fresh or Rotten food (rule 1)."""
    today = date.today()
    active = await SqlEntryRepository(session).list(household_id, None, "active", None)
    predicted = await SqlAdvisoryRepository(session).latest_use_by([e.id for e in active if e.expiry_date is None])

    def days_left(state: str | None, use_by: date | None) -> int | None:
        return (use_by - today).days if use_by and state not in ("Semi-Fresh", "Rotten") else None

    return Kitchen(
        [Stock(e.id, e.food_item_id, e.freshness_state, days_left(e.freshness_state, e.expiry_date or predicted.get(e.id)), e.name) for e in active],
        {e.id: (e.quantity, e.unit) for e in active},
    )


async def _coming(session: AsyncSession, household_id: uuid.UUID, days: int) -> tuple[list[Meal], Kitchen, date]:
    today = date.today()
    return await SqlPlanRepository(session, household_id).between(today, today + timedelta(days=days)), await kitchen_of(session, household_id), today


async def meals_of_food(session: AsyncSession, household_id: uuid.UUID) -> dict[uuid.UUID, Meal]:
    """Which coming meal uses each food: a reminder about it says so."""
    return meal_by_food(*await _coming(session, household_id, 30))


async def menu_of(session: AsyncSession, household_id: uuid.UUID) -> list[str]:
    """The next seven days' menu as lines for the assistant."""
    return menu_lines(*await _coming(session, household_id, 6))
