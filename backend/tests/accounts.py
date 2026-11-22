"""Clean-up for tests that register throw-away accounts against the dev database."""

from sqlalchemy import delete, select

from app.core.db import SessionLocal
from app.modules.identity.infrastructure.models import Household, User


async def delete_accounts(*emails: str) -> None:
    """Delete the users, then every household of theirs left empty (cascades to its storage, entries and records)."""
    async with SessionLocal() as s:
        households = set((await s.scalars(select(User.household_id).where(User.email.in_(emails)))).all())
        await s.execute(delete(User).where(User.email.in_(emails)))
        for h in households:
            if await s.scalar(select(User.id).where(User.household_id == h).limit(1)) is None:
                await s.execute(delete(Household).where(Household.id == h))
        await s.commit()
