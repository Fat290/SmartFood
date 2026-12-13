import uuid
from collections.abc import Awaitable, Callable
from typing import Any

from app.core.exceptions import (
    Conflict,
    Forbidden,
    InvalidInput,
    NotFound,
    Unauthorized,
)
from app.core.security import hash_password, verify_password
from app.modules.identity.domain.body import BodyProfile
from app.modules.identity.domain.entities import (
    GoogleIdentity,
    Household,
    UserAccount,
    default_household_name,
    normalize_code,
)
from app.modules.identity.domain.repositories import (
    AccountData,
    HouseholdRepository,
    UserRepository,
)
from app.modules.identity.domain.sessions import SessionRepository

# Ports to the inventory context (same transaction, no commit):
# give a new household its default fridge and pantry
StorageInitializer = Callable[[uuid.UUID], Awaitable[None]]
# move every entry of one household into the matching zones of another, then drop the first one's storage
StockMover = Callable[[uuid.UUID, uuid.UUID], Awaitable[None]]


async def _new_account(
    users: UserRepository,
    households: HouseholdRepository,
    init_storage: StorageInitializer,
    full_name: str,
    email: str,
    password_hash: str | None,
    google_sub: str | None = None,
) -> UserAccount:
    """Every account starts as the owner of its own household with the default storage."""
    household_id = await households.create(default_household_name(full_name))
    user = await users.add(full_name, email, password_hash, household_id, google_sub)
    await init_storage(household_id)
    return user


async def register(
    users: UserRepository, households: HouseholdRepository, init_storage: StorageInitializer, full_name: str, email: str, password: str
) -> UserAccount:
    email = email.lower()
    if await users.get_by_email(email):
        raise Conflict("An account with this email already exists")
    user = await _new_account(users, households, init_storage, full_name, email, hash_password(password))
    await users.commit()
    return user


async def login(users: UserRepository, email: str, password: str) -> UserAccount:
    user = await users.get_by_email(email.lower())
    # One message for every case (unknown email, Google-only account, wrong password): it does not tell which emails exist
    if user is None or user.password_hash is None or not verify_password(password, user.password_hash):
        raise Unauthorized("Wrong email or password")
    return user


async def google_login(
    users: UserRepository,
    households: HouseholdRepository,
    sessions: SessionRepository,
    init_storage: StorageInitializer,
    google: GoogleIdentity,
) -> UserAccount:
    """Sign in with a verified Google identity. An existing account with the same (Google-verified) email is linked
    to it and loses its unverified password and open sessions; otherwise a new account without a password is created."""
    user = await users.get_by_google_sub(google.sub)
    if user is None:
        user = await users.get_by_email(google.email)
        if user is not None:
            if user.google_sub is not None:
                raise Conflict("This email is linked to another Google account")
            # Registration never verified the email, Google just did: a password set by whoever registered first
            # could belong to someone else (pre-account takeover), so it stops working,
            # and so does every device signed in with it
            await users.update(user.id, {"google_sub": google.sub, "password_hash": None})
            await sessions.delete_all(user.id)
        else:
            user = await _new_account(users, households, init_storage, google.name, google.email, None, google.sub)
        await users.commit()
        user = await get_me(users, user.id)  # re-read: the link above changed the row
    return user


async def get_me(users: UserRepository, user_id: uuid.UUID) -> UserAccount:
    user = await users.get(user_id)
    if user is None:
        raise NotFound("User not found")
    return user


async def update_me(users: UserRepository, user_id: uuid.UUID, changes: dict[str, Any]) -> UserAccount:
    """Name and privacy settings (UC14 consent). Only the fields sent change."""
    if changes:
        await users.update(user_id, changes)
        await users.commit()
    return await get_me(users, user_id)


async def update_kitchen_profile(users: UserRepository, user_id: uuid.UUID, changes: dict[str, Any]) -> dict[str, Any]:
    """Merge the given keys into the stored profile; keys not sent stay as they are."""
    user = await get_me(users, user_id)
    profile = {**user.kitchen_profile, **changes}
    await users.update(user_id, {"kitchen_profile": profile})
    await users.commit()
    return profile


async def set_avatar(users: UserRepository, user_id: uuid.UUID, url: str | None) -> str | None:
    """Returns the photo it replaces, to delete from the store."""
    old = (await get_me(users, user_id)).avatar_url
    await users.update(user_id, {"avatar_url": url})
    await users.commit()
    return old


async def set_body(users: UserRepository, user_id: uuid.UUID, body: BodyProfile) -> None:
    await users.set_body(user_id, body)
    await users.commit()


# Households (UC10) ------------------------------------------------------------------------------------------------


async def get_household(users: UserRepository, households: HouseholdRepository, user_id: uuid.UUID) -> Household:
    me = await get_me(users, user_id)
    household = await households.get(me.household_id)
    if household is None:
        raise NotFound("Household not found")
    return household


