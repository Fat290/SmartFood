import uuid
from datetime import date, datetime
from typing import Annotated

from pydantic import (
    AfterValidator,
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    StringConstraints,
)

from app.modules.identity.domain.body import Activity, Sex
from app.modules.identity.domain.entities import (
    CODE_LENGTH,
    AuthMethod,
    Equipment,
    HouseholdRole,
    Provider,
)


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


Code = Annotated[str, Field(pattern=r"^[0-9]{6}$", description="The 6 digits mailed to the main email (/auth/confirm-code)")]


class RemoveMethodRequest(BaseModel):
    code: Code


class LinkGoogleRequest(GoogleLoginRequest):
    code: Code


class LoginRequest(BaseModel):
    email: Email = Field(..., description="Login email")
    # Only a cap, not the sign-up rules: an account made before them must still sign in
    password: str = Field(..., min_length=1, max_length=128, description="Account password")


class VerifyEmailRequest(BaseModel):
    email: Email = Field(..., description="The email the code was mailed to")
    code: str = Field(..., pattern=r"^[0-9]{6}$", description="The 6 digits from the mail")


class AddPasswordRequest(BaseModel):
    email: Email = Field(..., description="The email to sign in with; may differ from the account's own")
    password: NewPassword = Field(..., description="8-64 characters, no space at the start or end")


class ForgotPasswordRequest(BaseModel):
    email: Email = Field(..., description="Login email of the account")


class ResetPasswordRequest(BaseModel):
    email: Email = Field(..., description="Login email of the account")
    code: str = Field(..., pattern=r"^[0-9]{6}$", description="The 6 digits from the mail")
    password: NewPassword = Field(..., description="The new password: 8-64 characters, no space at the start or end")


class ChangePasswordRequest(BaseModel):
    code: Code
    new_password: NewPassword = Field(..., description="8-64 characters, no space at the start or end")


class DeviceRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID = Field(..., description="Session id, to sign this device out")
    browser: str | None = Field(..., description="e.g. Chrome; null: unknown")
    system: str | None = Field(..., description="e.g. Windows, iPhone; null: unknown")
    last_used_at: datetime = Field(..., description="Last time it renewed its sign-in, up to 15 minutes behind")
    created_at: datetime = Field(..., description="When it signed in")
    auth_method: AuthMethod = Field(..., description="How it signed in: password, or sso (an identity provider)")
    idp: str | None = Field(..., description="The identity provider of an sso sign-in: google")
    current: bool = Field(False, description="The device asking")


class AuthOptions(BaseModel):
    password_reset: bool = Field(..., description="The server can mail a reset code, so the app may offer Forgot password")


class SignInMethodRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    provider: Provider = Field(..., description="password or google")
    email: str = Field(..., description="The email of this way in; a linked Google account may have its own")
    email_verified: bool = Field(..., description="The email was proved by a mailed code or by Google")
    created_at: datetime = Field(..., description="When it was added")


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID = Field(..., description="User id")
    full_name: str = Field(..., description="Display name")
    email: str = Field(..., description="Login email")
    avatar_url: str | None = Field(..., description="Profile picture, square; null: show the initials")
    consent_store_crops: bool = Field(..., description="UC14: user allows keeping corrected crops for retraining")
    household_id: uuid.UUID = Field(..., description="The household whose kitchen this user sees (UC10)")
    household_role: HouseholdRole = Field(..., description="owner or member")
    has_password: bool = Field(..., description="False for an account that only signs in with Google")
    google_linked: bool = Field(..., description="Signs in with Google")
    methods: list[SignInMethodRead] = Field(..., description="Every way to sign in, the oldest first")
    demo: bool = Field(..., description="The shared demo account: its ways in, password and data cannot be changed")
    created_at: datetime = Field(..., description="Account creation time")
    reminder_days_before: int = Field(..., description="Remind this many days before a best-before date (1-3)")
    reminder_hour: int = Field(..., description="Reminders are raised from this hour of the day, local time (0-23)")
    onboarded: bool = Field(..., description="The first-run profile questions were finished or put off; false: show them")


class UserUpdate(BaseModel):
    """Partial update: only the fields sent are changed."""

    model_config = ConfigDict(extra="forbid")

    full_name: FullName | None = Field(None, description="Display name, 2-60 characters")
    consent_store_crops: bool | None = Field(None, description="UC14: keep corrected crops for retraining")
    reminder_days_before: int | None = Field(None, ge=1, le=3, description="Remind this many days before a best-before date")
    reminder_hour: int | None = Field(None, ge=0, le=23, description="Raise reminders from this hour of the day, local time")
    onboarded: bool | None = Field(None, description="true once the first-run profile questions were finished or put off")


def _past_year(v: int | None) -> int | None:
    if v is not None and v > date.today().year:
        raise ValueError("the birth year is in the future")
    return v


class BodyProfileIn(BaseModel):
    """Replaces what was stored: a figure left out is forgotten."""

    model_config = ConfigDict(extra="forbid")

    height_cm: int | None = Field(None, ge=100, le=250, description="Height, cm")
    weight_kg: float | None = Field(None, ge=30, le=300, description="Weight, kg")
    birth_year: Annotated[int | None, AfterValidator(_past_year)] = Field(None, ge=1900, description="Year of birth")
    sex: Sex | None = Field(None, description="The formula differs between the two")
    activity: Activity | None = Field(None, description="How active most days are")


class KcalSuggestionRead(BaseModel):
    lose: int | None = Field(..., description="kcal/day for a light loss; null when already underweight")
    keep: int = Field(..., description="kcal/day to stay at this weight")
    gain: int = Field(..., description="kcal/day for a light gain")


class BodyProfileRead(BodyProfileIn):
    kcal: KcalSuggestionRead | None = Field(..., description="An estimate; null while a figure is missing or under 18")


class UsageStats(BaseModel):
    used_up: int = Field(..., description="Foods this person finished by using them up")
    thrown_away: int = Field(..., description="Foods this person ended by throwing them away")


class AccountDeletion(BaseModel):
    code: Code


class MemberRead(BaseModel):
    id: uuid.UUID = Field(..., description="User id")
    full_name: str = Field(..., description="Display name")
    email: str = Field(..., description="Login email")
    avatar_url: str | None = Field(..., description="Profile picture, square; null: show the initials")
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

    equipment: list[Equipment] = Field(default_factory=list, description="The kitchen's tools, shared by its members")
    diet: list[str] = Field(default_factory=list, description="Diet rules, e.g. vegetarian, no pork")
    tastes: list[str] = Field(default_factory=list, description="Preferred meal styles, e.g. quick, soup")
    household_size: int = Field(2, ge=1, le=20, description="People the kitchen usually cooks for, shared by its members; the number of members until set")
    # Nutrition profile for the kitchen assistant (2026-11-21: no health conditions, those are medical data)
    allergies: list[str] = Field(default_factory=list, description="Food allergies or intolerances, e.g. shrimp, lactose")
    goals: list[str] = Field(default_factory=list, description="Eating goals, e.g. lose weight, more protein")
    # Meal log (2026-11-26): typed by the user, or taken over with a tap from the body-data suggestion (2026-12-13)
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
