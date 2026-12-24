import uuid
from dataclasses import asdict
from datetime import datetime
from typing import Any

from sqlalchemy import delete, func, select, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.identity.domain.body import BodyProfile
from app.modules.identity.domain.entities import (
    Household,
    HouseholdRole,
    Identity,
    Member,
    Provider,
    UserAccount,
    new_invite_code,
)
from app.modules.identity.domain.sessions import PendingSignup, ResetCode
from app.modules.identity.infrastructure.models import (
    AuthIdentity,
    BodyRow,
    PendingSignupRow,
    User,
)
from app.modules.identity.infrastructure.models import Household as HouseholdRow


def _to_entity(row: User) -> UserAccount:
    return UserAccount(
        id=row.id,
        full_name=row.full_name,
        email=row.email,
        household_id=row.household_id,
        household_role=row.household_role,  # type: ignore[arg-type]  # CHECK constraint keeps it to HouseholdRole
        kitchen_profile=row.kitchen_profile,
        consent_store_crops=row.consent_store_crops,
        created_at=row.created_at,
        reminder_days_before=row.reminder_days_before,
        reminder_hour=row.reminder_hour,
        avatar_url=row.avatar_url,
        onboarded=row.onboarded,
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

    async def add(self, full_name: str, email: str, household_id: uuid.UUID) -> UserAccount:
        row = User(full_name=full_name, email=email, household_id=household_id, household_role="owner", kitchen_profile={})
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


def _identity(row: AuthIdentity) -> Identity:
    return Identity(
        row.id, row.user_id, row.provider, row.subject, row.email, row.email_verified, row.password_hash, row.created_at  # type: ignore[arg-type]  # CHECK
    )


class SqlIdentityRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def of_user(self, user_id: uuid.UUID) -> list[Identity]:
        # The password, the main way in, first; then by when each was added (two rows can share a created_at)
        rows = await self.session.scalars(
            select(AuthIdentity).where(AuthIdentity.user_id == user_id).order_by(AuthIdentity.provider != "password", AuthIdentity.created_at)
        )
        return [_identity(r) for r in rows]

    async def find(self, provider: Provider, subject: str) -> Identity | None:
        row = await self.session.scalar(select(AuthIdentity).where(AuthIdentity.provider == provider, AuthIdentity.subject == subject))
        return _identity(row) if row else None

    async def add(
        self, user_id: uuid.UUID, provider: Provider, subject: str, email: str, verified: bool, password_hash: str | None = None
    ) -> None:
        self.session.add(
            AuthIdentity(
                user_id=user_id, provider=provider, subject=subject, email=email, email_verified=verified, password_hash=password_hash
            )
        )
        await self.session.flush()

    async def update(self, identity_id: uuid.UUID, values: dict[str, Any]) -> None:
        await self.session.execute(update(AuthIdentity).where(AuthIdentity.id == identity_id).values(**values))

    async def delete(self, identity_id: uuid.UUID) -> None:
        await self.session.execute(delete(AuthIdentity).where(AuthIdentity.id == identity_id))

    async def set_pending(
        self, email: str, full_name: str, password_hash: str, code_hash: str, expires_at: datetime, user_id: uuid.UUID | None = None
    ) -> None:
        values = {
            "full_name": full_name, "password_hash": password_hash, "code_hash": code_hash, "expires_at": expires_at, "tries": 0,
            "user_id": user_id,
        }  # fmt: skip
        stmt = insert(PendingSignupRow).values(email=email, **values)
        await self.session.execute(stmt.on_conflict_do_update(index_elements=["email"], set_=values))

    async def get_pending(self, email: str) -> PendingSignup | None:
        row = await self.session.scalar(select(PendingSignupRow).where(PendingSignupRow.email == email).with_for_update())
        if row is None:
            return None
        return PendingSignup(row.email, row.full_name, row.password_hash, ResetCode(row.code_hash, row.expires_at, row.tries, "verify"), row.user_id)

    async def count_pending_try(self, email: str) -> None:
        await self.session.execute(
            update(PendingSignupRow).where(PendingSignupRow.email == email).values(tries=PendingSignupRow.tries + 1)
        )

    async def delete_pending(self, email: str) -> None:
        await self.session.execute(delete(PendingSignupRow).where(PendingSignupRow.email == email))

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
            # The owner first: two accounts made in the same clock tick (Windows, ~15 ms) have the same created_at
            await self.session.scalars(
                select(User).where(User.household_id == household_id).order_by(User.household_role != "owner", User.created_at).execution_options(populate_existing=True)
            )
        ).all()
        members = [Member(u.id, u.full_name, u.email, u.household_role, u.created_at, u.avatar_url) for u in users]  # type: ignore[arg-type]
        return Household(id=row.id, name=row.name, invite_code=row.invite_code, members=members)

    async def find_by_code(self, code: str) -> uuid.UUID | None:
        return await self.session.scalar(select(HouseholdRow.id).where(HouseholdRow.invite_code == code))

    async def kitchen(self, household_id: uuid.UUID) -> dict[str, Any]:
        row = await self.session.get(HouseholdRow, household_id, populate_existing=True)
        members = await self.session.scalar(select(func.count()).select_from(User).where(User.household_id == household_id)) or 1
        return {"household_size": min(members, 20), **(row.kitchen if row else {})}

    async def update_kitchen(self, household_id: uuid.UUID, changes: dict[str, Any]) -> None:
        row = await self.session.get(HouseholdRow, household_id)
        if row is not None:
            row.kitchen = {**row.kitchen, **changes}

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


async def profile_of(session: AsyncSession, user_id: uuid.UUID) -> dict[str, Any]:
    """A person's kitchen profile as the advisors read it: their own diet, tastes, allergies, goals and target, with
    the tools and household size of the kitchen they are in (as use_cases.kitchen_profile)."""
    user = await session.get(User, user_id)
    if user is None:
        return {}
    return {**user.kitchen_profile, **await SqlHouseholdRepository(session).kitchen(user.household_id)}
