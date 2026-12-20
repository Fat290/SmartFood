"""Remaining shelf life, rule-based (CLAUDE.md: USDA FoodKeeper lookup, no model). Plain Python, tested without a DB.

Food-safety rule 1: Semi-Fresh and Rotten never get a day count or a date. Fresh and unassessed food gets the
FoodKeeper window of its storage zone, counted from the purchase day with the *shortest* time in the window, so the
app never promises more than FoodKeeper does. No temperature formula: zones are what FoodKeeper documents.
"""

import unicodedata
from dataclasses import dataclass
from datetime import date, timedelta
from typing import Any, Literal

Zone = Literal["Fridge", "Freezer", "Pantry"]
Freshness = Literal["Fresh", "Semi-Fresh", "Rotten"]
Method = Literal["foodkeeper_rule", "catalog_default", "manual"]

# FoodKeeper metrics -> days. A month is counted as 30 days, a year as 365
METRIC_DAYS = {
    "day": 1,
    "days": 1,
    "week": 7,
    "weeks": 7,
    "month": 30,
    "months": 30,
    "year": 365,
    "years": 365,
}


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
    snapshot: dict[str, Any] = {
        "freshness": freshness,
        "zone": zone,
        "purchase_date": purchase_date.isoformat(),
    }
    if freshness in ("Semi-Fresh", "Rotten"):
        # Rule 1: no date for food that is already turning; the hard-coded advice covers it
        return Prediction(
            None,
            None,
            "foodkeeper_rule" if record else "catalog_default",
            {**snapshot, "reason": "rule 1: no day count"},
        )
    window = record.windows.get(zone) if record else None
    if record and window and window.min_days is None:
        # FoodKeeper states a rule, not a figure (e.g. "Package use-by date"): give no date rather than invent one
        return Prediction(
            None,
            None,
            "foodkeeper_rule",
            {
                **snapshot,
                "foodkeeper_id": record.id,
                "foodkeeper_name": record.name,
                "window": window.label,
            },
        )
    if record and window and window.min_days is not None:
        days, method = window.min_days, "foodkeeper_rule"
        snapshot |= {
            "foodkeeper_id": record.id,
            "foodkeeper_name": record.name,
            "window": window.label,
        }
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
    *,
    freshness: Freshness | None,
    zone: Zone,
    purchase_date: date,
    today: date,
    record: FoodKeeperRecord | None,
    catalog_days: int | None,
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
        p = predict(
            freshness=freshness,
            zone=z,
            purchase_date=purchase_date,
            today=today,
            record=record,
            catalog_days=catalog_days if z == zone else None,
        )
        out.append(ZoneAdvice(z, window.label if window else None, tip, p.use_by, p.remaining_days))
    return out


def suggest_zone(zones: list[ZoneAdvice]) -> Zone:
    """Where to put a food just bought: the zone with the latest FoodKeeper date, the freezer only when no other zone
    has one (freezing changes texture; the user can still pick it). Fridge when nothing has a date."""
    dated = [z for z in zones if z.use_by]
    best = max(
        [z for z in dated if z.zone != "Freezer"] or dated,
        key=lambda z: z.use_by or date.min,
        default=None,
    )
    return best.zone if best else "Fridge"


# Catalogue names FoodKeeper files under another name (checked against FoodKeeper data v128). Raw fish / meat names
# (the detector's and Gemini's) must not land on smoked or canned records: "fish" alone matched hot-smoked fish
# (14-45 days in the fridge) and "tuna" a pantry packet (18 months); raw fish keeps 1-2 days
ALIASES: dict[str, str | int] = {
    "bell pepper": "peppers",
    "bok choi": "bok choy",
    "fish": "lean fish",
    "seafood": "lean fish",  # YOLO round 5 class (fish + shrimp): raw fish's 1-2 days, the shorter window
    "tilapia": "lean fish",
    "tuna": "fatty fish",
    "mutton": "lamb",
    "ground beef": 43,  # a record id: by name alone ground meat (1-2 days) lands on a roast (3-5 days)
    "ground pork": 73,
}

