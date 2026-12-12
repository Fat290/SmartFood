"""Shared shopping list rules (2026-11-27): a food two people add is one row with the amounts summed."""

from decimal import Decimal

# Units that convert into each other, as (base unit, how many base units in one)
_BASE = {"kg": ("g", Decimal(1000)), "l": ("ml", Decimal(1000))}


def _base(quantity: Decimal, unit: str) -> tuple[Decimal, str]:
    base, factor = _BASE.get(unit, (unit, Decimal(1)))
    return quantity * factor, base


def converted(quantity: Decimal, unit: str | None, to: str) -> Decimal | None:
    """`quantity unit` in the unit `to`; None when they do not convert (300 g of eggs counted in pcs)."""
    amount, base = _base(quantity, unit or to)
    factor = _BASE.get(to, (to, Decimal(1)))
    return amount / factor[1] if base == factor[0] else None


def merged(open_qty: Decimal | None, open_unit: str | None, qty: Decimal | None, unit: str | None) -> Decimal | None:
    """The open item's new amount, in its own unit, after adding `qty unit` to it; None when the units do not convert
    (500 g and 2 packs stay two rows). A missing unit takes the open item's; a missing amount counts as one."""
    have = open_unit or "pcs"
    a, a_base = _base(open_qty or Decimal(1), have)
    b, b_base = _base(qty or Decimal(1), unit or have)
    if a_base != b_base:
        return None
    total = a + b
    return total / _BASE[have][1] if have in _BASE else total
