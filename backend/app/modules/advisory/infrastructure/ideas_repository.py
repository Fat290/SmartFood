import uuid
from datetime import date

from sqlalchemy import exists, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.advisory.domain.shopping_ideas import Idea
from app.modules.advisory.infrastructure.models import ShoppingIdea


def _idea(r: ShoppingIdea) -> Idea:
    return Idea(r.name, r.quantity, r.unit, r.zone, r.category, r.reason, r.id)


class SqlIdeaRepository:
    """One user's AI shopping ideas (never the household's: each person asks for their own)."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def open(self, user_id: uuid.UUID) -> list[Idea]:
        rows = await self.session.scalars(
            select(ShoppingIdea).where(ShoppingIdea.user_id == user_id, ShoppingIdea.status == "open").order_by(ShoppingIdea.created_at)
        )
        return [_idea(r) for r in rows]

    async def asked_on(self, user_id: uuid.UUID, day: date) -> bool:
        return bool(await self.session.scalar(select(exists().where(ShoppingIdea.user_id == user_id, ShoppingIdea.suggested_on == day))))

    async def add_many(self, user_id: uuid.UUID, day: date, ideas: list[Idea]) -> None:
        self.session.add_all(
            ShoppingIdea(user_id=user_id, suggested_on=day, name=i.name, quantity=i.quantity, unit=i.unit, zone=i.zone, category=i.category, reason=i.reason)
            for i in ideas
        )
        await self.session.flush()

    async def get_open(self, user_id: uuid.UUID, idea_id: uuid.UUID) -> Idea | None:
        row = await self.session.scalar(
            select(ShoppingIdea).where(ShoppingIdea.id == idea_id, ShoppingIdea.user_id == user_id, ShoppingIdea.status == "open")
        )
        return _idea(row) if row else None

    async def set_status(self, idea_id: uuid.UUID, status: str) -> None:
        await self.session.execute(update(ShoppingIdea).where(ShoppingIdea.id == idea_id).values(status=status))

    async def commit(self) -> None:
        await self.session.commit()
