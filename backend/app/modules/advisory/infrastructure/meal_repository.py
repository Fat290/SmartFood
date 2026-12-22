import uuid
from datetime import date
from typing import Any

from sqlalchemy import delete, func, select
from sqlalchemy.dialects.postgresql import distinct_on
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.advisory.infrastructure.models import MealLog, NutritionFood


class SqlMealRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def foods(self, fdc_ids: list[int]) -> dict[int, NutritionFood]:
        rows = await self.session.scalars(select(NutritionFood).where(NutritionFood.fdc_id.in_(fdc_ids)))
        return {r.fdc_id: r for r in rows}

    async def closest(self, description: str, k: int, min_similarity: float) -> list[NutritionFood]:
        """Rows most like a USDA-style description (pg_trgm similarity), at least `min_similarity` alike."""
        sim = func.similarity(func.lower(NutritionFood.description), description.lower())
        rows = await self.session.scalars(select(NutritionFood).where(sim >= min_similarity).order_by(sim.desc()).limit(k))
        return list(rows)

    async def add(
        self, user_id: uuid.UUID, eaten_on: date, dish_name: str, ingredients: list[dict[str, Any]], totals: dict[str, Any], meal_type: str | None,
        planned_meal_id: uuid.UUID | None = None,
    ) -> MealLog:
        row = MealLog(
            user_id=user_id, eaten_on=eaten_on, dish_name=dish_name, ingredients=ingredients, totals=totals, meal_type=meal_type, planned_meal_id=planned_meal_id
        )
        self.session.add(row)
        await self.session.flush()
        await self.session.refresh(row)
        return row

    async def day(self, user_id: uuid.UUID, day: date) -> list[MealLog]:
        rows = await self.session.scalars(
            select(MealLog).where(MealLog.user_id == user_id, MealLog.eaten_on == day).order_by(MealLog.created_at)
        )
        return list(rows)

    async def get(self, user_id: uuid.UUID, meal_id: uuid.UUID) -> MealLog | None:
        return await self.session.scalar(select(MealLog).where(MealLog.id == meal_id, MealLog.user_id == user_id))

    async def between(self, user_id: uuid.UUID, start: date, end: date) -> list[MealLog]:
        rows = await self.session.scalars(
            select(MealLog).where(MealLog.user_id == user_id, MealLog.eaten_on >= start, MealLog.eaten_on <= end).order_by(MealLog.eaten_on, MealLog.created_at)
        )
        return list(rows)

    async def eaten(self, user_id: uuid.UUID, limit: int) -> list[MealLog]:
        """The user's dishes, each name once as last eaten, newest first."""
        name = func.lower(MealLog.dish_name)
        last = select(MealLog.id).where(MealLog.user_id == user_id).ext(distinct_on(name)).order_by(name, MealLog.created_at.desc())
        rows = await self.session.scalars(select(MealLog).where(MealLog.id.in_(last)).order_by(MealLog.created_at.desc()).limit(limit))
        return list(rows)

    async def logged_days(self, user_id: uuid.UUID, since: date) -> set[date]:
        rows = await self.session.scalars(select(MealLog.eaten_on).where(MealLog.user_id == user_id, MealLog.eaten_on >= since).distinct())
        return set(rows)

    async def delete(self, user_id: uuid.UUID, meal_id: uuid.UUID) -> bool:
        result = await self.session.execute(delete(MealLog).where(MealLog.id == meal_id, MealLog.user_id == user_id))
        return bool(result.rowcount)  # type: ignore[attr-defined]

    async def commit(self) -> None:
        await self.session.commit()