# Names users type in Vietnamese (2026-12-01: they fell through to the catalogue default or no date at all). The value
# is an English name match_record resolves, or a FoodKeeper record id where the name alone lands on a record that keeps
# longer. Checked one by one against FoodKeeper v128; where Vietnamese is vague the shorter-keeping record is chosen
# (phô mai → soft cheese, bơ → avocados, xúc xích → raw sausage, cá → lean fish).
VI_NAMES: dict[str, str | int] = {
    "thịt heo": "pork", "thịt lợn": "pork", "sườn heo": "pork", "sườn": "pork", "ba chỉ": "pork",
    "thịt heo xay": 73, "thịt lợn xay": 73, "thịt bò": "beef", "thịt bò xay": 43, "bò": "beef",
    "thịt gà": "chicken", "gà": "chicken", "đùi gà": "chicken", "ức gà": "chicken", "cánh gà": "chicken",
    "thịt vịt": "duckling", "vịt": "duckling", "thịt cừu": "lamb",
    "cá": "lean fish", "cá rô phi": "lean fish", "cá hồi": "fatty fish", "cá ngừ": "fatty fish", "cá thu": "fatty fish",
    "cá basa": "fatty fish", "tôm": "shrimp", "mực": "squid", "cua": "crab meat",
    "trứng": "eggs", "trứng gà": "eggs", "trứng vịt": "eggs", "sữa": "milk", "sữa tươi": "milk", "sữa chua": "yogurt",
    "phô mai": 7, "đậu phụ": "tofu", "đậu hũ": "tofu", "cơm": "cooked rice", "bánh mì": 195, "xúc xích": "sausages",
    "cà chua": "tomatoes", "dưa leo": "cucumbers", "dưa chuột": "cucumbers", "cà rốt": "carrots",
    "khoai tây": "potatoes", "khoai lang": "sweet potatoes", "hành tây": "onions", "hành lá": 295, "hành": "onions",
    "tỏi": "garlic", "gừng": "ginger root", "bắp cải": "cabbage", "xà lách": "lettuce", "rau xà lách": "lettuce",
    "ớt chuông": "peppers", "ớt": "hot peppers", "cà tím": "eggplant", "bông cải xanh": "broccoli",
    "súp lơ xanh": "broccoli", "súp lơ": "cauliflower", "bông cải trắng": "cauliflower", "súp lơ trắng": "cauliflower",
    "bắp": "corn on the cob", "ngô": "corn on the cob", "nấm": "mushrooms", "rau muống": "greens", "cải xanh": "greens",
    "rau cải": "greens", "rau ngót": "greens", "rau dền": "greens", "rau": "greens", "cải thìa": "bok choy",
    "bí đỏ": "pumpkin", "bí ngòi": "zucchini", "bí xanh": "squash", "đậu que": 273, "đậu cô ve": 273, "đậu hà lan": 273,
    "giá đỗ": "bean sprouts", "giá": "bean sprouts", "rau thơm": "herbs", "rau mùi": "herbs", "ngò": "herbs", "sả": "lemongrass",
    "chuối": "bananas", "táo": "apples", "cam": "oranges", "quýt": "tangerines", "chanh": "lemons", "bưởi": "grapefruit",
    "chanh dây": "passionfruit", "đu đủ": "papaya", "xoài": "mango", "dưa hấu": "watermelon", "nho": "grapes",
    "dâu tây": "strawberries", "dâu": "strawberries", "dứa": "pineapple", "thơm": "pineapple", "lê": "pears",
    "đào": "peaches", "mận": "plums", "dưa lưới": "melons", "dưa vàng": "melons", "kiwi": "kiwi fruit", "ổi": "guava",
    "thanh long": "dragon fruit", "vải": "lychee", "bơ": "avocados",
}  # fmt: skip


def plain(text: str) -> str:
    """Without Vietnamese diacritics ("cà chua" → "ca chua"), for names typed without them."""
    return "".join(c for c in unicodedata.normalize("NFD", text.replace("đ", "d").replace("Đ", "D")) if unicodedata.category(c) != "Mn")


# Unaccented spellings, only where they are not shared: "bo" could be bò (beef) or bơ (avocado), "ca" cá or cà
_plain_targets: dict[str, set[str | int]] = {}
for _vi, _target in VI_NAMES.items():
    _plain_targets.setdefault(plain(_vi), set()).add(_target)
VI_PLAIN = {k: next(iter(v)) for k, v in _plain_targets.items() if len(v) == 1 and k not in VI_NAMES}


def _vi_target(key: str) -> str | int | None:
    """The FoodKeeper target of a Vietnamese name: the whole name (with or without diacritics), else its longest
    leading words with diacritics ("gà ta" → gà). Leading words never go unaccented: "ca phao" must not become cá."""
    if key in VI_NAMES or plain(key) in VI_PLAIN:
        return VI_NAMES.get(key, VI_PLAIN.get(plain(key)))
    words = key.split()
    for n in range(len(words) - 1, 0, -1):
        if (head := " ".join(words[:n])) in VI_NAMES:
            return VI_NAMES[head]
    return None


def match_record(name: str, records: list[FoodKeeperRecord]) -> FoodKeeperRecord | None:
    """FoodKeeper record for a catalogue food: name or plural first, then keywords. Prefers records with a fridge window.
    A Vietnamese name goes through VI_NAMES first."""
    key = " ".join(name.strip().lower().split())
    target = _vi_target(key) or ALIASES.get(key, key)
    target = ALIASES.get(target, target) if isinstance(target, str) else target
    if isinstance(target, int):
        return next((r for r in records if r.id == target), None)
    key = target
    variants = {
        key,
        key + "s",
        key + "es",
        key.removesuffix("s"),
        key.removesuffix("es"),
    }
    by_name = [r for r in records if r.name.strip().lower() in variants]
    by_keyword = [r for r in records if any(k.lower() in variants for k in r.keywords)]
    for group in (by_name, by_keyword):
        if group:
            return min(
                group,
                key=lambda r: ("Fridge" not in r.windows, r.subtitle is not None, r.id),
            )
    return None


def find_foods(query: str, names: list[str], records: list[FoodKeeperRecord], limit: int = 8) -> list[tuple[str, FoodKeeperRecord | None]]:
    """Names to offer while the user types a food: `names` (the catalogue) first, then the Vietnamese names and the
    FoodKeeper titles containing the text (diacritics optional), names starting with it before the rest. Each comes
    with the FoodKeeper record its date is read from, None when there is none."""
    key = " ".join(query.strip().lower().split())
    if len(key) < 2:
        return []
    bare = plain(key)
    # Typed without diacritics, any name matches without them; typed with them ("gà"), they must match (not "garlic")
    fold = (lambda t: plain(t.lower())) if key == bare else str.lower
    found: dict[str, tuple[str, FoodKeeperRecord | None]] = {}  # by lowercase name: "Beef" from the catalogue and FoodKeeper once

    def offer(name: str, record: FoodKeeperRecord | None) -> None:
        if key in fold(name):
            found.setdefault(name.lower(), (name, record))

    for name in names:
        offer(name, match_record(name, records))
    for vi in VI_NAMES:
        offer(vi[0].upper() + vi[1:], match_record(vi, records))
    for r in records:
        offer(r.name + (f" ({r.subtitle})" if r.subtitle else ""), r)
    return sorted(found.values(), key=lambda f: not fold(f[0]).startswith(key))[:limit]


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
