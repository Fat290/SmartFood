import uuid
from datetime import datetime

from sqlalchemy import delete, func, select, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.identity.domain.sessions import ResetCode, Session
from app.modules.identity.infrastructure.models import AuthSession, PasswordReset


class SqlSessionRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def add(self, user_id: uuid.UUID, token_hash: str, expires_at: datetime) -> uuid.UUID:
        await self.session.execute(delete(AuthSession).where(AuthSession.user_id == user_id, AuthSession.expires_at < func.now()))
        row = AuthSession(user_id=user_id, token_hash=token_hash, expires_at=expires_at)
        self.session.add(row)
        await self.session.flush()
        return row.id

    async def get(self, session_id: uuid.UUID) -> Session | None:
        row = await self.session.scalar(select(AuthSession).where(AuthSession.id == session_id).with_for_update())
        if row is None:
            return None
        return Session(row.id, row.user_id, row.token_hash, row.previous_hash, row.rotated_at, row.expires_at)

    async def rotate(self, session: Session, token_hash: str, now: datetime, expires_at: datetime) -> None:
        await self.session.execute(
            update(AuthSession)
            .where(AuthSession.id == session.id)
            .values(token_hash=token_hash, previous_hash=session.token_hash, rotated_at=now, expires_at=expires_at)
        )

    async def delete(self, session_id: uuid.UUID) -> None:
        await self.session.execute(delete(AuthSession).where(AuthSession.id == session_id))

    async def delete_all(self, user_id: uuid.UUID) -> None:
        await self.session.execute(delete(AuthSession).where(AuthSession.user_id == user_id))

    async def set_code(self, user_id: uuid.UUID, code_hash: str, expires_at: datetime) -> None:
        values = {"code_hash": code_hash, "expires_at": expires_at, "tries": 0}
        stmt = insert(PasswordReset).values(user_id=user_id, **values)
        await self.session.execute(stmt.on_conflict_do_update(index_elements=["user_id"], set_=values))

    async def get_code(self, user_id: uuid.UUID) -> ResetCode | None:
        row = await self.session.scalar(select(PasswordReset).where(PasswordReset.user_id == user_id).with_for_update())
        return ResetCode(row.code_hash, row.expires_at, row.tries) if row else None

    async def count_try(self, user_id: uuid.UUID) -> None:
        await self.session.execute(update(PasswordReset).where(PasswordReset.user_id == user_id).values(tries=PasswordReset.tries + 1))

    async def delete_code(self, user_id: uuid.UUID) -> None:
        await self.session.execute(delete(PasswordReset).where(PasswordReset.user_id == user_id))

    async def commit(self) -> None:
        await self.session.commit()
