"""Turn the raw recipes of backend/data/recipes/ into one shape with Gemini (user decision 2026-12-19): TheMealDB
translated to Vietnamese, Bách hoá Xanh ingredient lines split into food / quantity / unit, and Vietnamese home dishes
written by Gemini to reach the agreed count. Gemini only names foods and guesses grams (as in the meal log); every
nutrient figure is computed later from USDA FoodData Central by scripts.import_recipes. Resumable: done keys are kept.

    uv run python -m scripts.enrich_recipes mealdb
    uv run python -m scripts.enrich_recipes bhx
    uv run python -m scripts.enrich_recipes generate --count 200
"""

import argparse
import asyncio
import json
from pathlib import Path
from typing import Any, Literal

from google.genai.errors import APIError
from pydantic import BaseModel, Field, ValidationError

from app.core import gemini
from app.core.config import settings

DIR = Path(__file__).resolve().parent.parent / "data" / "recipes"
BATCH = 8
PAUSE = 5.0  # seconds between calls: the free tier allows 15 a minute

Unit = Literal["pcs", "g", "kg", "ml", "l", "pack", "bunch", "bulb"]
Equipment = Literal[
    "pan", "airfryer", "microwave", "steamer", "ricecooker", "hob", "oven"
]
Style = Literal["quick", "light", "soup", "stirfry", "snack"]


class Ingredient(BaseModel):
    name: str = Field(
        description="Vietnamese name of the food, short, no quantity (e.g. 'sườn non', 'nước mắm')"
    )
    usda_name: str = Field(
        description="English food name as USDA FoodData Central words it, e.g. 'Pork, fresh, spareribs, raw'; empty for water"
    )
    quantity: float | None = Field(description="Amount in `unit`, null for 'to taste'")
    unit: Unit | None
    grams: float | None = Field(
        description="Your estimate of the weight in grams of this amount, null for 'to taste'"
    )
    staple: bool = Field(  # same rule as the Cook tab (infrastructure/cook_ai.py)
        description="True for seasonings and pantry staples assumed at home: salt, sugar, pepper, oil, fish sauce, soy sauce, garlic, water, spices, flour, vinegar"
    )


class Dish(BaseModel):
    key: str = Field(description="The key given in the input, unchanged")
    name: str = Field(description="Vietnamese dish name")
    name_en: str = Field(description="English dish name")
    description: str = Field(
        description="One Vietnamese sentence about the dish, no health or nutrition claims"
    )
    servings: int = Field(ge=1, le=20)
    prep_minutes: int = Field(
        ge=5, le=600, description="Total minutes to prepare and cook"
    )
    difficulty: Literal["easy", "medium", "hard"]
    equipment: list[Equipment] = Field(
        description="Tools the dish needs; any one of them is enough"
    )
    styles: list[Style]
    ingredients: list[Ingredient]
    steps: list[str] = Field(description="Vietnamese steps in order")


class Dishes(BaseModel):
    dishes: list[Dish]


class Names(BaseModel):
    names: list[str]


RULES = (
    "Write Vietnamese with full diacritics. List every ingredient as its own item (split 'hành tím, tỏi' into two). "
    "Units: only pcs, g, kg, ml, l, pack, bunch, bulb; convert spoons and cups to g or ml. Never mention calories, "
    "nutrients or health benefits."
)


def load(name: str) -> list[dict[str, Any]]:
    path = DIR / name
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else []


def save(name: str, rows: list[dict[str, Any]]) -> None:
    (DIR / name).write_text(
        json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8"
    )


async def ask(prompt: str, schema: type[Any]) -> Any:
    """One call, waited out when the free tier is overloaded (503 for minutes at a time, seen 2026-12-19); a 429
    (quota) is raised at once."""
    for wait in (30, 60, 120, 240, None):
        try:
            reply = await gemini.ask_json(
                gemini.client(), settings.gemini_model, prompt, None, schema
            )
            break
        except APIError as e:
            if wait is None or not gemini.is_overloaded(e):
                raise
            print(f"  overloaded, waiting {wait} s", flush=True)
            await asyncio.sleep(wait)
    await asyncio.sleep(PAUSE)
    return reply


