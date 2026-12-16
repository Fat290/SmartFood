import uuid
from datetime import datetime

from sqlalchemy import delete, func, select, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.identity.domain.entities import AuthMethod
from app.modules.identity.domain.sessions import CodePurpose, Device, ResetCode, Session
from app.modules.identity.infrastructure.models import AuthSession, PasswordReset


class SqlSessionRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def add(
        self, user_id: uuid.UUID, token_hash: str, expires_at: datetime, user_agent: str | None, method: AuthMethod, idp: str | None
    ) -> uuid.UUID:
        await self.session.execute(delete(AuthSession).where(AuthSession.user_id == user_id, AuthSession.expires_at < func.now()))
        row = AuthSession(
            user_id=user_id, token_hash=token_hash, expires_at=expires_at, user_agent=user_agent, auth_method=method, idp=idp
        )
        self.session.add(row)
        await self.session.flush()
        return row.id

    async def get(self, session_id: uuid.UUID) -> Session | None:
        row = await self.session.scalar(select(AuthSession).where(AuthSession.id == session_id).with_for_update())
        if row is None:
            return None
        return Session(
            row.id, row.user_id, row.token_hash, row.previous_hash, row.rotated_at, row.expires_at, row.auth_method, row.idp  # type: ignore[arg-type]  # CHECK
        )

    async def rotate(
        self, session: Session, token_hash: str, now: datetime, expires_at: datetime, user_agent: str | None
    ) -> None:
        await self.session.execute(
            update(AuthSession)
            .where(AuthSession.id == session.id)
            .values(
                token_hash=token_hash, previous_hash=session.token_hash, rotated_at=now, expires_at=expires_at, user_agent=user_agent
            )
        )

    async def devices(self, user_id: uuid.UUID) -> list[Device]:
        rows = await self.session.scalars(
            select(AuthSession)
            .where(AuthSession.user_id == user_id, AuthSession.expires_at > func.now())
            .order_by(AuthSession.rotated_at.desc())
        )
        return [Device(r.id, r.user_agent, r.rotated_at, r.created_at, r.auth_method, r.idp) for r in rows]  # type: ignore[arg-type]  # CHECK

    async def delete(self, session_id: uuid.UUID) -> None:
        await self.session.execute(delete(AuthSession).where(AuthSession.id == session_id))

    async def delete_all(self, user_id: uuid.UUID, keep: uuid.UUID | None = None, method: AuthMethod | None = None) -> None:
        # IS DISTINCT FROM: without one to keep, every session goes
        stmt = delete(AuthSession).where(AuthSession.user_id == user_id, AuthSession.id.is_distinct_from(keep))
        await self.session.execute(stmt if method is None else stmt.where(AuthSession.auth_method == method))

    async def set_code(self, user_id: uuid.UUID, code_hash: str, expires_at: datetime, purpose: CodePurpose) -> None:
        values = {"code_hash": code_hash, "expires_at": expires_at, "tries": 0, "purpose": purpose}
        stmt = insert(PasswordReset).values(user_id=user_id, **values)
        await self.session.execute(stmt.on_conflict_do_update(index_elements=["user_id"], set_=values))

    async def get_code(self, user_id: uuid.UUID) -> ResetCode | None:
        row = await self.session.scalar(select(PasswordReset).where(PasswordReset.user_id == user_id).with_for_update())
        return ResetCode(row.code_hash, row.expires_at, row.tries, row.purpose) if row else None  # type: ignore[arg-type]  # CHECK

    async def count_try(self, user_id: uuid.UUID) -> None:
        await self.session.execute(update(PasswordReset).where(PasswordReset.user_id == user_id).values(tries=PasswordReset.tries + 1))

    async def delete_code(self, user_id: uuid.UUID) -> None:
        await self.session.execute(delete(PasswordReset).where(PasswordReset.user_id == user_id))

    async def commit(self) -> None:
        await self.session.commit()
