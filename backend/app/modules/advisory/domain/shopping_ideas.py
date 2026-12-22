"""AI shopping ideas (2026-11-27): what the model proposes is checked here, by code, before a user sees it.

The model only proposes names, amounts and a one-line reason. These rules decide what is shown: never a food the user
is allergic to, never one already on the list, never a figure in the reason (CLAUDE.md rule 1: a figure needs a cited
source), and only units, zones and aisles the app knows."""

import re
import uuid
from dataclasses import dataclass, replace
from decimal import Decimal

UNITS = ("pcs", "g", "kg", "ml", "l", "pack", "bunch", "bulb")
ZONES = ("Fridge", "Freezer", "Pantry")
CATEGORIES = ("Vegetables", "Fruit", "Meat", "Seafood", "Dairy & Eggs", "Dry Goods", "Other")
MAX_IDEAS = 6
MAX_QUANTITY = Decimal(9999)
_DIGIT = re.compile(r"\d")


@dataclass(frozen=True)
class Idea:
    name: str
    quantity: Decimal
    unit: str
    zone: str
    category: str
    reason: str
    id: uuid.UUID | None = None  # set once stored


def context_text(
    profile: dict[str, object], stock: list[str], finished: list[str], missing: list[str], dishes: list[str]
) -> str:
    """The user's kitchen in a few labelled lines for the model (only what they told the app; no body data)."""

    def line(label: str, values: object) -> str:
        items = [str(v) for v in values] if isinstance(values, list) else []
        return f"- {label}: {', '.join(items[:40]) if items else 'none'}"

    return "\n".join(
        [
            line("Eating goals", profile.get("goals")),
            line("Diet rules", profile.get("diet")),
            line("Allergies (never propose)", profile.get("allergies")),
            line("Favourite meal styles", profile.get("tastes")),
            line("In the fridge and pantry now", stock),
            line("Used up or thrown away lately", finished),
            line("Missing for recipes they could cook", missing),
            line("Dishes eaten in the last week", dishes),
        ]
    )


def _allergic(name: str, allergies: list[str]) -> bool:
    """One allergy field often lists several ("Tôm, cua"): each part counts on its own."""
    n = name.lower()
    return any(a and (a in n or n in a) for x in allergies for a in (p.strip().lower() for p in re.split(r"[,;/]", x)))


def clean(raw: list[Idea], allergies: list[str], on_list: set[str]) -> list[Idea]:
    """At most six ideas the app may show, in the model's order."""
    seen = {n.lower() for n in on_list}
    out: list[Idea] = []
    for i in raw:
        name = i.name.strip()[:120]
        if not name or name.lower() in seen or _allergic(name, allergies):
            continue
        seen.add(name.lower())
        quantity = min(max(i.quantity, Decimal("0.1")), MAX_QUANTITY) if i.quantity > 0 else Decimal(1)
        reason = i.reason.strip()[:160]
        out.append(
            replace(
                i,
                name=name,
                quantity=quantity.quantize(Decimal("0.01")),
                unit=i.unit if i.unit in UNITS else "pcs",
                zone=i.zone if i.zone in ZONES else "Fridge",
                category=i.category if i.category in CATEGORIES else "Other",
                reason="" if _DIGIT.search(reason) else reason,  # a figure without a source never reaches the user
            )
        )
        if len(out) == MAX_IDEAS:
            break
    return out
