import uuid
from dataclasses import replace
from datetime import date, datetime, timedelta
from decimal import Decimal

import pytest

from app.core.exceptions import InvalidInput
from app.modules.inventory.domain import rules
from app.modules.inventory.domain.entities import Entry

TODAY = date(2026, 11, 19)


def entry(name: str, state: str | None, days: int | None) -> Entry:
    return Entry(
        id=uuid.uuid4(),
        food_item_id=None,
        name=name,
        category_name=None,
        storage_section_id=uuid.uuid4(),
        section_name="Upper Shelf",
        location_name="Refrigerator",
        zone="Fridge",
        quantity=Decimal(1),
        unit="pcs",
        image_url=None,
        purchase_date=TODAY,
        expiry_date=TODAY + timedelta(days=days) if days is not None else None,
        status="active",
        freshness_state=state,  # type: ignore[arg-type]
        freshness_checked_at=None,
        source_assessment_id=None,
        created_at=datetime(2026, 11, 19),
    )


def test_urgency_rotten_then_semi_then_nearest_date() -> None:
    items = [entry("milk", "Fresh", 5), entry("rice", None, None), entry("tomato", "Semi-Fresh", 9), entry("egg", "Rotten", 20), entry("papaya", "Fresh", 1)]
    assert [e.name for e in sorted(items, key=rules.urgency_key)] == ["egg", "tomato", "papaya", "milk", "rice"]


def test_freshness_score_ignores_unassessed() -> None:
    assert rules.freshness_score(["Fresh", "Semi-Fresh", "Rotten", None]) == 50
    assert rules.freshness_score([None]) is None


def test_no_day_count_for_semi_fresh_or_rotten() -> None:
    assert rules.days_left(entry("tomato", "Semi-Fresh", 3), TODAY) is None
    assert rules.days_left(entry("egg", "Rotten", 3), TODAY) is None
    assert rules.days_left(entry("milk", "Fresh", 3), TODAY) == 3
    assert rules.advice(entry("egg", "Rotten", 3)) == "Discard, do not eat"


def test_expiring_soon_window() -> None:
    fresh = entry("milk", "Fresh", 3)
    assert rules.is_expiring_soon(fresh, TODAY)
    assert not rules.is_expiring_soon(replace(fresh, expiry_date=TODAY + timedelta(days=4)), TODAY)
    assert not rules.is_expiring_soon(replace(fresh, expiry_date=TODAY - timedelta(days=1)), TODAY)


def test_take_partial_and_limits() -> None:
    assert rules.take(Decimal(3), Decimal("1.5")) == Decimal("1.5")
    with pytest.raises(InvalidInput):
        rules.take(Decimal(1), Decimal(2))
    with pytest.raises(InvalidInput):
        rules.take(Decimal(1), Decimal(0))


def test_zone_of_section() -> None:
    assert rules.zone_of("refrigerator", Decimal(-18)) == "Freezer"
    assert rules.zone_of("refrigerator", Decimal(4)) == "Fridge"
    assert rules.zone_of("pantry", Decimal(25)) == "Pantry"
