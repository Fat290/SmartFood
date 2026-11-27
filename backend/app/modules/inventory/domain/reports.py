"""Waste report, shopping suggestions and barcode categories: plain Python, tested without a database."""

from collections import Counter
from collections.abc import Iterable
from datetime import date, timedelta

from app.modules.inventory.domain.entities import (
    CategoryOutcome,
    Finished,
    MemberOutcome,
    OutcomeRow,
    WastedFood,
    WasteReport,
    WeekOutcome,
)

TOP_WASTED = 5
SUGGEST_DAYS = 14  # used up or thrown away this recently -> suggested for the shopping list


def month_range(month: str) -> tuple[date, date]:
    """'2026-11' -> (2026-11-01, 2026-12-01): start inclusive, end exclusive."""
    y, m = (int(x) for x in month.split("-"))
    return date(y, m, 1), date(y + m // 12, m % 12 + 1, 1)


def waste_report(rows: Iterable[OutcomeRow], start: date, end: date) -> WasteReport:
    """Counts records (each use or throw-away is one), not quantities: units differ between foods."""
    rows = list(rows)
    used = sum(r.kind == "consumed" for r in rows)
    discarded = len(rows) - used
    cats: dict[str, list[int]] = {}
    for r in rows:
        cats.setdefault(r.category or "Other", [0, 0])[r.kind == "discarded"] += 1
    by_category = sorted((CategoryOutcome(c, u, d) for c, (u, d) in cats.items()), key=lambda c: (-c.discarded, -c.used, c.category))
    wasted = Counter(r.name for r in rows if r.kind == "discarded")
    top = [WastedFood(n, t) for n, t in sorted(wasted.items(), key=lambda x: (-x[1], x[0]))[:TOP_WASTED]]
    first_monday = start - timedelta(days=start.weekday())
    weeks = []
    w = first_monday
    while w < end:
        in_week = [r for r in rows if w <= r.at.date() < w + timedelta(days=7)]
        weeks.append(WeekOutcome(w, sum(r.kind == "consumed" for r in in_week), sum(r.kind == "discarded" for r in in_week)))
        w += timedelta(days=7)
    people: dict[str, list[int]] = {}
    for r in rows:
        people.setdefault(r.by or "?", [0, 0])[r.kind == "discarded"] += 1
    by_member = [MemberOutcome(n, u, d) for n, (u, d) in sorted(people.items())]
    return WasteReport(
        used=used,
        discarded=discarded,
        waste_rate=round(discarded / len(rows), 3) if rows else None,
        by_category=by_category,
        top_discarded=top,
        weeks=weeks,
        by_member=by_member,
    )


def suggestions(finished: Iterable[Finished], in_stock: set[str], on_list: set[str]) -> list[Finished]:
    """The latest finish per food, newest first, leaving out what is still in stock or already on the list."""
    latest: dict[str, Finished] = {}
    for f in finished:
        key = f.name.lower()
        if key in in_stock or key in on_list:
            continue
        if key not in latest or f.at > latest[key].at:
            latest[key] = f
    return sorted(latest.values(), key=lambda f: f.at, reverse=True)


# Open Food Facts category tags -> our categories (first match wins; most packaged food is shelf-stable)
_OFF_CATEGORIES: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("Dairy & Eggs", ("dairies", "milks", "cheeses", "yogurts", "eggs", "butters", "creams")),
    ("Meat", ("meats", "sausages", "hams", "poultries")),
    ("Seafood", ("seafood", "fishes", "fish-and-seafood")),
    ("Fruit", ("fruits", "fruit-juices")),
    ("Vegetables", ("vegetables", "legumes")),
    ("Dry Goods", ("cereals", "pastas", "rices", "noodles", "flours", "snacks", "biscuits", "canned", "sauces", "condiments", "spreads")),
)


def valid_gtin(code: str) -> bool:
    """EAN-8, UPC-A (12), EAN-13 or GTIN-14 with a correct GS1 check digit: weights 3, 1, 3, ... from the right,
    skipping the check digit itself. Rejects half-typed codes and most typos before anything is looked up."""
    if len(code) not in (8, 12, 13, 14) or not code.isdigit():
        return False
    body = [int(c) for c in reversed(code[:-1])]
    total = sum(d * (3 if i % 2 == 0 else 1) for i, d in enumerate(body))
    return (10 - total % 10) % 10 == int(code[-1])


def category_from_tags(tags: Iterable[str]) -> str:
    names = {t.split(":", 1)[-1] for t in tags}
    for category, keys in _OFF_CATEGORIES:
        if any(k in n for n in names for k in keys):
            return category
    return "Other"
