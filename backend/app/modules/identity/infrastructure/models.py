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
    false,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base, UUIDPk, created_at, one_of
from app.modules.identity.domain.body import ACTIVITY_FACTORS, SEXES

HOUSEHOLD_ROLES = ("owner", "member")


class Household(UUIDPk, Base):
    """UC10: the people who share one kitchen. Storage and stock belong to the household, not to one user."""

    __tablename__ = "households"

    name: Mapped[str] = mapped_column(String(80))
    invite_code: Mapped[str] = mapped_column(String(12), unique=True)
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
    password_hash: Mapped[str | None] = mapped_column(String(255))  # None: the account only signs in with Google
    google_sub: Mapped[str | None] = mapped_column(String(64), unique=True)  # Google's stable account id
    # Exactly one household per user (decided 2026-11-20); RESTRICT: a household is deleted only once it is empty
    household_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("households.id", ondelete="RESTRICT"), index=True)
    household_role: Mapped[str] = mapped_column(String(10), server_default=text("'owner'"))
    # Equipment, household size, diet: read by the recipe advisor
    kitchen_profile: Mapped[dict[str, Any]] = mapped_column(JSONB, server_default=text("'{}'::jsonb"))
    # UC14: a user-corrected crop is kept for retraining only when this is true
    consent_store_crops: Mapped[bool] = mapped_column(server_default=false())
    # Reminders (2026-12-01): how many days before the best-before date, and from which hour of the day (local time)
    reminder_days_before: Mapped[int] = mapped_column(SmallInteger, server_default=text("2"))
    reminder_hour: Mapped[int] = mapped_column(SmallInteger, server_default=text("8"))
    created_at: Mapped[datetime] = created_at()


class AuthSession(UUIDPk, Base):
    """One sign-in on one device: the refresh token it may use next, as a hash."""

    __tablename__ = "auth_sessions"

    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    token_hash: Mapped[str] = mapped_column(String(64))
    previous_hash: Mapped[str | None] = mapped_column(String(64))  # the token used last: seen again = a copy is going round
    rotated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    user_agent: Mapped[str | None] = mapped_column(String(300))  # names the device in Settings
    created_at: Mapped[datetime] = created_at()


class PasswordReset(Base):
    """The one open password-reset code of a user, hashed like a password."""

    __tablename__ = "password_resets"

    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    code_hash: Mapped[str] = mapped_column(String(255))
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    tries: Mapped[int] = mapped_column(SmallInteger, server_default=text("0"))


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
