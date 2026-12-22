import uuid
from datetime import date, datetime
from typing import Any

from sqlalchemy import delete, func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.advisory.domain.rag import Source
from app.modules.advisory.domain.recipes import Ingredient, Recipe, tidy_steps
from app.modules.advisory.domain.shelf_life import Prediction
from app.modules.advisory.infrastructure.models import (
    FoodKnowledgeChunk,
    RecipeIngredient,
    ShelfLifePrediction,
)
from app.modules.advisory.infrastructure.models import (
    Recipe as RecipeRow,
)
from app.modules.identity.infrastructure.models import User
from app.modules.notification.infrastructure.models import Notification


class SqlAdvisoryRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    # Shelf life ---------------------------------------------------------------------------------------------------
    async def save_prediction(self, entry_id: uuid.UUID, p: Prediction) -> None:
        self.session.add(
            ShelfLifePrediction(
                inventory_entry_id=entry_id,
                predicted_remaining_days=p.remaining_days,
                predicted_use_by_date=p.use_by,
                prediction_method=p.method,
                input_snapshot=p.snapshot,
            )
        )
        await self.session.flush()

    async def latest_use_by(self, entry_ids: list[uuid.UUID]) -> dict[uuid.UUID, date]:
        if not entry_ids:
            return {}
        latest = (
            select(
                ShelfLifePrediction.inventory_entry_id,
                func.max(ShelfLifePrediction.created_at).label("at"),
            )
            .where(ShelfLifePrediction.inventory_entry_id.in_(entry_ids))
            .group_by(ShelfLifePrediction.inventory_entry_id)
            .subquery()
        )
        rows = await self.session.execute(
            select(
                ShelfLifePrediction.inventory_entry_id,
                ShelfLifePrediction.predicted_use_by_date,
            ).join(
                latest,
                (latest.c.inventory_entry_id == ShelfLifePrediction.inventory_entry_id) & (latest.c.at == ShelfLifePrediction.created_at),
            )
        )
        return {e: d for e, d in rows.all() if d is not None}

    # Notifications ------------------------------------------------------------------------------------------------
    async def members(self, household_id: uuid.UUID | None = None) -> list[tuple[uuid.UUID, uuid.UUID, int, int]]:
        """(user, household, days before, hour) of everyone, or of one household."""
        q = select(User.id, User.household_id, User.reminder_days_before, User.reminder_hour)
        if household_id is not None:
            q = q.where(User.household_id == household_id)
        rows = await self.session.execute(q)
        return [(u, h, d, hour) for u, h, d, hour in rows.all()]

    async def notified_since(self, user_id: uuid.UUID, since: datetime) -> set[tuple[uuid.UUID, str]]:
        """(entry, type) of every reminder this user got since `since`."""
        rows = await self.session.execute(
            select(Notification.inventory_entry_id, Notification.type).where(
                Notification.user_id == user_id,
                Notification.scheduled_at >= since,
                Notification.inventory_entry_id.is_not(None),
            )
        )
        return {(entry_id, type_) for entry_id, type_ in rows.all() if entry_id is not None}

    async def add_notification(
        self,
        user_id: uuid.UUID,
        entry_id: uuid.UUID,
        type_: str,
        message: str,
        at: datetime,
    ) -> None:
        self.session.add(
            Notification(
                user_id=user_id,
                inventory_entry_id=entry_id,
                type=type_,
                message=message,
                scheduled_at=at,
            )
        )
        await self.session.flush()

    async def notifications(self, user_id: uuid.UUID, unread_only: bool, limit: int, offset: int = 0) -> list[Notification]:
        q = select(Notification).where(Notification.user_id == user_id)
        if unread_only:
            q = q.where(Notification.is_read.is_(False))
        return list((await self.session.scalars(q.order_by(Notification.scheduled_at.desc()).limit(limit).offset(offset))).all())

    async def mark_read(self, user_id: uuid.UUID, notification_id: uuid.UUID) -> Notification | None:
        await self.session.execute(
            update(Notification).where(Notification.id == notification_id, Notification.user_id == user_id).values(is_read=True)
        )
        return await self.session.scalar(select(Notification).where(Notification.id == notification_id, Notification.user_id == user_id))

    async def mark_all_read(self, user_id: uuid.UUID) -> int:
        result = await self.session.execute(
            update(Notification).where(Notification.user_id == user_id, Notification.is_read.is_(False)).values(is_read=True)
        )
        return int(result.rowcount or 0)  # type: ignore[attr-defined]  # CursorResult of an UPDATE

    # Recipes ------------------------------------------------------------------------------------------------------
    async def recipes(self, recipe_id: uuid.UUID | None = None) -> list[Recipe]:
        """Every recipe, or only `recipe_id`'s."""
        # Plain rows, not ORM objects: 12 000 ingredients took 0.7 s as objects (measured 2026-12-19)
        ri = RecipeIngredient
        query = select(RecipeRow).order_by(RecipeRow.name)
        ing_query = select(ri.recipe_id, ri.food_item_id, ri.name, ri.quantity, ri.unit, ri.staple, ri.grams, ri.fdc_id)
        if recipe_id is not None:
            query, ing_query = query.where(RecipeRow.id == recipe_id), ing_query.where(ri.recipe_id == recipe_id)
        rows = (await self.session.scalars(query)).all()
        by_recipe: dict[uuid.UUID, list[Ingredient]] = {}
        for rid, food, name, quantity, unit, staple, grams, fdc_id in (await self.session.execute(ing_query)).all():
            by_recipe.setdefault(rid, []).append(Ingredient(food, name, quantity, unit, staple, grams, fdc_id))
        return [
            Recipe(
                id=r.id,
                name=r.name,
                description=r.description,
                prep_time_minutes=r.prep_time_minutes,
                difficulty=r.difficulty,
                equipment=list(r.required_equipment),
                styles=list(r.styles),
                base_servings=r.base_servings,
                ingredients=by_recipe.get(r.id, []),
                instructions=tidy_steps(r.instructions),
                source=r.source,
                name_en=r.name_en,
                image_url=r.image_url,
                source_url=r.source_url,
                nutrition=r.nutrition,
            )
            for r in rows
        ]

    # RAG ----------------------------------------------------------------------------------------------------------
    async def search(self, vector: list[float], k: int) -> list[Source]:
        distance = FoodKnowledgeChunk.embedding.cosine_distance(vector)
        rows = await self.session.execute(
            select(FoodKnowledgeChunk, distance.label("d")).where(FoodKnowledgeChunk.embedding.is_not(None)).order_by(distance).limit(k)
        )
        return [
            Source(
                chunk_id=c.source_ref or str(c.id),
                title=c.title,
                content=c.content,
                similarity=1 - float(d),
            )
            for c, d in rows.all()
        ]

    async def replace_chunks(self, source_prefix: str, chunks: list[dict[str, Any]]) -> None:
        """Swap every chunk whose source_ref starts with `source_prefix` for the new ones (re-ingest)."""
        await self.session.execute(delete(FoodKnowledgeChunk).where(FoodKnowledgeChunk.source_ref.startswith(source_prefix)))
        self.session.add_all(FoodKnowledgeChunk(**c) for c in chunks)
        await self.session.flush()

    async def commit(self) -> None:
        await self.session.commit()
