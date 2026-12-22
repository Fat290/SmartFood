import uuid
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Literal, Protocol

from app.modules.identity.domain.entities import AuthMethod

# Two tabs waking up together both send the token the first of them has just used up: a race, not a theft
RACE = timedelta(seconds=30)
RESET_CODE_TTL = timedelta(minutes=15)
RESET_CODE_TRIES = 5
# a new password, proving the email of a password signing in, or a change in Settings sent to the main email
CodePurpose = Literal["reset", "verify", "confirm"]


@dataclass(frozen=True)
class Session:
    """One sign-in on one device. Its refresh token changes on every use; only hashes are stored."""

    id: uuid.UUID
    user_id: uuid.UUID
    token_hash: str
    previous_hash: str | None
    rotated_at: datetime
    expires_at: datetime
    auth_method: AuthMethod = "password"
    idp: str | None = None  # the identity provider of an sso session: google

    def is_race(self, token_hash: str, now: datetime) -> bool:
        return token_hash == self.previous_hash and now - self.rotated_at <= RACE


# First match wins: most browsers also name the ones they descend from
_BROWSERS = (
    ("coc_coc_browser", "Cốc Cốc"), ("Edg", "Edge"), ("OPR/", "Opera"), ("SamsungBrowser", "Samsung Internet"),
    ("Firefox", "Firefox"), ("FxiOS", "Firefox"), ("Chrome", "Chrome"), ("CriOS", "Chrome"), ("Safari", "Safari"),
)  # fmt: skip
_SYSTEMS = (
    ("iPhone", "iPhone"), ("iPad", "iPad"), ("Android", "Android"), ("Windows", "Windows"), ("Mac OS X", "macOS"),
    ("CrOS", "ChromeOS"), ("Linux", "Linux"),
)  # fmt: skip


def _first(names: tuple[tuple[str, str], ...], user_agent: str | None) -> str | None:
    return next((name for mark, name in names if mark in (user_agent or "")), None)


@dataclass(frozen=True)
class Device:
    """One signed-in device, as its owner sees it in Settings."""

    id: uuid.UUID
    user_agent: str | None
    last_used_at: datetime  # its last renewal, so up to 15 minutes old
    created_at: datetime
    auth_method: AuthMethod = "password"
    idp: str | None = None

    @property
    def browser(self) -> str | None:
        return _first(_BROWSERS, self.user_agent)

    @property
    def system(self) -> str | None:
        return _first(_SYSTEMS, self.user_agent)


@dataclass(frozen=True)
class ResetCode:
    code_hash: str
    expires_at: datetime
    tries: int
    purpose: CodePurpose = "reset"

    def is_open(self, now: datetime) -> bool:
        return now < self.expires_at and self.tries < RESET_CODE_TRIES


@dataclass(frozen=True)
class PendingSignup:
    """A password sign-up waiting for the code mailed to its address: no account is touched before the code."""

    email: str
    full_name: str
    password_hash: str
    code: ResetCode
    user_id: uuid.UUID | None = None  # a password added to this account in Settings, not a sign-up


class SessionRepository(Protocol):
    """Sessions and password-reset codes. The reads lock the row, so two requests with one token (or two guesses of
    one code) are judged one after the other."""

    async def add(
        self, user_id: uuid.UUID, token_hash: str, expires_at: datetime, user_agent: str | None, method: AuthMethod, idp: str | None
    ) -> uuid.UUID:
        """Also drops this user's expired sessions, so the table does not grow with old sign-ins."""
        ...

    async def get(self, session_id: uuid.UUID) -> Session | None: ...

    async def rotate(
        self, session: Session, token_hash: str, now: datetime, expires_at: datetime, user_agent: str | None
    ) -> None: ...

    async def devices(self, user_id: uuid.UUID) -> list[Device]:
        """Sessions still open, the last used first."""
        ...

    async def delete(self, session_id: uuid.UUID) -> None: ...

    async def delete_all(self, user_id: uuid.UUID, keep: uuid.UUID | None = None, method: AuthMethod | None = None) -> None:
        """Every session of the user but `keep`; with a method, only the ones signed in that way."""
        ...

    async def set_code(self, user_id: uuid.UUID, code_hash: str, expires_at: datetime, purpose: CodePurpose) -> None:
        """Replaces the user's earlier code."""
        ...

    async def get_code(self, user_id: uuid.UUID) -> ResetCode | None: ...

    async def count_try(self, user_id: uuid.UUID) -> None: ...

    async def delete_code(self, user_id: uuid.UUID) -> None: ...

    async def commit(self) -> None: ...
