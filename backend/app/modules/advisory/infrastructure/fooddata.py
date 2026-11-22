"""USDA FoodData Central (public domain): Foundation Foods and SR Legacy JSON exports, cut down to the nutrients the
kitchen assistant shows, per 100 g. Loaded into nutrition_foods by scripts.ingest_fooddata."""

import json
import zipfile
from collections.abc import Iterator
from pathlib import Path
from typing import Any

# The two generic-food datasets of fdc.nal.usda.gov/download-datasets (Branded Foods is several GB of products)
DATASETS = {
    "FoodData_Central_foundation_food_json_2026-10-29.zip": "FoundationFoods",
    "FoodData_Central_sr_legacy_food_json_2018-04.zip": "SRLegacyFoods",
}
DOWNLOAD_BASE = "https://fdc.nal.usda.gov/fdc-datasets/"
DIR = Path(__file__).resolve().parents[4] / "data" / "fooddata"

# FDC nutrient number -> our key. Energy: 208 (kcal) where measured, else Atwater specific (958) or general (957)
NUTRIENTS = {
    "203": "protein",
    "204": "fat",
    "606": "saturated_fat",
    "205": "carbohydrate",
    "291": "fiber",
    "269": "sugars",
    "601": "cholesterol",
    "307": "sodium",
    "306": "potassium",
    "301": "calcium",
    "303": "iron",
    "401": "vitamin_c",
    "320": "vitamin_a",
    "328": "vitamin_d",
    "418": "vitamin_b12",
}
ENERGY = ("208", "958", "957")


def nutrients_of(food: dict[str, Any]) -> dict[str, list[Any]]:
    """{key: [amount, unit]} per 100 g for the nutrients we keep; missing ones are left out, never guessed."""
    found: dict[str, list[Any]] = {}
    energy: dict[str, float] = {}
    for n in food.get("foodNutrients") or []:
        info, amount = n.get("nutrient") or {}, n.get("amount")
        number = str(info.get("number") or "")
        if amount is None:
            continue
        if number in ENERGY and info.get("unitName") == "kcal":
            energy[number] = float(amount)
        elif number in NUTRIENTS:
            found[NUTRIENTS[number]] = [round(float(amount), 2), str(info.get("unitName") or "").replace("�", "µ")]
    for number in ENERGY:
        if number in energy:
            found["energy_kcal"] = [round(energy[number], 1), "kcal"]
            break
    return found


def parse(data: dict[str, Any], key: str) -> Iterator[dict[str, Any]]:
    for food in data.get(key) or []:
        nutrients = nutrients_of(food)
        if not nutrients:
            continue
        yield {
            "fdc_id": int(food["fdcId"]),
            "description": str(food["description"]).strip(),
            "data_type": "foundation_food" if key == "FoundationFoods" else "sr_legacy_food",
            "category": ((food.get("foodCategory") or {}).get("description") or None),
            "nutrients": nutrients,
        }


def read(path: Path, key: str) -> list[dict[str, Any]]:
    with zipfile.ZipFile(path) as z:
        return list(parse(json.loads(z.read(z.infolist()[0])), key))
