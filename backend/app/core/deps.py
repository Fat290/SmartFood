import uuid
from collections.abc import AsyncIterator
from typing import Annotated

from fastapi import Cookie, Depends, Query
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.db import SessionLocal
from app.core.exceptions import Unauthorized
from app.core.security import read_access_token
from app.modules.identity.infrastructure.models import User


async def get_session() -> AsyncIterator[AsyncSession]:
    """One session per request. Use cases commit explicitly; anything not committed is rolled back on close."""
    async with SessionLocal() as session:
        yield session


SessionDep = Annotated[AsyncSession, Depends(get_session)]

# Paging of the list endpoints: no response grows with the account's history. Each route sets its own default
PageLimit = Annotated[int, Query(ge=1, le=100, description="How many, at most 100")]
PageOffset = Annotated[int, Query(ge=0, description="How many to skip, for the next page")]

_bearer = HTTPBearer(auto_error=False)
# The browser's session: the same JWT in an httpOnly cookie set at sign-in, so page scripts never see it (an XSS
# cannot read and send it elsewhere). SameSite=Lax keeps it off cross-site POST/PATCH/DELETE (CSRF)
SESSION_COOKIE = "sfg_session"
# Renews it (identity/application/sessions.py). The browser sends this one to /auth only
REFRESH_COOKIE = "sfg_refresh"


async def get_current_user_id(
    session: SessionDep,
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer)],
    cookie: Annotated[str | None, Cookie(alias=SESSION_COOKIE, include_in_schema=False)] = None,
) -> uuid.UUID:
    """The caller's user id from the Bearer JWT (API clients, tests) or the session cookie (the web app). Without
    either, and only when AUTH_DEV_FALLBACK is on (never in production, see Settings), the seeded demo user."""
    token = credentials.credentials if credentials else cookie
    if token:
        user_id = read_access_token(token)
        if await session.get(User, user_id) is None:
            raise Unauthorized("User no longer exists")
        return user_id
    if settings.auth_dev_fallback:
        demo = await session.scalar(select(User.id).where(User.email == settings.demo_user_email))
        if demo is None:
            raise Unauthorized("Dev fallback is on but the demo user is missing: run `uv run python -m scripts.seed_data`")
        return demo
    raise Unauthorized("Missing bearer token")


CurrentUserId = Annotated[uuid.UUID, Depends(get_current_user_id)]


async def get_current_household_id(session: SessionDep, user_id: CurrentUserId) -> uuid.UUID:
    """UC10: storage and stock are scoped by the caller's household, shared by all its members."""
    user = await session.get(User, user_id)  # already in the session's identity map after the token check
    if user is None:
        raise Unauthorized("User no longer exists")
    return user.household_id


CurrentHouseholdId = Annotated[uuid.UUID, Depends(get_current_household_id)]