async def enrich(src: str, out: str, prompt_of: Any) -> None:
    raw = load(src)
    done = load(out)
    have = {d["key"] for d in done}
    todo = [r for r in raw if r["source_id"] not in have]
    print(f"{out}: {len(done)} done, {len(todo)} to go", flush=True)
    for i in range(0, len(todo), BATCH):
        batch = todo[i : i + BATCH]
        try:
            reply: Dishes = await ask(prompt_of(batch), Dishes)
        except (
            APIError,
            ValidationError,
            ValueError,
        ) as e:  # 429 or a bad reply: keep what is done, run again later
            print("  stopped:", type(e).__name__, str(e)[:200])
            break
        keys = {r["source_id"] for r in batch}
        done += [
            d.model_dump() for d in reply.dishes if d.key in keys and d.key not in have
        ]
        have |= keys
        save(out, done)
        print(f"  {len(done)} done", flush=True)


def mealdb_prompt(batch: list[dict[str, Any]]) -> str:
    items = [
        {
            "key": r["source_id"],
            "name": r["name"],
            "area": r["area"],
            "ingredients": [
                f"{i['measure']} {i['raw']}".strip() for i in r["ingredients"]
            ],
            "steps": r["steps"],
        }
        for r in batch
    ]
    return (
        "Translate these recipes into Vietnamese for a home-cooking app. Keep the dish, its quantities and its steps; "
        f"steps may be merged or shortened but not invented. Keep each key. {RULES}\n"
        + json.dumps(items, ensure_ascii=False)
    )


def bhx_prompt(batch: list[dict[str, Any]]) -> str:
    items = [
        {
            "key": r["source_id"],
            "name": r["name"],
            "servings": r["servings"],
            "minutes": (r["prep_minutes"] or 0) + (r["cook_minutes"] or 0) or None,
            "ingredients": [i["raw"] for i in r["ingredients"]],
        }
        for r in batch
    ]
    return (
        "These are Vietnamese recipes. Give each its short dish name (e.g. 'Sườn xào chua ngọt', not 'Cách làm ...' and no praise words). For each, split the ingredient lines into separate foods with quantity, unit "
        "and grams (guess common amounts for the servings when a line gives none, e.g. 'Gia vị: muối, đường' -> "
        f"a few grams each). Give the English name, a short description, difficulty, equipment and styles. Leave steps "
        f"as an empty list. Keep each key. {RULES}\n"
        + json.dumps(items, ensure_ascii=False)
    )


async def generate(count: int) -> None:
    names_file = "gemini_vn_names.json"
    taken = [
        d["name"] for d in load("bhx_vi.json")
    ]  # the Vietnamese dishes; TheMealDB's are deduplicated on import
    names: list[str] = [n["name"] for n in load(names_file)]
    while len(names) < count:
        reply: Names = await ask(
            f"List {min(50, count - len(names))} different everyday Vietnamese home-cooked dishes (all regions: canh, "
            "kho, xào, luộc, hấp, chiên, nướng, gỏi, bún, cháo, chè, món chay). Vietnamese names with diacritics only. "
            "None of these, nor variants of them:\n"
            + json.dumps(taken + names, ensure_ascii=False),
            Names,
        )
        low = {n.lower() for n in taken + names}
        names += [n for n in dict.fromkeys(reply.names) if n.lower() not in low][
            : count - len(names)
        ]
        save(
            names_file,
            [{"name": n, "source_id": f"g{i:03d}"} for i, n in enumerate(names)],
        )
    await enrich(
        names_file,
        "gemini_vn.json",
        lambda batch: (
            "Write a complete, ordinary home recipe for each Vietnamese dish below, for a home-cooking app: "
            "ingredients with quantities for the servings, and clear steps. Keep each key and the dish name. "
            f"{RULES}\n"
            + json.dumps(
                [{"key": r["source_id"], "name": r["name"]} for r in batch],
                ensure_ascii=False,
            )
        ),
    )


async def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("task", choices=["mealdb", "bhx", "generate"])
    ap.add_argument("--count", type=int, default=200)
    a = ap.parse_args()
    if not settings.gemini_api_key:
        raise SystemExit("GEMINI_API_KEY is not set")
    if a.task == "mealdb":
        await enrich("mealdb.json", "mealdb_vi.json", mealdb_prompt)
    elif a.task == "bhx":
        await enrich("bhx.json", "bhx_vi.json", bhx_prompt)
    else:
        await generate(a.count)


if __name__ == "__main__":
    asyncio.run(main())
