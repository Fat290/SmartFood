import asyncio
import logging
import uuid
from dataclasses import asdict

from fastapi import APIRouter, BackgroundTasks, Request, Response, status
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import events
from app.core.config import settings
from app.core.deps import SESSION_COOKIE, CurrentHouseholdId, CurrentUserId, SessionDep
from app.core.rate_limit import Limit
from app.modules.identity.application import use_cases
from app.modules.identity.domain.entities import Household, UserAccount
from app.modules.identity.infrastructure import google
from app.modules.identity.infrastructure.account_data import SqlAccountData
from app.modules.identity.infrastructure.repository import (
    SqlHouseholdRepository,
    SqlUserRepository,
)
from app.modules.identity.interfaces.schemas import (
    AccountDeletion,
    AuthResponse,
    GoogleLoginRequest,
    HouseholdRead,
    HouseholdUpdate,
    JoinRequest,
    KitchenProfile,
    KitchenProfileUpdate,
    LoginRequest,
    RegisterRequest,
    UserRead,
    UserUpdate,
)

# Identity -> inventory is the only direction: inventory never imports identity, so there is no import cycle
from app.modules.inventory.infrastructure.repository import SqlStorageRepository
from app.modules.recognition.infrastructure.storage import get_storage

log = logging.getLogger(__name__)

# Keyed by email / user, not IP: behind the reverse proxy every request comes from the proxy's address
LOGINS = Limit(10, 15 * 60, "Too many sign-in attempts for this email; wait 15 minutes")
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


def _signed_in(response: Response, token: str) -> None:
    """The session cookie the web app signs in with: httpOnly (no script reads it), Secure in production (HTTPS
    only), SameSite=Lax (not sent on cross-site writes), as long-lived as the JWT inside it."""
    response.set_cookie(
        SESSION_COOKIE, token, max_age=settings.jwt_expire_minutes * 60, httponly=True,
        secure=settings.env == "production", samesite="lax", path="/",
    )  # fmt: skip


def _signed_out(response: Response) -> None:
    response.delete_cookie(SESSION_COOKIE, httponly=True, secure=settings.env == "production", samesite="lax", path="/")


@auth_router.post("/register", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
async def register(body: RegisterRequest, request: Request, response: Response, session: SessionDep) -> AuthResponse:
    """Create an account with its own household (default Refrigerator and Pantry), and sign in.
    At most REGISTER_HOURLY_LIMIT new accounts per client IP an hour."""
    REGISTRATIONS.hit(request.client.host if request.client else "unknown")
    users, households, storage = _repos(session)
    user, token = await use_cases.register(users, households, storage.create_default, body.full_name, body.email, body.password)
    _signed_in(response, token)
    return AuthResponse(access_token=token, user=_user(user))


@auth_router.post("/login", response_model=AuthResponse)
async def login(body: LoginRequest, response: Response, session: SessionDep) -> AuthResponse:
    """Exchange email and password for a JWT. At most 10 attempts per email in 15 minutes."""
    LOGINS.hit(body.email.lower())
    user, token = await use_cases.login(SqlUserRepository(session), body.email, body.password)
    _signed_in(response, token)
    return AuthResponse(access_token=token, user=_user(user))


@auth_router.post("/google", response_model=AuthResponse)
async def google_login(body: GoogleLoginRequest, response: Response, session: SessionDep) -> AuthResponse:
    """Sign in with Google: verify the ID token, link it to the account with the same verified email or create one."""
    identity = await asyncio.to_thread(google.verify_token, body.id_token)
    users, households, storage = _repos(session)
    user, token = await use_cases.google_login(users, households, storage.create_default, identity)
    _signed_in(response, token)
    return AuthResponse(access_token=token, user=_user(user))


@auth_router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(response: Response) -> None:
    """Sign the browser out: the session cookie is cleared (a script cannot do it, the cookie is httpOnly)."""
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
