import asyncio
import logging
import uuid
from dataclasses import asdict
from typing import Annotated

from fastapi import (
    APIRouter,
    BackgroundTasks,
    Cookie,
    Header,
    Request,
    Response,
    status,
)
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import events
from app.core.config import settings
from app.core.db import SessionLocal
from app.core.deps import (
    REFRESH_COOKIE,
    SESSION_COOKIE,
    CurrentHouseholdId,
    CurrentUserId,
    SessionDep,
)
from app.core.rate_limit import Limit
from app.modules.identity.application import sessions, use_cases
from app.modules.identity.domain.entities import Household, UserAccount
from app.modules.identity.infrastructure import google, mail
from app.modules.identity.infrastructure.account_data import SqlAccountData
from app.modules.identity.infrastructure.repository import (
    SqlHouseholdRepository,
    SqlUserRepository,
)
from app.modules.identity.infrastructure.sessions import SqlSessionRepository
from app.modules.identity.interfaces.schemas import (
    AccountDeletion,
    AuthOptions,
    AuthResponse,
    ForgotPasswordRequest,
    GoogleLoginRequest,
    HouseholdRead,
    HouseholdUpdate,
    JoinRequest,
    KitchenProfile,
    KitchenProfileUpdate,
    LoginRequest,
    RegisterRequest,
    ResetPasswordRequest,
    UserRead,
    UserUpdate,
)

# Identity -> inventory is the only direction: inventory never imports identity, so there is no import cycle
from app.modules.inventory.infrastructure.repository import SqlStorageRepository
from app.modules.recognition.infrastructure.storage import get_storage

log = logging.getLogger(__name__)

# Keyed by email / user, not IP: behind the reverse proxy every request comes from the proxy's address
LOGINS = Limit(10, 15 * 60, "Too many sign-in attempts for this email; wait 15 minutes")
# 5 codes with 5 tries each an hour: 25 guesses among a million. Also what one mailbox can be sent
RESET_MAILS = Limit(5, 60 * 60, "Too many reset codes for this email; wait an hour")
JOINS = Limit(10, 60 * 60, "Too many invite codes tried; wait an hour")
# Keyed by client IP: uvicorn takes it from X-Forwarded-For only when the proxy's address is in FORWARDED_ALLOW_IPS
REGISTRATIONS = Limit(settings.register_hourly_limit, 60 * 60, "Too many new accounts from this network; wait an hour")

auth_router = APIRouter(prefix="/auth", tags=["auth"])
users_router = APIRouter(prefix="/users", tags=["users"])
households_router = APIRouter(prefix="/households", tags=["households"])


def _repos(session: AsyncSession) -> tuple[SqlUserRepository, SqlHouseholdRepository, SqlStorageRepository]:
    return SqlUserRepository(session), SqlHouseholdRepository(session), SqlStorageRepository(session)


def _user(user: UserAccount) -> UserRead:
    return UserRead(
        **{k: v for k, v in asdict(user).items() if k not in ("password_hash", "google_sub", "kitchen_profile")},
        has_password=user.password_hash is not None,
        google_linked=user.google_sub is not None,
    )


def _household(h: Household) -> HouseholdRead:
    return HouseholdRead.model_validate(asdict(h))


RefreshToken = Annotated[str | None, Cookie(alias=REFRESH_COOKIE, include_in_schema=False)]
_AUTH_PATH = "/api/v1/auth"


def _set_cookies(response: Response, tokens: sessions.Tokens) -> None:
    """The two cookies the web app stays signed in with: httpOnly (no script reads them), Secure in production (HTTPS
    only), SameSite=Lax (not sent on cross-site writes). Both are kept as long as the refresh token: an expired JWT
    must arrive and get its 401, a missing one would pass for a visitor who never signed in."""
    for name, value, path in ((SESSION_COOKIE, tokens.access, "/"), (REFRESH_COOKIE, tokens.refresh, _AUTH_PATH)):
        if value is not None:
            response.set_cookie(
                name, value, max_age=settings.refresh_expire_days * 86400, httponly=True,
                secure=settings.env == "production", samesite="lax", path=path,
            )  # fmt: skip


def _signed_out(response: Response) -> None:
    for name, path in ((SESSION_COOKIE, "/"), (REFRESH_COOKIE, _AUTH_PATH)):
        response.delete_cookie(name, httponly=True, secure=settings.env == "production", samesite="lax", path=path)


async def _sign_in(session: AsyncSession, response: Response, user: UserAccount) -> AuthResponse:
    tokens = await sessions.start_session(SqlSessionRepository(session), user.id)
    _set_cookies(response, tokens)
    return AuthResponse(access_token=tokens.access, user=_user(user))


