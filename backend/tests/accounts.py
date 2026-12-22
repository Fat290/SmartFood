"""Clean-up for tests that register throw-away accounts against the dev database."""

import httpx
from sqlalchemy import delete, select, update

from app.core.db import SessionLocal
from app.modules.identity.infrastructure.models import (
    AuthIdentity,
    Household,
    PendingSignupRow,
    User,
)


async def delete_accounts(*emails: str) -> None:
    """Delete the users and their unconfirmed sign-ups, then every household of theirs left empty (cascades to its storage, entries and records)."""
    async with SessionLocal() as s:
        households = set((await s.scalars(select(User.household_id).where(User.email.in_(emails)))).all())
        await s.execute(delete(User).where(User.email.in_(emails)))
        await s.execute(delete(PendingSignupRow).where(PendingSignupRow.email.in_(emails)))  # sign-ups never confirmed
        for h in households:
            if await s.scalar(select(User.id).where(User.household_id == h).limit(1)) is None:
                await s.execute(delete(Household).where(Household.id == h))
        await s.commit()


# Every mail the app sends in a test: (to, kind, language, code); filled by the autouse `mails` fixture in conftest.py
SENT: list[tuple[str, str, str, str]] = []


def code_for(email: str, kind: str = "verify") -> str:
    return next(code for to, k, _, code in reversed(SENT) if to == email.lower() and k == kind)


async def confirm(client: httpx.AsyncClient, main_email: str, headers: dict[str, str] | None = None) -> str:
    """Ask for the code a change in Settings needs (/auth/confirm-code) and read it from the mail to the main email."""
    r = await client.post("/auth/confirm-code", headers=headers)
    assert r.status_code == 202, r.text
    return code_for(main_email, "confirm")


async def sign_up(client: httpx.AsyncClient, body: dict[str, str], headers: dict[str, str] | None = None) -> httpx.Response:
    """Register and confirm the mailed code: the answer of /auth/verify-email, signed in."""
    r = await client.post("/auth/register", json=body, headers=headers)
    assert r.status_code == 202, r.text
    return await client.post("/auth/verify-email", json={"email": body["email"], "code": code_for(body["email"])})


async def unverify(email: str) -> None:
    """Make the password of this account one from before sign-up codes were mailed."""
    async with SessionLocal() as s:
        user_id = await s.scalar(select(User.id).where(User.email == email))
        await s.execute(update(AuthIdentity).where(AuthIdentity.user_id == user_id).values(email_verified=False))
        await s.commit()
