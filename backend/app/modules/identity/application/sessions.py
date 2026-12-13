"""Staying signed in (a 15-minute access token renewed by a 30-day refresh token) and the forgotten password."""

import hashlib
import secrets
import uuid
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

from app.core.config import settings
from app.core.exceptions import Forbidden, InvalidInput, NotFound, Unauthorized
from app.core.security import create_access_token, hash_password, verify_password
from app.modules.identity.domain.entities import UserAccount
from app.modules.identity.domain.repositories import UserRepository
from app.modules.identity.domain.sessions import (
    RESET_CODE_TTL,
    Device,
    SessionRepository,
)


@dataclass(frozen=True)
class Tokens:
    access: str
    refresh: str | None  # None: the browser already holds a newer one, leave it


def _new_secret() -> tuple[str, str]:
    secret = secrets.token_urlsafe(32)
    return secret, _hash(secret)


def _hash(secret: str) -> str:
    """Plain SHA-256: the secret is 256 random bits, so there is nothing to guess (unlike a password)."""
    return hashlib.sha256(secret.encode()).hexdigest()


def _read(token: str | None) -> tuple[uuid.UUID, str]:
    """`<session id>.<secret>` -> the id and the secret's hash."""
    session_id, _, secret = (token or "").partition(".")
    try:
        return uuid.UUID(session_id), _hash(secret)
    except ValueError as exc:
        raise Unauthorized("Not signed in") from exc


def _expiry(now: datetime) -> datetime:
    return now + timedelta(days=settings.refresh_expire_days)


async def start_session(sessions: SessionRepository, user_id: uuid.UUID, user_agent: str | None) -> Tokens:
    secret, token_hash = _new_secret()
    session_id = await sessions.add(user_id, token_hash, _expiry(datetime.now(UTC)), user_agent)
    await sessions.commit()
    return Tokens(create_access_token(user_id), f"{session_id.hex}.{secret}")


async def refresh_session(sessions: SessionRepository, token: str | None, user_agent: str | None) -> Tokens:
    """Swap the refresh token for a new pair; each works once. One that was used before means a copy is going round,
    and nobody can tell whose it is: the whole session ends and its owner signs in again.
    shortcut: an answer lost on the way leaves the browser with a used token, which signs it out; rare enough."""
    session_id, token_hash = _read(token)
    session = await sessions.get(session_id)
    if session is None:
        raise Unauthorized("Not signed in")
    now = datetime.now(UTC)
    if session.is_race(token_hash, now):
        return Tokens(create_access_token(session.user_id), None)
    if token_hash != session.token_hash or now >= session.expires_at:
        await sessions.delete(session.id)
        await sessions.commit()
        raise Unauthorized("This session has ended, sign in again")
    secret, new_hash = _new_secret()
    await sessions.rotate(session, new_hash, now, _expiry(now), user_agent)
    await sessions.commit()
    return Tokens(create_access_token(session.user_id), f"{session.id.hex}.{secret}")


async def end_session(sessions: SessionRepository, token: str | None) -> None:
    """Sign out: the refresh token stops working everywhere. Without a valid one there is nothing to end."""
    try:
        session_id, token_hash = _read(token)
    except Unauthorized:
        return
    session = await sessions.get(session_id)
    if session and token_hash in (session.token_hash, session.previous_hash):
        await sessions.delete(session.id)
        await sessions.commit()


async def new_reset_code(users: UserRepository, sessions: SessionRepository, email: str) -> str | None:
    """A 6-digit code to send to this address; None when no mail should go out (no such account, or the demo account
    everyone shares). The caller answers the same either way."""
    user = await users.get_by_email(email.lower())
    if user is None or user.email == settings.demo_user_email:
        return None
    code = f"{secrets.randbelow(1_000_000):06d}"
    await sessions.set_code(user.id, hash_password(code), datetime.now(UTC) + RESET_CODE_TTL)
    await sessions.commit()
    return code


async def reset_password(
    users: UserRepository, sessions: SessionRepository, email: str, code: str, password: str
) -> UserAccount:
    """Set a new password with the code from the mail. Every device is signed out: whoever knew the old password too.
    One message for every failure, so it does not tell which emails exist or whether the code was close."""
    wrong = InvalidInput("Wrong or expired code")
    user = await users.get_by_email(email.lower())
    reset = await sessions.get_code(user.id) if user else None
    if user is None or reset is None or not reset.is_open(datetime.now(UTC)):
        raise wrong
    if not verify_password(code, reset.code_hash):
        await sessions.count_try(user.id)
        await sessions.commit()
        raise wrong
    await users.update(user.id, {"password_hash": hash_password(password)})
    await sessions.delete_code(user.id)
    await sessions.delete_all(user.id)
    await sessions.commit()
    return user


def current_id(token: str | None) -> uuid.UUID | None:
    """Which session a refresh token belongs to. Not a proof: only use it on the signed-in user's own sessions."""
    try:
        return _read(token)[0]
    except Unauthorized:
        return None


async def list_devices(sessions: SessionRepository, user: UserAccount, current: uuid.UUID | None) -> list[Device]:
    """Where this account is signed in. The demo account is shared by strangers, who see only their own device."""
    devices = await sessions.devices(user.id)
    return [d for d in devices if d.id == current] if user.email == settings.demo_user_email else devices


async def end_device(sessions: SessionRepository, user: UserAccount, session_id: uuid.UUID) -> None:
    """Sign one device out. What it already opened works on for the up to 15 minutes its access token lives."""
    if user.email == settings.demo_user_email:
        raise Forbidden("The demo account is shared by everyone who tries the app")
    if session_id not in {d.id for d in await sessions.devices(user.id)}:
        raise NotFound("This device is not signed in")
    await sessions.delete(session_id)
    await sessions.commit()


async def change_password(
    users: UserRepository, sessions: SessionRepository, user: UserAccount, current: uuid.UUID | None, old: str, new: str
) -> None:
    """Set a new password, proved by the old one; every other device is signed out."""
    if user.email == settings.demo_user_email:
        raise Forbidden("The demo account is shared by everyone who tries the app and keeps its password")
    if user.password_hash is None or not verify_password(old, user.password_hash):
        raise InvalidInput("Wrong current password")
    await users.update(user.id, {"password_hash": hash_password(new)})
    await sessions.delete_all(user.id, keep=current)
    await sessions.commit()
