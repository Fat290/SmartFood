import uuid
from dataclasses import asdict
from decimal import Decimal
from typing import Any

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.advisory.domain.cook import CookIngredient, Dish
from app.modules.advisory.infrastructure.models import CookIdea


def ingredients_of(rows: list[dict[str, Any]]) -> list[CookIngredient]:
    return [
        CookIngredient(
            i["label"], Decimal(i["quantity"]) if i.get("quantity") is not None else None, i.get("unit"),
            uuid.UUID(i["entry_id"]) if i.get("entry_id") else None, bool(i.get("staple")), i.get("usda_name", ""),
            float(i.get("grams") or 0), i.get("fdc_id"),
        )
        for i in rows
    ]  # fmt: skip


def _dish(r: CookIdea) -> Dish:
    return Dish(r.name, r.style, r.minutes, r.servings, r.summary, ingredients_of(r.ingredients), list(r.steps), r.id, r.saved, r.photo_url)


def ingredient_json(i: CookIngredient) -> dict[str, Any]:
    d = asdict(i)
    return {**d, "quantity": str(i.quantity) if i.quantity is not None else None, "entry_id": str(i.entry_id) if i.entry_id else None}


class SqlCookRepository:
    """One user's AI dishes (each person asks for their own, from the shared kitchen)."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def rows(self, user_id: uuid.UUID) -> list[CookIdea]:
        """Saved dishes first, then the latest batch in the model's order."""
        found = await self.session.scalars(
            select(CookIdea).where(CookIdea.user_id == user_id).order_by(CookIdea.saved.desc(), CookIdea.created_at, CookIdea.position)
        )
        return list(found)

    async def all(self, user_id: uuid.UUID) -> list[Dish]:
        return [_dish(r) for r in await self.rows(user_id)]

    async def last_key(self, user_id: uuid.UUID) -> str | None:
        return await self.session.scalar(
            select(CookIdea.stock_key).where(CookIdea.user_id == user_id).order_by(CookIdea.created_at.desc()).limit(1)
        )

    async def replace_unsaved(self, user_id: uuid.UUID, dishes: list[Dish], key: str) -> list[str]:
        """The new batch in place of the dishes not saved; returns the photos of the dropped ones (to delete)."""
        dropped = [r.photo_url for r in await self.rows(user_id) if not r.saved and r.photo_url]
        await self.session.execute(delete(CookIdea).where(CookIdea.user_id == user_id, CookIdea.saved.is_(False)))
        self.session.add_all(
            CookIdea(
                user_id=user_id, name=d.name, style=d.style, minutes=d.minutes, servings=d.servings, summary=d.summary,
                ingredients=[ingredient_json(i) for i in d.ingredients], steps=d.steps, stock_key=key, position=n,
            )
            for n, d in enumerate(dishes)
        )  # fmt: skip
        await self.session.flush()
        return dropped

    async def get(self, user_id: uuid.UUID, idea_id: uuid.UUID) -> CookIdea | None:
        return await self.session.scalar(select(CookIdea).where(CookIdea.id == idea_id, CookIdea.user_id == user_id))

    async def commit(self) -> None:
        await self.session.commit()
