import uuid
from collections.abc import Awaitable, Callable
from datetime import UTC, datetime
from typing import Any

from app.core.exceptions import (
    Conflict,
    Forbidden,
    InvalidInput,
    NotFound,
    Unauthorized,
)
from app.core.security import hash_password, verify_password
from app.modules.identity.application.sessions import (
    password_of,
    set_password,
    six_digits,
)
from app.modules.identity.domain.body import BodyProfile
from app.modules.identity.domain.entities import (
    GoogleIdentity,
    Household,
    Identity,
    Provider,
    UserAccount,
    default_household_name,
    method_of,
    normalize_code,
)
from app.modules.identity.domain.repositories import (
    AccountData,
    HouseholdRepository,
    IdentityRepository,
    UserRepository,
)
from app.modules.identity.domain.sessions import RESET_CODE_TTL, SessionRepository

# Ports to the inventory context (same transaction, no commit):
# give a new household its default fridge and pantry
StorageInitializer = Callable[[uuid.UUID], Awaitable[None]]
# move every entry of one household into the matching zones of another, then drop the first one's storage
StockMover = Callable[[uuid.UUID, uuid.UUID], Awaitable[None]]


class EmailNotVerified(Forbidden):
    """A right password whose email was never proved: a code went to it, the app asks for it."""

    code = "email_unverified"


async def _new_account(
    users: UserRepository, households: HouseholdRepository, init_storage: StorageInitializer, full_name: str, email: str
) -> UserAccount:
    """Every account starts as the owner of its own household with the default storage."""
    household_id = await households.create(default_household_name(full_name))
    user = await users.add(full_name, email, household_id)
    await init_storage(household_id)
    return user


async def start_signup(identities: IdentityRepository, email: str, full_name: str, password: str) -> str | None:
    """Keep the sign-up until the code mailed to the address comes back, and return that code. None: this email
    already signs in with a verified password (the caller mails a notice instead; it answers the same either way)."""
    known = await identities.find("password", email)
    if known and known.email_verified:
        return None
    code = six_digits()
    await identities.set_pending(email, full_name, hash_password(password), hash_password(code), datetime.now(UTC) + RESET_CODE_TTL)
    await identities.commit()
    return code


async def verify_email(
    users: UserRepository,
    households: HouseholdRepository,
    identities: IdentityRepository,
    sessions: SessionRepository,
    init_storage: StorageInitializer,
    email: str,
    code: str,
) -> UserAccount:
    """The mailed code proves the email. Of a sign-up: a new account, or a password for the account that already has
    this email (Google only, or a password never verified, whose devices are signed out). Of a sign-in with a password
    made before codes were sent: that password is now verified. One message for every failure."""
    email, now = email.lower(), datetime.now(UTC)
    pending = await identities.get_pending(email)
    if pending and pending.code.is_open(now) and verify_password(code, pending.code.code_hash):
        user = await users.get_by_email(email)
        if user is None:
            user = await _new_account(users, households, init_storage, pending.full_name, email)
        else:
            await sessions.delete_all(user.id, method="password")  # whoever knew an earlier, unproved password
        await set_password(identities, user, pending.password_hash)
        await identities.delete_pending(email)
        await users.commit()
        return user
    user = await users.get_by_email(email)
    mailed = await sessions.get_code(user.id) if user else None
    if user and mailed and mailed.purpose == "verify" and mailed.is_open(now) and verify_password(code, mailed.code_hash):
        known = await password_of(identities, user.id)
        if known:
            await identities.update(known.id, {"email_verified": True})
        await sessions.delete_code(user.id)
        await users.commit()
        return user
    if pending:
        await identities.count_pending_try(email)
    if user and mailed and mailed.purpose == "verify":
        await sessions.count_try(user.id)
    await users.commit()
    raise InvalidInput("Wrong or expired code")


async def login(identities: IdentityRepository, email: str, password: str) -> Identity:
    """The password identity this email and password open. The caller still checks `email_verified`."""
    known = await identities.find("password", email.lower())
    # One message for every case (unknown email, Google-only account, wrong password): it does not tell which emails exist
    if known is None or known.password_hash is None or not verify_password(password, known.password_hash):
        raise Unauthorized("Wrong email or password")
    return known


async def google_login(
    users: UserRepository,
    households: HouseholdRepository,
    identities: IdentityRepository,
    sessions: SessionRepository,
    init_storage: StorageInitializer,
    google: GoogleIdentity,
) -> tuple[UserAccount, bool]:
    """Sign in with a verified Google identity, found by its `sub`. A new one joins the account with the same email
    (Google verified it): a verified password stays, one never verified is removed with its devices. Otherwise a new
    account without a password. The flag: a password was removed (the caller mails a notice)."""
    known = await identities.find("google", google.sub)
    if known:
        return await get_me(users, known.user_id), False
    removed = False
    user = await users.get_by_email(google.email)
    if user is None:
        user = await _new_account(users, households, init_storage, google.name, google.email)
    else:
        mine = {i.provider: i for i in await identities.of_user(user.id)}
        if "google" in mine:
            raise Conflict("This email is linked to another Google account")
        password = mine.get("password")
        if password and not password.email_verified:
            # Never proved: it could have been set by someone else before the owner came (pre-account takeover)
            await identities.delete(password.id)
            await sessions.delete_all(user.id, method="password")
            removed = True
    await identities.add(user.id, "google", google.sub, google.email, True)
    await users.commit()
    return user, removed


async def link_google(identities: IdentityRepository, user: UserAccount, google: GoogleIdentity, demo_email: str) -> None:
    """Add Google as a way into this account, from Settings; its email may differ from the account's."""
    if user.email == demo_email:
        raise Forbidden("The demo account is shared by everyone who tries the app")
    known = await identities.find("google", google.sub)
    if known and known.user_id == user.id:
        return
    if known:
        raise Conflict("This Google account already signs in to another account")
    if any(i.provider == "google" for i in await identities.of_user(user.id)):
        raise Conflict("Remove the Google account linked now first")
    await identities.add(user.id, "google", google.sub, google.email, True)
    await identities.commit()


async def remove_method(
    identities: IdentityRepository,
    sessions: SessionRepository,
    user: UserAccount,
    provider: Provider,
    current: uuid.UUID | None,
    demo_email: str,
) -> None:
    """Stop one way of signing in; at least one stays. Devices signed in that way are signed out, but this one."""
    if user.email == demo_email:
        raise Forbidden("The demo account is shared by everyone who tries the app")
    mine = await identities.of_user(user.id)
    target = next((i for i in mine if i.provider == provider), None)
    if target is None:
        raise NotFound("This way of signing in is not linked")
    if len(mine) == 1:
        raise InvalidInput("Keep at least one way to sign in")
    await identities.delete(target.id)
    await sessions.delete_all(user.id, keep=current, method=method_of(provider))
    await identities.commit()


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