@auth_router.post("/register", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
async def register(body: RegisterRequest, request: Request, response: Response, session: SessionDep) -> AuthResponse:
    """Create an account with its own household (default Refrigerator and Pantry), and sign in.
    At most REGISTER_HOURLY_LIMIT new accounts per client IP an hour."""
    REGISTRATIONS.hit(request.client.host if request.client else "unknown")
    users, households, storage = _repos(session)
    user = await use_cases.register(users, households, storage.create_default, body.full_name, body.email, body.password)
    return await _sign_in(session, response, user)


@auth_router.post("/login", response_model=AuthResponse)
async def login(body: LoginRequest, response: Response, session: SessionDep) -> AuthResponse:
    """Exchange email and password for a JWT. At most 10 attempts per email in 15 minutes."""
    LOGINS.hit(body.email.lower())
    user = await use_cases.login(SqlUserRepository(session), body.email, body.password)
    return await _sign_in(session, response, user)


@auth_router.post("/google", response_model=AuthResponse)
async def google_login(body: GoogleLoginRequest, response: Response, session: SessionDep) -> AuthResponse:
    """Sign in with Google: verify the ID token, link it to the account with the same verified email or create one."""
    identity = await asyncio.to_thread(google.verify_token, body.id_token)
    users, households, storage = _repos(session)
    user = await use_cases.google_login(users, households, SqlSessionRepository(session), storage.create_default, identity)
    return await _sign_in(session, response, user)


@auth_router.post("/refresh", status_code=status.HTTP_204_NO_CONTENT)
async def refresh(response: Response, session: SessionDep, token: RefreshToken = None) -> None:
    """Renew the access cookie with the refresh cookie, which is swapped for a new one. 401: sign in again."""
    _set_cookies(response, await sessions.refresh_session(SqlSessionRepository(session), token))


@auth_router.get("/options", response_model=AuthOptions)
async def options() -> AuthOptions:
    """What the sign-in screen can offer on this server."""
    return AuthOptions(password_reset=mail.available())


async def _mail_reset_code(email: str, language: str) -> None:
    try:
        async with SessionLocal() as session:
            code = await sessions.new_reset_code(SqlUserRepository(session), SqlSessionRepository(session), email)
        if code:
            await asyncio.to_thread(mail.send_reset_code, email, code, language)
    except Exception:
        log.exception("Could not send a password reset code")


@auth_router.post("/forgot-password", status_code=status.HTTP_204_NO_CONTENT)
async def forgot_password(
    body: ForgotPasswordRequest, background: BackgroundTasks, accept_language: Annotated[str, Header(include_in_schema=False)] = ""
) -> None:
    """Mail a 6-digit code that works for 15 minutes. The answer is the same, and as fast, whether or not the email has
    an account: the rest happens after it. At most 5 codes per email an hour."""
    email = body.email.lower()
    RESET_MAILS.hit(email)
    background.add_task(_mail_reset_code, email, "vi" if accept_language.lower().startswith("vi") else "en")


@auth_router.post("/reset-password", response_model=AuthResponse)
async def reset_password(body: ResetPasswordRequest, response: Response, session: SessionDep) -> AuthResponse:
    """Set a new password with the mailed code and sign in; every other device is signed out. 5 wrong codes cancel it."""
    user = await sessions.reset_password(
        SqlUserRepository(session), SqlSessionRepository(session), body.email, body.code, body.password
    )
    return await _sign_in(session, response, user)


@auth_router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(response: Response, session: SessionDep, token: RefreshToken = None) -> None:
    """Sign the browser out: its session is deleted, so a copy of the refresh token is worth nothing, and the cookies are
    cleared (a script cannot do it, they are httpOnly)."""
    await sessions.end_session(SqlSessionRepository(session), token)
    _signed_out(response)


@users_router.get("/me", response_model=UserRead)
async def read_me(session: SessionDep, user_id: CurrentUserId) -> UserRead:
    """The signed-in user (the demo user under the dev fallback)."""
    return _user(await use_cases.get_me(SqlUserRepository(session), user_id))


@users_router.patch("/me", response_model=UserRead)
async def update_me(body: UserUpdate, session: SessionDep, user_id: CurrentUserId) -> UserRead:
    """Change the display name, the UC14 consent to keep corrected crops for retraining, or the reminder settings."""
    changes = body.model_dump(exclude_unset=True, exclude_none=True)
    return _user(await use_cases.update_me(SqlUserRepository(session), user_id, changes))


async def _drop_photos(urls: list[str]) -> None:
    """After the account is gone. One failure must not keep the rest: it is logged, to be deleted by hand."""
    store = get_storage()
    for url in urls:
        try:
            await store.delete(url)
        except Exception:
            log.exception("Could not delete a photo of a deleted account: %s", url)


# POST, not DELETE: it carries a body, which some proxies drop from a DELETE
@users_router.post("/me/delete", status_code=status.HTTP_204_NO_CONTENT)
async def delete_me(
    body: AccountDeletion, response: Response, background: BackgroundTasks, session: SessionDep, user_id: CurrentUserId
) -> None:
    """Delete the account, its data and its photos for good. Food in a shared kitchen stays with the people left."""
    users, households, _ = _repos(session)
    left, photos = await use_cases.delete_account(
        users, households, SqlAccountData(session), user_id, body.email, settings.demo_user_email
    )
    background.add_task(_drop_photos, photos)
    events.publish(left.id, user_id, "household", "left")
    _signed_out(response)


@users_router.get("/me/kitchen-profile", response_model=KitchenProfile)
async def read_kitchen_profile(session: SessionDep, user_id: CurrentUserId) -> KitchenProfile:
    """Kitchen tools, diet and tastes used by the recipe advisor."""
    user = await use_cases.get_me(SqlUserRepository(session), user_id)
    return KitchenProfile.model_validate(user.kitchen_profile)


@users_router.patch("/me/kitchen-profile", response_model=KitchenProfile)
async def update_kitchen_profile(body: KitchenProfileUpdate, session: SessionDep, user_id: CurrentUserId) -> KitchenProfile:
    """Change only the fields sent."""
    profile = await use_cases.update_kitchen_profile(SqlUserRepository(session), user_id, body.model_dump(exclude_unset=True))
    return KitchenProfile.model_validate(profile)


@households_router.get("/me/events", response_class=StreamingResponse, responses={200: {"content": {"text/event-stream": {}}}})
async def household_events(household_id: CurrentHouseholdId) -> StreamingResponse:
    """Live changes of the kitchen (server-sent events): one `data:` JSON line {area, action, name, count, by} each time
    a member adds, scans, uses or throws away food or edits the shared cart. The app reloads that part and, when
    someone else did it, says so. Reconnect after joining or leaving a kitchen."""
    return StreamingResponse(events.stream(household_id), media_type="text/event-stream", headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


@households_router.get("/me", response_model=HouseholdRead)
async def read_household(session: SessionDep, user_id: CurrentUserId) -> HouseholdRead:
    """The caller's household, its invite code and members (UC10)."""
    users, households, _ = _repos(session)
    return _household(await use_cases.get_household(users, households, user_id))


@households_router.patch("/me", response_model=HouseholdRead)
async def rename_household(body: HouseholdUpdate, session: SessionDep, user_id: CurrentUserId) -> HouseholdRead:
    """Owner only."""
    users, households, _ = _repos(session)
    return _household(await use_cases.rename_household(users, households, user_id, body.name))


@households_router.post("/me/invite-code", response_model=HouseholdRead)
async def regenerate_invite_code(session: SessionDep, user_id: CurrentUserId) -> HouseholdRead:
    """Owner only: issue a new invite code; the old one stops working."""
    users, households, _ = _repos(session)
    return _household(await use_cases.regenerate_invite_code(users, households, user_id))


@households_router.post("/join", response_model=HouseholdRead)
async def join_household(body: JoinRequest, session: SessionDep, user_id: CurrentUserId) -> HouseholdRead:
    """Join a household by invite code. If you were alone, your stock comes with you. At most 10 codes an hour."""
    JOINS.hit(str(user_id))
    users, households, storage = _repos(session)
    home = await use_cases.join_household(users, households, storage.move_stock, user_id, body.code)
    events.publish(home.id, user_id, "household", "joined")
    return _household(home)


@households_router.post("/me/leave", response_model=HouseholdRead)
async def leave_household(session: SessionDep, user_id: CurrentUserId) -> HouseholdRead:
    """Leave for a new, empty household of your own. The stock stays with the members left behind."""
    users, households, storage = _repos(session)
    old = await use_cases.get_household(users, households, user_id)
    home = await use_cases.leave_household(users, households, storage.create_default, user_id)
    events.publish(old.id, user_id, "household", "left")
    return _household(home)


@households_router.delete("/me/members/{member_id}", response_model=HouseholdRead)
async def remove_member(member_id: uuid.UUID, session: SessionDep, user_id: CurrentUserId) -> HouseholdRead:
    """Owner only: move a member out into a household of their own."""
    users, households, storage = _repos(session)
    home = await use_cases.remove_member(users, households, storage.create_default, user_id, member_id)
    events.publish(home.id, user_id, "household", "removed")
    return _household(home)
