import uuid
from dataclasses import asdict
from typing import Any

from sqlalchemy import delete, select, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.identity.domain.body import BodyProfile
from app.modules.identity.domain.entities import (
    Household,
    HouseholdRole,
    Member,
    UserAccount,
    new_invite_code,
)
from app.modules.identity.infrastructure.models import BodyRow, User
from app.modules.identity.infrastructure.models import Household as HouseholdRow


def _to_entity(row: User) -> UserAccount:
    return UserAccount(
        id=row.id,
        full_name=row.full_name,
        email=row.email,
        password_hash=row.password_hash,
        google_sub=row.google_sub,
        household_id=row.household_id,
        household_role=row.household_role,  # type: ignore[arg-type]  # CHECK constraint keeps it to HouseholdRole
        kitchen_profile=row.kitchen_profile,
        consent_store_crops=row.consent_store_crops,
        created_at=row.created_at,
        reminder_days_before=row.reminder_days_before,
        reminder_hour=row.reminder_hour,
        avatar_url=row.avatar_url,
    )


class SqlUserRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get(self, user_id: uuid.UUID) -> UserAccount | None:
        row = await self.session.get(User, user_id, populate_existing=True)
        return _to_entity(row) if row else None

    async def get_by_email(self, email: str) -> UserAccount | None:
        row = await self.session.scalar(select(User).where(User.email == email))
        return _to_entity(row) if row else None

    async def get_by_google_sub(self, sub: str) -> UserAccount | None:
        row = await self.session.scalar(select(User).where(User.google_sub == sub))
        return _to_entity(row) if row else None

    async def add(
        self, full_name: str, email: str, password_hash: str | None, household_id: uuid.UUID, google_sub: str | None = None
    ) -> UserAccount:
        row = User(
            full_name=full_name,
            email=email,
            password_hash=password_hash,
            google_sub=google_sub,
            household_id=household_id,
            household_role="owner",
            kitchen_profile={},
        )
        self.session.add(row)
        await self.session.flush()
        await self.session.refresh(row)  # server defaults: created_at, consent_store_crops
        return _to_entity(row)

    async def update(self, user_id: uuid.UUID, values: dict[str, Any]) -> None:
        await self.session.execute(update(User).where(User.id == user_id).values(**values))

    async def body(self, user_id: uuid.UUID) -> BodyProfile:
        row = await self.session.get(BodyRow, user_id)
        if row is None:
            return BodyProfile()
        weight = None if row.weight_kg is None else float(row.weight_kg)
        return BodyProfile(row.height_cm, weight, row.birth_year, row.sex, row.activity)  # type: ignore[arg-type]  # CHECKs

    async def set_body(self, user_id: uuid.UUID, body: BodyProfile) -> None:
        values = asdict(body)
        if body == BodyProfile():
            await self.session.execute(delete(BodyRow).where(BodyRow.user_id == user_id))
        else:
            stmt = insert(BodyRow).values(user_id=user_id, **values)
            await self.session.execute(stmt.on_conflict_do_update(index_elements=["user_id"], set_=values))

    async def commit(self) -> None:
        await self.session.commit()


class SqlHouseholdRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(self, name: str) -> uuid.UUID:
        row = HouseholdRow(name=name, invite_code=new_invite_code())
        self.session.add(row)
        await self.session.flush()
        return row.id

    async def get(self, household_id: uuid.UUID) -> Household | None:
        row = await self.session.get(HouseholdRow, household_id, populate_existing=True)
        if row is None:
            return None
        users = (
            await self.session.scalars(
                select(User).where(User.household_id == household_id).order_by(User.created_at).execution_options(populate_existing=True)
            )
        ).all()
        members = [Member(u.id, u.full_name, u.email, u.household_role, u.created_at, u.avatar_url) for u in users]  # type: ignore[arg-type]
        return Household(id=row.id, name=row.name, invite_code=row.invite_code, members=members)

    async def find_by_code(self, code: str) -> uuid.UUID | None:
        return await self.session.scalar(select(HouseholdRow.id).where(HouseholdRow.invite_code == code))

    async def rename(self, household_id: uuid.UUID, name: str) -> None:
        await self.session.execute(update(HouseholdRow).where(HouseholdRow.id == household_id).values(name=name))

    async def regenerate_code(self, household_id: uuid.UUID) -> None:
        for _ in range(5):  # a clash on 6 random characters is rare; retry with another code
            try:
                async with self.session.begin_nested():
                    await self.session.execute(
                        update(HouseholdRow).where(HouseholdRow.id == household_id).values(invite_code=new_invite_code())
                    )
                return
            except IntegrityError:
                continue
        raise RuntimeError("Could not find a free invite code")

    async def set_member(self, user_id: uuid.UUID, household_id: uuid.UUID, role: HouseholdRole) -> None:
        await self.session.execute(update(User).where(User.id == user_id).values(household_id=household_id, household_role=role))

    async def delete(self, household_id: uuid.UUID) -> None:
        await self.session.execute(delete(HouseholdRow).where(HouseholdRow.id == household_id))
