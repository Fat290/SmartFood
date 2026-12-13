import uuid

from sqlalchemy import ColumnElement, delete, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.advisory.infrastructure.models import CookIdea, MealLog
from app.modules.identity.infrastructure.models import Household, User
from app.modules.inventory.infrastructure.models import (
    InventoryEntry,
    UsageRecord,
    WasteRecord,
)
from app.modules.recognition.infrastructure.models import AIDetection, AIScan


class SqlAccountData:
    """Everything outside the users table that deleting an account touches. What is only the user's own (scans, meals,
    conversations, notifications, push devices) goes with the users row: those foreign keys cascade."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def lock(self, household_id: uuid.UUID) -> None:
        """Two members deleting their accounts at once wait for each other, so one cannot inherit from the other's ghost."""
        await self.session.execute(select(Household.id).where(Household.id == household_id).with_for_update())

    async def photos(self, user_id: uuid.UUID) -> list[str]:
        """Every stored photo of theirs: their avatar, scans, kept crops, meals, cooked dishes."""
        queries = (
            select(User.avatar_url).where(User.id == user_id),
            select(AIScan.image_url).where(AIScan.user_id == user_id),
            select(AIDetection.crop_image_url).join(AIScan, AIScan.id == AIDetection.scan_id).where(AIScan.user_id == user_id),
            select(MealLog.photo_url).where(MealLog.user_id == user_id),
            select(CookIdea.photo_url).where(CookIdea.user_id == user_id),
        )
        return sorted({url for q in queries for url in await self.session.scalars(q) if url})

    async def hand_over(self, user_id: uuid.UUID) -> None:
        """Food they added to a kitchen other people use stays there (user decision 2026-12-11) and goes to its owner,
        with its used / thrown-away records, so the kitchen's report does not change. Also in kitchens they have left:
        the rows still carry their id, and the foreign key would delete them with the account."""

        def heir(household: ColumnElement[uuid.UUID]) -> ColumnElement[uuid.UUID]:
            return (
                select(User.id)
                .where(User.household_id == household, User.id != user_id)
                .order_by((User.household_role == "owner").desc(), User.created_at)
                .limit(1)
                .correlate(InventoryEntry)
                .scalar_subquery()
            )

        for record in (UsageRecord, WasteRecord):
            kitchen = (
                select(InventoryEntry.household_id)
                .where(InventoryEntry.id == record.inventory_entry_id)
                .correlate(record)
                .scalar_subquery()
            )
            await self.session.execute(
                update(record)
                .where(record.user_id == user_id, heir(kitchen).is_not(None))
                .values(user_id=heir(kitchen))
                .execution_options(synchronize_session=False)
            )
        owner = heir(InventoryEntry.household_id)  # type: ignore[arg-type]  # a mapped column is a column element
        await self.session.execute(
            update(InventoryEntry)
            .where(InventoryEntry.user_id == user_id, owner.is_not(None))
            .values(user_id=owner)
            .execution_options(synchronize_session=False)
        )

    async def delete_user(self, user_id: uuid.UUID) -> None:
        await self.session.execute(delete(User).where(User.id == user_id))
