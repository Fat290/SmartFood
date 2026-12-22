import uuid
from datetime import datetime
from decimal import Decimal
from typing import Any

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Numeric,
    SmallInteger,
    String,
    UniqueConstraint,
    false,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base, UUIDPk, created_at, one_of
from app.modules.identity.domain.body import ACTIVITY_FACTORS, SEXES

HOUSEHOLD_ROLES = ("owner", "member")
PROVIDERS = ("password", "google")
AUTH_METHODS = ("password", "sso")
CODE_PURPOSES = ("reset", "verify", "confirm")


class Household(UUIDPk, Base):
    """UC10: the people who share one kitchen. Storage and stock belong to the household, not to one user."""

    __tablename__ = "households"

    name: Mapped[str] = mapped_column(String(80))
    invite_code: Mapped[str] = mapped_column(String(12), unique=True)
    # The kitchen's tools and the people it usually cooks for (user decision 2026-12-22: the kitchen's, not one
    # member's; KITCHEN_KEYS). Missing household_size: the number of members
    kitchen: Mapped[dict[str, Any]] = mapped_column(JSONB, server_default=text("'{}'::jsonb"))
    created_at: Mapped[datetime] = created_at()


class User(UUIDPk, Base):
    __tablename__ = "users"
    __table_args__ = (
        CheckConstraint(one_of("household_role", HOUSEHOLD_ROLES), name="household_role"),
        CheckConstraint("reminder_days_before BETWEEN 1 AND 3", name="reminder_days_before"),
        CheckConstraint("reminder_hour BETWEEN 0 AND 23", name="reminder_hour"),
    )

    full_name: Mapped[str] = mapped_column(String(120))
    email: Mapped[str] = mapped_column(String(320), unique=True)
    avatar_url: Mapped[str | None] = mapped_column(String(500))
    # Exactly one household per user (decided 2026-11-20); RESTRICT: a household is deleted only once it is empty
    household_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("households.id", ondelete="RESTRICT"), index=True)
    household_role: Mapped[str] = mapped_column(String(10), server_default=text("'owner'"))
    # Diet, tastes, allergies, goals, kcal target: read by the advisors (tools and household size: Household.kitchen)
    kitchen_profile: Mapped[dict[str, Any]] = mapped_column(JSONB, server_default=text("'{}'::jsonb"))
    # UC14: a user-corrected crop is kept for retraining only when this is true
    consent_store_crops: Mapped[bool] = mapped_column(server_default=false())
    # Reminders (2026-12-01): how many days before the best-before date, and from which hour of the day (local time)
    reminder_days_before: Mapped[int] = mapped_column(SmallInteger, server_default=text("2"))
    reminder_hour: Mapped[int] = mapped_column(SmallInteger, server_default=text("8"))
    # First-run profile questions seen (user decision 2026-12-20): new accounts see them once, then only from Settings
    onboarded: Mapped[bool] = mapped_column(server_default=false())
    created_at: Mapped[datetime] = created_at()


class AuthIdentity(UUIDPk, Base):
    """One way to sign in to an account (user decision 2026-12-16): the account is its user_id, never an email. A
    password is found by its email, Google by its stable `sub`; each has its own email, verified or not."""

    __tablename__ = "auth_identities"
    __table_args__ = (
        CheckConstraint(one_of("provider", PROVIDERS), name="provider"),
        UniqueConstraint("provider", "subject"),
        UniqueConstraint("user_id", "provider"),  # one password and one Google account per user
    )

    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    provider: Mapped[str] = mapped_column(String(16))
    subject: Mapped[str] = mapped_column(String(320))  # password: the email, lower case; google: its `sub`
    email: Mapped[str] = mapped_column(String(320))
    email_verified: Mapped[bool] = mapped_column(server_default=false())
    password_hash: Mapped[str | None] = mapped_column(String(255))  # the password provider only
    created_at: Mapped[datetime] = created_at()


class PendingSignupRow(Base):
    """A password sign-up waiting for the code mailed to its address; nothing touches an account before the code."""

    __tablename__ = "pending_signups"

    email: Mapped[str] = mapped_column(String(320), primary_key=True)
    full_name: Mapped[str] = mapped_column(String(120))
    password_hash: Mapped[str] = mapped_column(String(255))
    code_hash: Mapped[str] = mapped_column(String(255))
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    tries: Mapped[int] = mapped_column(SmallInteger, server_default=text("0"))
    # Set: not a sign-up but a password added in Settings to this account, its email may differ (user decision 2026-12-21)
    user_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))


class AuthSession(UUIDPk, Base):
    """One sign-in on one device: the refresh token it may use next, as a hash, and how the user signed in."""

    __tablename__ = "auth_sessions"
    __table_args__ = (CheckConstraint(one_of("auth_method", AUTH_METHODS), name="auth_method"),)

    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    token_hash: Mapped[str] = mapped_column(String(64))
    previous_hash: Mapped[str | None] = mapped_column(String(64))  # the token used last: seen again = a copy is going round
    rotated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    user_agent: Mapped[str | None] = mapped_column(String(300))  # names the device in Settings
    auth_method: Mapped[str] = mapped_column(String(10), server_default=text("'password'"))
    idp: Mapped[str | None] = mapped_column(String(16))  # the identity provider of an sso session: google
    created_at: Mapped[datetime] = created_at()


class PasswordReset(Base):
    """The one open mailed code of a user, hashed like a password: to reset the password, or to verify its email."""

    __tablename__ = "password_resets"
    __table_args__ = (CheckConstraint(one_of("purpose", CODE_PURPOSES), name="purpose"),)

    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    code_hash: Mapped[str] = mapped_column(String(255))
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    tries: Mapped[int] = mapped_column(SmallInteger, server_default=text("0"))
    purpose: Mapped[str] = mapped_column(String(10), server_default=text("'reset'"))


class BodyRow(Base):
    """Body data (user decision 2026-12-13), a table of its own so nothing that reads the user or the kitchen profile
    carries it along. Read only by its owner, for the kcal suggestion."""

    __tablename__ = "body_profiles"
    __table_args__ = (
        CheckConstraint(one_of("sex", SEXES), name="sex"),
        CheckConstraint(one_of("activity", tuple(ACTIVITY_FACTORS)), name="activity"),
    )

    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    height_cm: Mapped[int | None] = mapped_column(SmallInteger)
    weight_kg: Mapped[Decimal | None] = mapped_column(Numeric(4, 1))
    birth_year: Mapped[int | None] = mapped_column(SmallInteger)
    sex: Mapped[str | None] = mapped_column(String(10))
    activity: Mapped[str | None] = mapped_column(String(12))
