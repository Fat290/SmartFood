"""Remaining shelf life, rule-based (CLAUDE.md: USDA FoodKeeper lookup, no model). Plain Python, tested without a DB.

Food-safety rule 1: Semi-Fresh and Rotten never get a day count or a date. Fresh and unassessed food gets the
FoodKeeper window of its storage zone, counted from the purchase day with the *shortest* time in the window, so the
app never promises more than FoodKeeper does. No temperature formula: zones are what FoodKeeper documents.
"""

from dataclasses import dataclass
from datetime import date, timedelta
from typing import Any, Literal

Zone = Literal["Fridge", "Freezer", "Pantry"]
Freshness = Literal["Fresh", "Semi-Fresh", "Rotten"]
Method = Literal["foodkeeper_rule", "catalog_default", "manual"]

# FoodKeeper metrics -> days. A month is counted as 30 days, a year as 365
METRIC_DAYS = {"day": 1, "days": 1, "week": 7, "weeks": 7, "month": 30, "months": 30, "year": 365, "years": 365}


@dataclass(frozen=True)
class StorageWindow:
    min_days: int | None
    max_days: int | None
    label: str  # as FoodKeeper states it, e.g. "1-2 Weeks"


@dataclass(frozen=True)
class FoodKeeperRecord:
    id: int
    name: str
    subtitle: str | None
    keywords: tuple[str, ...]
    windows: dict[Zone, StorageWindow]
    tips: dict[Zone, str]


@dataclass(frozen=True)
class Prediction:
    remaining_days: int | None
    use_by: date | None
    method: Method
    snapshot: dict[str, Any]


def to_days(value: float | None, metric: str | None) -> int | None:
    if value is None or not metric:
        return None
    per = METRIC_DAYS.get(metric.strip().lower())
    return round(value * per) if per else None


def predict(
    *,
    freshness: Freshness | None,
    zone: Zone,
    purchase_date: date,
    today: date,
    record: FoodKeeperRecord | None,
    catalog_days: int | None,
) -> Prediction:
    snapshot: dict[str, Any] = {"freshness": freshness, "zone": zone, "purchase_date": purchase_date.isoformat()}
    if freshness in ("Semi-Fresh", "Rotten"):
        # Rule 1: no date for food that is already turning; the hard-coded advice covers it
        return Prediction(None, None, "foodkeeper_rule" if record else "catalog_default", {**snapshot, "reason": "rule 1: no day count"})
    window = record.windows.get(zone) if record else None
    if record and window and window.min_days is None:
        # FoodKeeper states a rule, not a figure (e.g. "Package use-by date"): give no date rather than invent one
        return Prediction(
            None, None, "foodkeeper_rule", {**snapshot, "foodkeeper_id": record.id, "foodkeeper_name": record.name, "window": window.label}
        )
    if record and window and window.min_days is not None:
        days, method = window.min_days, "foodkeeper_rule"
        snapshot |= {"foodkeeper_id": record.id, "foodkeeper_name": record.name, "window": window.label}
    elif catalog_days is not None:
        days, method = catalog_days, "catalog_default"
        snapshot |= {"catalog_days": catalog_days}
    else:
        return Prediction(None, None, "catalog_default", {**snapshot, "reason": "no shelf-life data"})
    use_by = purchase_date + timedelta(days=days)
    return Prediction((use_by - today).days, use_by, method, {**snapshot, "days": days})  # type: ignore[arg-type]


ZONES: tuple[Zone, ...] = ("Pantry", "Fridge", "Freezer")


@dataclass(frozen=True)
class ZoneAdvice:
    """What FoodKeeper says for one storage zone, and the date it gives this food there (purchase + shortest time)."""

    zone: Zone
    window: str | None  # as FoodKeeper states it, e.g. "1-2 Weeks"; None: FoodKeeper has nothing for this zone
    tip: str | None
    use_by: date | None
    remaining_days: int | None


def zone_advice(
    *, freshness: Freshness | None, zone: Zone, purchase_date: date, today: date, record: FoodKeeperRecord | None, catalog_days: int | None
) -> list[ZoneAdvice]:
    """Every zone FoodKeeper documents for this food, current zone first (the Preservation Inspector). Rule 1:
    Semi-Fresh and Rotten food gets nothing here, no window, tip or date, only its hard-coded advice. The catalogue
    default only counts for the zone the food is in (it is not per zone)."""
    if freshness in ("Semi-Fresh", "Rotten"):
        return []
    out = []
    for z in sorted(ZONES, key=lambda z: z != zone):
        window, tip = (record.windows.get(z), record.tips.get(z)) if record else (None, None)
        if z != zone and window is None and tip is None:
            continue
        p = predict(freshness=freshness, zone=z, purchase_date=purchase_date, today=today, record=record, catalog_days=catalog_days if z == zone else None)
        out.append(ZoneAdvice(z, window.label if window else None, tip, p.use_by, p.remaining_days))
    return out


def suggest_zone(zones: list[ZoneAdvice]) -> Zone:
    """Where to put a food just bought: the zone with the latest FoodKeeper date, the freezer only when no other zone
    has one (freezing changes texture; the user can still pick it). Fridge when nothing has a date."""
    dated = [z for z in zones if z.use_by]
    best = max([z for z in dated if z.zone != "Freezer"] or dated, key=lambda z: z.use_by or date.min, default=None)
    return best.zone if best else "Fridge"


# Catalogue names FoodKeeper files under another name (checked against FoodKeeper data v128). Raw fish / meat names
# (the detector's and Gemini's) must not land on smoked or canned records: "fish" alone matched hot-smoked fish
# (14-45 days in the fridge) and "tuna" a pantry packet (18 months); raw fish keeps 1-2 days
ALIASES = {
    "bell pepper": "peppers",
    "bok choi": "bok choy",
    "fish": "lean fish",
    "tilapia": "lean fish",
    "tuna": "fatty fish",
    "mutton": "lamb",
}


def match_record(name: str, records: list[FoodKeeperRecord]) -> FoodKeeperRecord | None:
    """FoodKeeper record for a catalogue food: name or plural first, then keywords. Prefers records with a fridge window."""
    key = name.strip().lower()
    key = ALIASES.get(key, key)
    variants = {key, key + "s", key + "es", key.removesuffix("s"), key.removesuffix("es")}
    by_name = [r for r in records if r.name.strip().lower() in variants]
    by_keyword = [r for r in records if any(k.lower() in variants for k in r.keywords)]
    for group in (by_name, by_keyword):
        if group:
            return min(group, key=lambda r: ("Fridge" not in r.windows, r.subtitle is not None, r.id))
    return None


def describe(record: FoodKeeperRecord) -> str:
    """One knowledge chunk per record, the text the RAG answer must cite."""
    title = record.name + (f" ({record.subtitle})" if record.subtitle else "")
    places = {"Pantry": "Pantry", "Fridge": "Refrigerator", "Freezer": "Freezer"}
    parts = [f"{title}. Source: USDA FoodKeeper, record {record.id}."]
    for zone, label in places.items():
        window = record.windows.get(zone)  # type: ignore[call-overload]
        if window:
            parts.append(f"{label}: {window.label}.")
        tip = record.tips.get(zone)  # type: ignore[call-overload]
        if tip:
            parts.append(f"{label} tip: {tip}")
    return " ".join(parts)
