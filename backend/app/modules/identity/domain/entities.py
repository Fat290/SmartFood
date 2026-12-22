import secrets
import uuid
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Literal, get_args

# Kitchen tools the recipe wizard knows (same ids as the Recipe Wizard in the frontend)
Equipment = Literal["pan", "airfryer", "microwave", "steamer", "ricecooker", "hob", "oven"]
EQUIPMENT: tuple[str, ...] = get_args(Equipment)

HouseholdRole = Literal["owner", "member"]
Provider = Literal["password", "google"]
AuthMethod = Literal["password", "sso"]  # how a session signed in: the password, or an identity provider (idp)


def method_of(provider: Provider) -> AuthMethod:
    return "password" if provider == "password" else "sso"

# No 0/O, 1/I/L: the code is read aloud or typed from another phone. 31^6 ~ 890 million codes
_CODE_ALPHABET = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"
CODE_LENGTH = 6


def new_invite_code() -> str:
    return "".join(secrets.choice(_CODE_ALPHABET) for _ in range(CODE_LENGTH))


def normalize_code(code: str) -> str:
    return code.strip().upper().replace(" ", "").replace("-", "")


def default_household_name(full_name: str) -> str:
    return f"{full_name[:70]}'s kitchen"


# The kitchen's, not one member's (user decision 2026-12-22): kept on the household, shown in every member's profile
KITCHEN_KEYS = ("equipment", "household_size")


@dataclass(frozen=True)
class UserAccount:
    id: uuid.UUID
    full_name: str
    email: str  # the contact address, also the subject of its password; never changed
    household_id: uuid.UUID
    household_role: HouseholdRole
    kitchen_profile: dict[str, Any]
    consent_store_crops: bool
    created_at: datetime
    reminder_days_before: int = 2
    reminder_hour: int = 8
    avatar_url: str | None = None
    onboarded: bool = True


@dataclass(frozen=True)
class Member:
    id: uuid.UUID
    full_name: str
    email: str
    role: HouseholdRole
    joined_at: datetime  # account creation; members are listed oldest first
    avatar_url: str | None = None


@dataclass(frozen=True)
class Household:
    id: uuid.UUID
    name: str
    invite_code: str
    members: list[Member]


@dataclass(frozen=True)
class GoogleIdentity:
    """A verified Google ID token: only issued when Google says the email is verified."""

    sub: str
    email: str
    name: str


@dataclass(frozen=True)
class Identity:
    """One way to sign in to an account (user decision 2026-12-16): the account is its id, never an email. A password
    is found by the account's email, Google by its stable `sub`; each has its own email, verified or not."""

    id: uuid.UUID
    user_id: uuid.UUID
    provider: Provider
    subject: str
    email: str
    email_verified: bool
    password_hash: str | None
    created_at: datetime
