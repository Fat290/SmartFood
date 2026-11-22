import uuid
from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, String, Text, false
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base, UUIDPk, created_at, one_of

NOTIFICATION_TYPES = ("expiry_reminder", "spoilage_alert", "recheck_reminder", "system")


class Notification(UUIDPk, Base):
    __tablename__ = "notifications"
    __table_args__ = (CheckConstraint(one_of("type", NOTIFICATION_TYPES), name="type"),)

    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    inventory_entry_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("inventory_entries.id", ondelete="CASCADE"), index=True)
    type: Mapped[str] = mapped_column(String(20))
    message: Mapped[str] = mapped_column(Text)
    is_read: Mapped[bool] = mapped_column(server_default=false())
    scheduled_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))


class PushSubscription(UUIDPk, Base):
    """UC4 Web Push: one browser or phone that agreed to receive reminders. Deleted when the push service says gone."""

    __tablename__ = "push_subscriptions"

    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    endpoint: Mapped[str] = mapped_column(Text, unique=True)  # the push service URL, unique per browser
    p256dh: Mapped[str] = mapped_column(String(120))
    auth: Mapped[str] = mapped_column(String(40))
    created_at: Mapped[datetime] = created_at()
