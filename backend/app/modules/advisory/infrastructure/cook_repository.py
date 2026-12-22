import uuid
from dataclasses import asdict
from decimal import Decimal
from typing import Any

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.advisory.domain.cook import CookIngredient, Dish
from app.modules.advisory.domain.recipes import tidy_steps
from app.modules.advisory.infrastructure.models import CookIdea, Recipe


def ingredients_of(rows: list[dict[str, Any]]) -> list[CookIngredient]:
    return [
        CookIngredient(
            i["label"], Decimal(i["quantity"]) if i.get("quantity") is not None else None, i.get("unit"),
            uuid.UUID(i["entry_id"]) if i.get("entry_id") else None, bool(i.get("staple")), i.get("usda_name", ""),
            float(i.get("grams") or 0), i.get("fdc_id"),
        )
        for i in rows
    ]  # fmt: skip


def _dish(r: CookIdea, recipe: Recipe | None = None) -> Dish:
    return Dish(
        r.name, r.style, r.minutes, r.servings, r.summary, ingredients_of(r.ingredients), tidy_steps(r.steps), r.id, r.saved, r.photo_url,
        recipe_id=r.recipe_id, image_url=recipe.image_url if recipe else None, source_url=recipe.source_url if recipe else None,
        nutrition=recipe.nutrition if recipe else None,
    )  # fmt: skip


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
        return await self.dishes(await self.rows(user_id))

    async def dishes(self, rows: list[CookIdea]) -> list[Dish]:
        """The rows as dishes, a library copy with its recipe's photo, link and figures."""
        ids = {r.recipe_id for r in rows if r.recipe_id}
        recipes = {x.id: x for x in await self.session.scalars(select(Recipe).where(Recipe.id.in_(ids)))} if ids else {}
        return [_dish(r, recipes.get(r.recipe_id) if r.recipe_id else None) for r in rows]

    async def copy_of(self, user_id: uuid.UUID, dish: Dish, key: str) -> tuple[CookIdea, list[str]]:
        """The user's copy of a library recipe: the one they have (a saved one first), else a new one in place of the
        dishes not saved, as a new batch would. Returns it and the photos of the dropped dishes (to delete)."""
        query = select(CookIdea).where(CookIdea.user_id == user_id, CookIdea.recipe_id == dish.recipe_id).order_by(CookIdea.saved.desc())
        if have := await self.session.scalar(query.limit(1)):
            return have, []
        dropped = await self.replace_unsaved(user_id, [dish], key)
        row = await self.session.scalar(query.limit(1))
        assert row is not None
        return row, dropped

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
                ingredients=[ingredient_json(i) for i in d.ingredients], steps=d.steps, stock_key=key, position=n, recipe_id=d.recipe_id,
            )
            for n, d in enumerate(dishes)
        )  # fmt: skip
        await self.session.flush()
        return dropped

    async def get(self, user_id: uuid.UUID, idea_id: uuid.UUID) -> CookIdea | None:
        return await self.session.scalar(select(CookIdea).where(CookIdea.id == idea_id, CookIdea.user_id == user_id))

    async def commit(self) -> None:
        await self.session.commit()
