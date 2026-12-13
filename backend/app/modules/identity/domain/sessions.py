import uuid
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Protocol

# Two tabs waking up together both send the token the first of them has just used up: a race, not a theft
RACE = timedelta(seconds=30)
RESET_CODE_TTL = timedelta(minutes=15)
RESET_CODE_TRIES = 5


@dataclass(frozen=True)
class Session:
    """One sign-in on one device. Its refresh token changes on every use; only hashes are stored."""

    id: uuid.UUID
    user_id: uuid.UUID
    token_hash: str
    previous_hash: str | None
    rotated_at: datetime
    expires_at: datetime

    def is_race(self, token_hash: str, now: datetime) -> bool:
        return token_hash == self.previous_hash and now - self.rotated_at <= RACE


@dataclass(frozen=True)
class ResetCode:
    code_hash: str
    expires_at: datetime
    tries: int

    def is_open(self, now: datetime) -> bool:
        return now < self.expires_at and self.tries < RESET_CODE_TRIES


class SessionRepository(Protocol):
    """Sessions and password-reset codes. The reads lock the row, so two requests with one token (or two guesses of
    one code) are judged one after the other."""

    async def add(self, user_id: uuid.UUID, token_hash: str, expires_at: datetime) -> uuid.UUID:
        """Also drops this user's expired sessions, so the table does not grow with old sign-ins."""
        ...

    async def get(self, session_id: uuid.UUID) -> Session | None: ...

    async def rotate(self, session: Session, token_hash: str, now: datetime, expires_at: datetime) -> None: ...

    async def delete(self, session_id: uuid.UUID) -> None: ...

    async def delete_all(self, user_id: uuid.UUID) -> None: ...

    async def set_code(self, user_id: uuid.UUID, code_hash: str, expires_at: datetime) -> None:
        """Replaces the user's earlier code."""
        ...

    async def get_code(self, user_id: uuid.UUID) -> ResetCode | None: ...

    async def count_try(self, user_id: uuid.UUID) -> None: ...

    async def delete_code(self, user_id: uuid.UUID) -> None: ...

    async def commit(self) -> None: ...
