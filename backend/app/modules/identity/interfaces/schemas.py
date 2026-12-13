import uuid
from datetime import datetime
from typing import Annotated

from pydantic import (
    AfterValidator,
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    StringConstraints,
)

from app.modules.identity.domain.entities import CODE_LENGTH, Equipment, HouseholdRole


def _no_outer_spaces(v: str) -> str:
    if v != v.strip():
        raise ValueError("the password cannot start or end with a space")
    return v


# Trimmed; 2-60 characters
FullName = Annotated[str, StringConstraints(strip_whitespace=True, min_length=2, max_length=60)]
Email = Annotated[EmailStr, Field(max_length=120)]
# 8-64 characters: long enough for a passphrase, short enough that hashing a huge string cannot tie up the CPU
NewPassword = Annotated[str, Field(min_length=8, max_length=64), AfterValidator(_no_outer_spaces)]


class RegisterRequest(BaseModel):
    full_name: FullName = Field(..., description="Display name, 2-60 characters")
    email: Email = Field(..., description="Login email, stored lower-case")
    password: NewPassword = Field(..., description="8-64 characters, no space at the start or end")


class GoogleLoginRequest(BaseModel):
    id_token: str = Field(..., min_length=20, description="The `credential` from Sign in with Google (an ID token)")


class LoginRequest(BaseModel):
    email: Email = Field(..., description="Login email")
    # Only a cap, not the sign-up rules: an account made before them must still sign in
    password: str = Field(..., min_length=1, max_length=128, description="Account password")


class ForgotPasswordRequest(BaseModel):
    email: Email = Field(..., description="Login email of the account")


class ResetPasswordRequest(BaseModel):
    email: Email = Field(..., description="Login email of the account")
    code: str = Field(..., pattern=r"^[0-9]{6}$", description="The 6 digits from the mail")
    password: NewPassword = Field(..., description="The new password: 8-64 characters, no space at the start or end")


class AuthOptions(BaseModel):
    password_reset: bool = Field(..., description="The server can mail a reset code, so the app may offer Forgot password")


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID = Field(..., description="User id")
    full_name: str = Field(..., description="Display name")
    email: str = Field(..., description="Login email")
    consent_store_crops: bool = Field(..., description="UC14: user allows keeping corrected crops for retraining")
    household_id: uuid.UUID = Field(..., description="The household whose kitchen this user sees (UC10)")
    household_role: HouseholdRole = Field(..., description="owner or member")
    has_password: bool = Field(..., description="False for an account that only signs in with Google")
    google_linked: bool = Field(..., description="Signs in with Google")
    created_at: datetime = Field(..., description="Account creation time")
    reminder_days_before: int = Field(..., description="Remind this many days before a best-before date (1-3)")
    reminder_hour: int = Field(..., description="Reminders are raised from this hour of the day, local time (0-23)")


class UserUpdate(BaseModel):
    """Partial update: only the fields sent are changed."""

    model_config = ConfigDict(extra="forbid")

    full_name: FullName | None = Field(None, description="Display name, 2-60 characters")
    consent_store_crops: bool | None = Field(None, description="UC14: keep corrected crops for retraining")
    reminder_days_before: int | None = Field(None, ge=1, le=3, description="Remind this many days before a best-before date")
    reminder_hour: int | None = Field(None, ge=0, le=23, description="Raise reminders from this hour of the day, local time")


class AccountDeletion(BaseModel):
    email: str = Field(..., min_length=3, max_length=320, description="The account's own email, typed again to confirm")


class MemberRead(BaseModel):
    id: uuid.UUID = Field(..., description="User id")
    full_name: str = Field(..., description="Display name")
    email: str = Field(..., description="Login email")
    role: HouseholdRole = Field(..., description="owner or member")
    joined_at: datetime = Field(..., description="Account creation time; members are listed oldest first")


class HouseholdRead(BaseModel):
    id: uuid.UUID = Field(..., description="Household id")
    name: str = Field(..., description="Display name of the kitchen")
    invite_code: str = Field(..., description="Give this to someone so they can join")
    members: list[MemberRead] = Field(..., description="Everyone sharing this kitchen")


class HouseholdUpdate(BaseModel):
    name: str = Field(..., min_length=1, max_length=80, description="New display name")


class JoinRequest(BaseModel):
    code: str = Field(..., min_length=CODE_LENGTH, max_length=CODE_LENGTH + 4, description="Invite code, case and dashes ignored")


class AuthResponse(BaseModel):
    access_token: str = Field(..., description="JWT for API clients (`Authorization: Bearer <token>`), valid for 15 minutes; the web app uses the httpOnly cookies set with it")
    token_type: str = Field("bearer", description="Always `bearer`")
    user: UserRead = Field(..., description="The signed-in user")


class KitchenProfile(BaseModel):
    """What the recipe advisor knows about the kitchen. Unknown stored keys are ignored on read."""

    model_config = ConfigDict(extra="ignore")

    equipment: list[Equipment] = Field(default_factory=list, description="Kitchen tools at home")
    diet: list[str] = Field(default_factory=list, description="Diet rules, e.g. vegetarian, no pork")
    tastes: list[str] = Field(default_factory=list, description="Preferred meal styles, e.g. quick, soup")
    household_size: int = Field(2, ge=1, le=20, description="People usually cooked for")
    # Nutrition profile for the kitchen assistant (2026-11-21: no health conditions, those are medical data)
    allergies: list[str] = Field(default_factory=list, description="Food allergies or intolerances, e.g. shrimp, lactose")
    goals: list[str] = Field(default_factory=list, description="Eating goals, e.g. lose weight, more protein")
    # Meal log (2026-11-26): typed by the user, never worked out from body data (no weight, height or age is stored)
    daily_kcal_target: int | None = Field(None, ge=800, le=6000, description="The user's own kcal/day target; null: none")


class KitchenProfileUpdate(BaseModel):
    """Partial update: only the fields sent are changed."""

    model_config = ConfigDict(extra="forbid")

    equipment: list[Equipment] | None = Field(None, description="Kitchen tools at home")
    diet: list[Annotated[str, Field(max_length=60)]] | None = Field(None, max_length=20, description="Diet rules")
    tastes: list[Annotated[str, Field(max_length=60)]] | None = Field(None, max_length=20, description="Preferred meal styles")
    household_size: int | None = Field(None, ge=1, le=20, description="People usually cooked for")
    allergies: list[Annotated[str, Field(max_length=60)]] | None = Field(None, max_length=20, description="Food allergies")
    goals: list[Annotated[str, Field(max_length=80)]] | None = Field(None, max_length=10, description="Eating goals")
    daily_kcal_target: int | None = Field(None, ge=800, le=6000, description="kcal/day target; null clears it")
