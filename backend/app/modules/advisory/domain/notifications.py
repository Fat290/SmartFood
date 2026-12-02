"""Which reminders an entry deserves today (UC4). Messages are hard-coded from the state, never generated (rule 1)."""

from dataclasses import dataclass
from typing import Literal

NotificationType = Literal["expiry_reminder", "spoilage_alert", "recheck_reminder", "system"]
REMIND_DAYS = 2
RECHECK_DAYS = 2  # a Use soon item not looked at for this long gets a re-check reminder instead (UC8)


@dataclass(frozen=True)
class Due:
    type: NotificationType
    message: str


def due(
    name: str,
    freshness: str | None,
    days_left: int | None,
    checked_days_ago: int | None = None,
    remind_days: int = REMIND_DAYS,
) -> Due | None:
    if freshness == "Rotten":
        return Due("spoilage_alert", f"{name} is spoiled: discard, do not eat")
    if freshness == "Semi-Fresh" and checked_days_ago is not None and checked_days_ago >= RECHECK_DAYS:
        return Due(
            "recheck_reminder",
            f"{name} was marked use soon {checked_days_ago} days ago: check it again or use it today",
        )
    if freshness == "Semi-Fresh":
        return Due("expiry_reminder", f"{name}: use soon")  # no day count for Semi-Fresh
    if days_left is not None and days_left < 0:
        return Due(
            "expiry_reminder",
            f"{name} is past its best-before date: check it before eating",
        )
    if days_left is not None and days_left <= remind_days:
        when = "today" if days_left == 0 else "tomorrow" if days_left == 1 else f"in {days_left} days"
        return Due("expiry_reminder", f"{name} reaches its best-before date {when}")
    return None
