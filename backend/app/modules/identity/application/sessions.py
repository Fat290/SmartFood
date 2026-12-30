"""Staying signed in (a 15-minute access token renewed by a 30-day refresh token) and the forgotten password."""

import hashlib
import secrets
import uuid
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

from app.core.config import settings
from app.core.exceptions import Forbidden, InvalidInput, NotFound, Unauthorized
from app.core.security import create_access_token, hash_password, verify_password
from app.modules.identity.domain.entities import AuthMethod, Identity, UserAccount
from app.modules.identity.domain.repositories import IdentityRepository, UserRepository
from app.modules.identity.domain.sessions import (
    RESET_CODE_TTL,
    CodePurpose,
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


async def start_session(
    sessions: SessionRepository, user_id: uuid.UUID, user_agent: str | None, method: AuthMethod = "password", idp: str | None = None
) -> Tokens:
    secret, token_hash = _new_secret()
    session_id = await sessions.add(user_id, token_hash, _expiry(datetime.now(UTC)), user_agent, method, idp)
    await sessions.commit()
    return Tokens(create_access_token(user_id, method, idp), f"{session_id.hex}.{secret}")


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
        return Tokens(create_access_token(session.user_id, session.auth_method, session.idp), None)
    if token_hash != session.token_hash or now >= session.expires_at:
        await sessions.delete(session.id)
        await sessions.commit()
        raise Unauthorized("This session has ended, sign in again")
    secret, new_hash = _new_secret()
    await sessions.rotate(session, new_hash, now, _expiry(now), user_agent)
    await sessions.commit()
    return Tokens(create_access_token(session.user_id, session.auth_method, session.idp), f"{session.id.hex}.{secret}")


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


async def account_of(users: UserRepository, identities: IdentityRepository, email: str) -> UserAccount | None:
    """The account an email signs in to: the one whose password has it (an email added in Settings may differ from
    the account's own, user decision 2026-12-21), else the one with that email."""
    known = await identities.find("password", email)
    return await users.get(known.user_id) if known else await users.get_by_email(email)


async def new_reset_code(users: UserRepository, identities: IdentityRepository, sessions: SessionRepository, email: str) -> str | None:
    """A 6-digit code to send to this address; None when no mail should go out (no such account, the demo account
    everyone shares, or a code for a sign-up or a Settings change still open: anyone may ask for a reset, and it would
    void that code). The caller answers the same either way."""
    user = await account_of(users, identities, email.lower())
    if user is None or user.email == settings.demo_user_email:
        return None
    waiting = await sessions.get_code(user.id)
    if waiting and waiting.purpose != "reset" and waiting.is_open(datetime.now(UTC)):
        return None
    return await new_code(sessions, user.id, "reset")


def six_digits() -> str:
    return f"{secrets.randbelow(1_000_000):06d}"


async def new_code(sessions: SessionRepository, user_id: uuid.UUID, purpose: CodePurpose) -> str:
    """A mailed code for this user; it replaces their earlier one."""
    code = six_digits()
    await sessions.set_code(user_id, hash_password(code), datetime.now(UTC) + RESET_CODE_TTL, purpose)
    await sessions.commit()
    return code


async def password_of(identities: IdentityRepository, user_id: uuid.UUID) -> Identity | None:
    return next((i for i in await identities.of_user(user_id) if i.provider == "password"), None)


async def main_email(identities: IdentityRepository, user: UserAccount) -> str:
    """Where the codes for changes in Settings go (user decision 2026-12-21): the email of the main account, email and
    password, else the account's own (Google's)."""
    known = await password_of(identities, user.id)
    return known.email if known else user.email


async def use_code(sessions: SessionRepository, user: UserAccount, code: str) -> None:
    """Use up the code mailed to the main email by /auth/confirm-code. One message for every failure; 5 wrong tries
    end it. The caller commits with the change it guards."""
    wrong = InvalidInput("Wrong or expired code")
    mailed = await sessions.get_code(user.id)
    if mailed is None or mailed.purpose != "confirm" or not mailed.is_open(datetime.now(UTC)):
        raise wrong
    if not verify_password(code, mailed.code_hash):
        await sessions.count_try(user.id)
        await sessions.commit()
        raise wrong
    await sessions.delete_code(user.id)


async def set_password(identities: IdentityRepository, user: UserAccount, password_hash: str) -> None:
    """A password proved by a code mailed to the account's email: it is verified. A first one is added."""
    known = await password_of(identities, user.id)
    if known:
        await identities.update(known.id, {"password_hash": password_hash, "email_verified": True})
    else:
        await identities.add(user.id, "password", user.email, user.email, True, password_hash)


async def reset_password(
    users: UserRepository, identities: IdentityRepository, sessions: SessionRepository, email: str, code: str, password: str
) -> UserAccount:
    """Set a new password with the code from the mail (a first one for a Google-only account). Every device is signed
    out: whoever knew the old password too. One message for every failure, so it does not tell which emails exist or
    whether the code was close."""
    wrong = InvalidInput("Wrong or expired code")
    user = await account_of(users, identities, email.lower())
    reset = await sessions.get_code(user.id) if user else None
    if user is None or reset is None or reset.purpose != "reset" or not reset.is_open(datetime.now(UTC)):
        raise wrong
    if not verify_password(code, reset.code_hash):
        await sessions.count_try(user.id)
        await sessions.commit()
        raise wrong
    await set_password(identities, user, hash_password(password))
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
    identities: IdentityRepository, sessions: SessionRepository, user: UserAccount, current: uuid.UUID | None, code: str, new: str
) -> None:
    """Set a new password, proved by the code mailed to the main email (user decision 2026-12-21: not the old
    password, so a forgotten one changes too); every other device is signed out."""
    if user.email == settings.demo_user_email:
        raise Forbidden("The demo account is shared by everyone who tries the app and keeps its password")
    known = await password_of(identities, user.id)
    if known is None:
        raise NotFound("This account has no password")
    await use_code(sessions, user, code)
    await identities.update(known.id, {"password_hash": hash_password(new)})
    await sessions.delete_all(user.id, keep=current)
    await sessions.commit()
