"""Which reminders an entry deserves today (UC4). Messages are hard-coded from the state, never generated (rule 1)."""

from dataclasses import dataclass, replace
from datetime import date
from typing import Literal

NotificationType = Literal["expiry_reminder", "spoilage_alert", "recheck_reminder", "system"]
Kind = Literal["spoiled", "use_soon", "past", "expiring"]
REMIND_DAYS = 2
RECHECK_DAYS = 2  # a Use soon item not looked at for this long gets a re-check reminder instead (UC8)


@dataclass(frozen=True)
class Due:
    """One reminder: `message` is stored and read by the bell; `vi` is the same line for a push in Vietnamese."""

    type: NotificationType
    message: str
    vi: str
    name: str
    kind: Kind
    planned: bool = False  # a meal of the week menu already uses it


_MEAL = {"breakfast": ("breakfast", "sáng"), "lunch": ("lunch", "trưa"), "dinner": ("dinner", "tối")}


def with_meal(d: Due, day: date, slot: str, dish: str, today: date) -> Due:
    """The reminder of a food the week menu already uses says which meal (2026-12-13). Not for spoiled food, nor for
    food past its date, which is to be looked at first."""
    if d.kind not in ("use_soon", "expiring"):
        return d
    en, vi = _MEAL[slot]
    when = f"today's {en}" if day == today else f"{en} on {day:%d/%m}"
    khi = f"{vi} nay" if day == today else f"{vi} {day:%d/%m}"
    return replace(d, message=f"{d.message}. Planned for {when}: {dish}", vi=f"{d.vi}. Đã có bữa {khi}: {dish}", planned=True)


def due(
    name: str,
    freshness: str | None,
    days_left: int | None,
    checked_days_ago: int | None = None,
    remind_days: int = REMIND_DAYS,
) -> Due | None:
    if freshness == "Rotten":
        return Due("spoilage_alert", f"{name} is spoiled: discard, do not eat", f"{name} đã hỏng: nên bỏ, không ăn", name, "spoiled")
    if freshness == "Semi-Fresh" and checked_days_ago is not None and checked_days_ago >= RECHECK_DAYS:
        return Due(
            "recheck_reminder",
            f"{name} was marked use soon {checked_days_ago} days ago: check it again or use it today",
            f"{name} được đánh dấu dùng sớm {checked_days_ago} ngày trước: kiểm tra lại hoặc dùng hôm nay",
            name,
            "use_soon",
        )
    if freshness == "Semi-Fresh":  # no day count for Semi-Fresh
        return Due("expiry_reminder", f"{name}: use soon", f"{name}: nên dùng sớm", name, "use_soon")
    if days_left is not None and days_left < 0:
        return Due(
            "expiry_reminder",
            f"{name} is past its best-before date: check it before eating",
            f"{name} đã quá hạn dùng: kiểm tra trước khi ăn",
            name,
            "past",
        )
    if days_left is not None and days_left <= remind_days:
        when = "today" if days_left == 0 else "tomorrow" if days_left == 1 else f"in {days_left} days"
        khi = "hôm nay" if days_left == 0 else "ngày mai" if days_left == 1 else f"sau {days_left} ngày nữa"
        return Due("expiry_reminder", f"{name} reaches its best-before date {when}", f"{name} hết hạn {khi}", name, "expiring")
    return None


def just_reached(freshness: str | None, days_left: int | None, remind_days: int = REMIND_DAYS) -> bool:
    """Whether today is the day this food came within the reminder's reach, or its best-before date itself: told at
    midnight, not at the daily hour (user decision 2026-12-11). Food with a state was told when the state was set."""
    return freshness not in ("Semi-Fresh", "Rotten") and days_left in (0, remind_days)


_DIGEST: dict[str, dict[Kind, str]] = {
    "en": {"spoiled": "Spoiled, throw away", "use_soon": "Use soon", "past": "Past best-before, check first", "expiring": "Best-before date is near"},
    "vi": {"spoiled": "Đã hỏng, nên bỏ", "use_soon": "Nên dùng sớm", "past": "Đã quá hạn, hãy kiểm tra", "expiring": "Sắp hết hạn"},
}
_PLANNED = {"en": " (has a meal)", "vi": " (đã có bữa)"}
_NAMES = 3  # foods named per group; a phone shows about two lines


def digest(dues: list[Due]) -> dict[str, str]:
    """All of one moment's reminders as a single push, per language: one food in its own words, several grouped, most
    urgent first (user decision 2026-12-11: a scan of five foods buzzes once)."""
    if len(dues) == 1:
        return {"en": dues[0].message, "vi": dues[0].vi}
    out = {}
    for lang, labels in _DIGEST.items():
        groups = []
        for kind, label in labels.items():
            names = [d.name + (_PLANNED[lang] if d.planned else "") for d in dues if d.kind == kind]
            if names:
                more = f" +{len(names) - _NAMES}" if len(names) > _NAMES else ""
                groups.append(f"{label}: {', '.join(names[:_NAMES])}{more}")
        out[lang] = " · ".join(groups)
    return out
