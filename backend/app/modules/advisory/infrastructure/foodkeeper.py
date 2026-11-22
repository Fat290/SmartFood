"""Reader for the USDA FSIS FoodKeeper JSON (CC0, catalog.data.gov/dataset/fsis-foodkeeper-data).

Expected at backend/data/foodkeeper.json. The file is a workbook export: {"sheets": [{"name": "Product", "data": [row,
...]}, ...]} where each row is a list of one-key dicts ({"Name": "Tomatoes"}, {"Refrigerate_Min": 1}, ...). Field
names are matched without case. For each zone the "from date of purchase" columns (DOP_*) win over the plain ones.
"""

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

from app.modules.advisory.domain.shelf_life import (
    FoodKeeperRecord,
    StorageWindow,
    Zone,
    to_days,
)

PATH = Path(__file__).resolve().parents[4] / "data" / "foodkeeper.json"
_ZONES: dict[Zone, str] = {"Pantry": "pantry", "Fridge": "refrigerate", "Freezer": "freeze"}


def _row(cells: list[dict[str, Any]] | dict[str, Any]) -> dict[str, Any]:
    if isinstance(cells, dict):
        return {k.lower(): v for k, v in cells.items()}
    merged: dict[str, Any] = {}
    for cell in cells:
        merged.update({k.lower(): v for k, v in cell.items()})
    return merged


def _number(value: Any) -> float | None:
    try:
        return float(value) if value not in (None, "") else None
    except (TypeError, ValueError):
        return None


def _window(row: dict[str, Any], prefix: str) -> StorageWindow | None:
    for p in (f"dop_{prefix}", prefix):
        low, high, metric = _number(row.get(f"{p}_min")), _number(row.get(f"{p}_max")), row.get(f"{p}_metric")
        if low is None and high is None:
            # A rule in words, no figure ("Package use-by date", "When Ripe"): kept so no number is invented for it
            if metric and p == prefix:
                return StorageWindow(min_days=None, max_days=None, label=str(metric).strip())
            continue
        # Some records give only a Max ("up to 2 weeks"): that one figure is then the whole window
        low = low if low is not None else high
        high = high if high is not None else low
        lo_days, hi_days = to_days(low, metric), to_days(high, metric)
        shown = f"{low:g}" if high in (None, low) else f"{low:g}-{high:g}"
        return StorageWindow(min_days=lo_days, max_days=hi_days, label=f"{shown} {metric or ''}".strip())
    return None


def parse(raw: dict[str, Any]) -> list[FoodKeeperRecord]:
    sheets = {str(s.get("name", "")).lower(): s for s in raw.get("sheets", [])}
    products = sheets.get("product", {}).get("data", [])
    records = []
    for cells in products:
        row = _row(cells)
        if row.get("id") is None or not row.get("name"):
            continue
        windows = {zone: w for zone, prefix in _ZONES.items() if (w := _window(row, prefix))}
        tips = {zone: str(t) for zone, prefix in _ZONES.items() if (t := row.get(f"{prefix}_tips"))}
        keywords = tuple(k.strip() for k in str(row.get("keywords") or "").split(",") if k.strip())
        records.append(
            FoodKeeperRecord(
                id=int(row["id"]),
                name=str(row["name"]).strip(),
                subtitle=(str(row["name_subtitle"]).strip() or None) if row.get("name_subtitle") else None,
                keywords=keywords,
                windows=windows,
                tips=tips,
            )
        )
    return records


@lru_cache(maxsize=1)
def records() -> tuple[FoodKeeperRecord, ...]:
    """All products, read once. Empty when the file is not there yet (predictions fall back to the catalogue)."""
    if not PATH.exists():
        return ()
    return tuple(parse(json.loads(PATH.read_text(encoding="utf-8"))))