async def _owner(users: UserRepository, user_id: uuid.UUID) -> UserAccount:
    me = await get_me(users, user_id)
    if me.household_role != "owner":
        raise Forbidden("Only the household owner can do this")
    return me


async def rename_household(users: UserRepository, households: HouseholdRepository, user_id: uuid.UUID, name: str) -> Household:
    me = await _owner(users, user_id)
    await households.rename(me.household_id, name)
    await users.commit()
    return await get_household(users, households, user_id)


async def regenerate_invite_code(users: UserRepository, households: HouseholdRepository, user_id: uuid.UUID) -> Household:
    """The old code stops working, e.g. after it was shared too widely."""
    me = await _owner(users, user_id)
    await households.regenerate_code(me.household_id)
    await users.commit()
    return await get_household(users, households, user_id)


async def _detach(
    households: HouseholdRepository, init_storage: StorageInitializer, member: UserAccount, household: Household
) -> None:
    """Move a member out into a new household of their own. Stock stays with the household it was in; when the owner
    is moved (removed by hand), the longest-standing remaining member becomes the owner."""
    others = [m for m in household.members if m.id != member.id]
    if not others:
        raise InvalidInput("You are the only member of this household")
    new_id = await households.create(default_household_name(member.full_name))
    await init_storage(new_id)
    await households.set_member(member.id, new_id, "owner")
    if member.household_role == "owner":
        await households.set_member(others[0].id, household.id, "owner")


async def delete_account(
    users: UserRepository, households: HouseholdRepository, data: AccountData, user_id: uuid.UUID, email: str, demo_email: str
) -> tuple[Household, list[str]]:
    """Delete the account for good, confirmed by its own email typed again (a Google-only account has no password).
    Alone in the kitchen: the kitchen goes too. With others: its food stays and the longest-standing member takes over
    from an owner (user decisions 2026-12-11). Returns the kitchen they left and their photos, to delete once this is
    committed."""
    me = await get_me(users, user_id)
    if email.strip().lower() != me.email:
        raise InvalidInput("This is not the email of your account")
    if me.email == demo_email:
        raise Forbidden("The demo account is shared by everyone who tries the app and cannot be deleted")
    await data.lock(me.household_id)
    household = await get_household(users, households, user_id)
    others = [m for m in household.members if m.id != user_id]
    if others and not any(m.role == "owner" for m in others):
        await households.set_member(others[0].id, household.id, "owner")
    photos = await data.photos(user_id)
    await data.hand_over(user_id)
    await data.delete_user(user_id)
    if not others:
        await households.delete(household.id)
    await users.commit()
    return household, photos


async def join_household(
    users: UserRepository, households: HouseholdRepository, move_stock: StockMover, user_id: uuid.UUID, code: str
) -> Household:
    """Join another household by its invite code. Only someone alone in their own kitchen may (user rule 2026-11-27):
    a member leaves first, an owner with members cannot. Their stock moves with them (into the same zones) and the
    empty household is deleted."""
    me = await get_me(users, user_id)
    target = await households.find_by_code(normalize_code(code))
    if target is None:
        raise NotFound("No household has this invite code")
    if target == me.household_id:
        raise Conflict("You are already in this household")
    old = await get_household(users, households, user_id)
    if me.household_role != "owner":
        raise Conflict("Leave the kitchen you are in before joining another")
    if any(m.id != me.id for m in old.members):
        raise Conflict("Your kitchen has members, so you cannot join another")
    await households.set_member(me.id, target, "member")
    await move_stock(old.id, target)
    await households.delete(old.id)
    await users.commit()
    return await get_household(users, households, user_id)


async def leave_household(
    users: UserRepository, households: HouseholdRepository, init_storage: StorageInitializer, user_id: uuid.UUID
) -> Household:
    me = await get_me(users, user_id)
    household = await get_household(users, households, user_id)
    if me.household_role == "owner" and len(household.members) > 1:
        raise Conflict("Remove the other members before you leave your kitchen")  # user rule 2026-11-27
    await _detach(households, init_storage, me, household)
    await users.commit()
    return await get_household(users, households, user_id)


async def remove_member(
    users: UserRepository, households: HouseholdRepository, init_storage: StorageInitializer, user_id: uuid.UUID, member_id: uuid.UUID
) -> Household:
    """The owner removes someone (e.g. a leaked invite code); they get a household of their own."""
    await _owner(users, user_id)
    if member_id == user_id:
        raise InvalidInput("Use leave to remove yourself")
    household = await get_household(users, households, user_id)
    member = await users.get(member_id)
    if member is None or member.household_id != household.id:
        raise NotFound("This person is not in your household")
    await _detach(households, init_storage, member, household)
    await users.commit()
    return await get_household(users, households, user_id)
