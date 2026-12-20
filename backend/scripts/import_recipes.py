"""Load the recipes of backend/data/recipes/ (scripts.crawl_recipes, then scripts.enrich_recipes) into `recipes`.

Run from backend/:  uv run python -m scripts.import_recipes [--dry-run]
Re-running replaces every imported recipe; the seeded ones (source 'seed') stay. When two sources give the same
dish name, Bách hoá Xanh wins over Gemini, Gemini over TheMealDB. Each ingredient is tied to a catalogue food when
its Vietnamese name starts with one, and to a USDA FoodData Central row when one names the same food; the
nutrition of a serving is summed from those rows (never from the LLM, root CLAUDE.md rule 4.1).
"""

import argparse
import asyncio
import json
from decimal import Decimal
from pathlib import Path
from typing import Any

from sqlalchemy import delete, select

from app.core.db import SessionLocal
from app.core.models import advisory, inventory
from app.modules.advisory.domain import meals
from app.modules.advisory.domain.shelf_life import plain
from app.modules.advisory.infrastructure.meal_repository import SqlMealRepository

DIR = Path(__file__).resolve().parent.parent / "data" / "recipes"
# Looser than the meal log's 0.55: long USDA descriptions score low on trigrams. Correctness comes from the two word
# checks in same_row (measured 2026-12-19 on 450 names: 298 rows at 0.55, 326 here, 25 of 25 sampled pairs right)
MIN_SIMILARITY = 0.3

# Vietnamese names that mean a catalogue food (scripts.seed_data FOODS), longest first when matching
CATALOGUE_VI = {
    "Tomato": ["cà chua"], "Cucumber": ["dưa leo", "dưa chuột"], "Eggplant": ["cà tím"], "Bitter melon": ["khổ qua", "mướp đắng"],
    "Banana": ["chuối"], "Orange": ["cam"], "Papaya": ["đu đủ"], "Bok choy": ["cải thìa", "cải bẹ trắng"], "Garlic": ["tỏi"],
    "Milk": ["sữa tươi"], "Eggs": ["trứng gà", "trứng"], "Beef": ["thịt bò", "bắp bò", "nạm bò", "gân bò"], "Salmon": ["cá hồi"],
    "Rice": ["gạo"], "Pasta": ["mì ý", "nui"], "Mango": ["xoài"], "Yogurt": ["sữa chua"], "Shrimp": ["tôm"],
    "Bell pepper": ["ớt chuông"], "Chicken": ["thịt gà", "đùi gà", "ức gà", "cánh gà", "gà"], "Potato": ["khoai tây"],
    "Onion": ["hành tây"], "Carrot": ["cà rốt"],
}  # fmt: skip


def catalogue_of(name: str, ids: dict[str, Any]) -> Any:
    """The catalogue food whose Vietnamese name the ingredient starts with ("thịt bò xay" -> Beef), else None."""
    key = " ".join(name.lower().split())
    pairs = sorted(
        ((vi, food) for food, vis in CATALOGUE_VI.items() for vi in vis),
        key=lambda p: -len(p[0]),
    )
    return next(
        (ids.get(food) for vi, food in pairs if key == vi or key.startswith(vi + " ")),
        None,
    )


def same_row(query: str, description: str) -> bool:
    """same_food, and the head before the first comma names the same food too: "Milk, whole" is not "Yogurt, plain,
    whole milk", which holds both words."""
    return meals.same_food(query, description) and meals.same_food(
        query.split(",")[0], description.split(",")[0]
    )


def load(name: str) -> list[dict[str, Any]]:
    path = DIR / name
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else []


def merged() -> list[dict[str, Any]]:
    """Every enriched dish with its source fields, deduplicated by name (case and diacritics ignored)."""
    raw = {
        (r["source"], r["source_id"]): r
        for f in ("bhx.json", "mealdb.json")
        for r in load(f)
    }
    out: dict[str, dict[str, Any]] = {}
    for file, source in (
        ("bhx_vi.json", "bachhoaxanh"),
        ("gemini_vn.json", "gemini"),
        ("mealdb_vi.json", "themealdb"),
    ):
        for d in load(file):
            r = raw.get((source, d["key"]), {})
            dish = {
                **d,
                "source": source,
                "source_url": r.get("source_url"),
                "image_url": r.get("image_url"),
            }
            if (
                source == "bachhoaxanh"
            ):  # the site's own steps and times, Gemini only split the ingredient lines
                dish["steps"] = r.get("steps") or d["steps"]
                dish["servings"] = r.get("servings") or d["servings"]
                dish["prep_minutes"] = (r.get("prep_minutes") or 0) + (
                    r.get("cook_minutes") or 0
                ) or d["prep_minutes"]
            if dish["steps"] and dish["ingredients"]:
                out.setdefault(plain(dish["name"]).lower().strip(), dish)
    return list(out.values())


MIN_COVER = 0.8  # share of an ingredient list's grams that must have a USDA row with energy, or no figures at all
MAX_FAT = 50.0  # grams of oil / fat per serving above which it is frying oil, mostly not eaten: no figures
FATS = ("oil", "shortening", "lard", "fat")
MAX_SERVING_GRAMS = 1000.0  # a serving heavier than this means the source's serving count does not fit its amounts


def serving_facts(
    items: list[tuple[float | None, Any]], servings: int
) -> dict[str, Any] | None:
    """One serving's nutrients from (grams, USDA row or None) per ingredient; water (no USDA name) is left out before
    calling. None when the rows with energy cover less than MIN_COVER of the grams (some Foundation rows list no
    energy, so a sum would silently miss it), when the dish is fried in more fat than anyone eats, or when a serving
    weighs more than anyone eats (the serving count is wrong)."""
    parts, matched, total, fat = [], 0.0, 0.0, 0.0
    for grams, row in items:
        if not grams:
            continue
        total += grams
        if row is not None and "energy_kcal" in row.nutrients:
            matched += grams
            parts.append(meals.portion(row.nutrients, grams / servings))
        if row is not None and row.description.split(",")[0].strip().lower() in FATS:
            fat += grams
    if not total or matched / total < MIN_COVER or fat / servings > MAX_FAT or total / servings > MAX_SERVING_GRAMS:
        return None
    return {
        "per_serving": meals.total(parts),
        "matched_grams": round(matched, 1),
        "total_grams": round(total, 1),
    }


async def nutrition(
    repo: SqlMealRepository, dish: dict[str, Any], cache: dict[str, Any]
) -> tuple[dict[str, Any] | None, list[int | None]]:
    """One serving's nutrients (serving_facts) and the USDA row of each ingredient."""
    rows = []
    for ing in dish["ingredients"]:
        name = ing["usda_name"].strip()
        if name and name not in cache:
            cache[name] = next(
                (
                    f
                    for f in await repo.closest(name, 10, MIN_SIMILARITY)
                    if same_row(name, f.description)
                ),
                None,
            )
        rows.append(cache.get(name) if name else None)
    items = [
        (ing["grams"], row)
        for ing, row in zip(dish["ingredients"], rows, strict=True)
        if ing["usda_name"].strip()
    ]
    return serving_facts(items, dish["servings"]), [
        r.fdc_id if r else None for r in rows
    ]


async def main(dry_run: bool) -> None:
    dishes = merged()
    async with SessionLocal() as db:
        ids = {f.name: f.id for f in await db.scalars(select(inventory.FoodItem))}
        seeded = {
            plain(n).lower()
            for n in await db.scalars(
                select(advisory.Recipe.name).where(advisory.Recipe.source == "seed")
            )
        }
        await db.execute(
            delete(advisory.Recipe).where(advisory.Recipe.source != "seed")
        )
        repo = SqlMealRepository(db)
        cache: dict[str, Any] = {}
        counts: dict[str, int] = {}
        with_nutrition = tied = 0
        for d in dishes:
            if plain(d["name"]).lower().strip() in seeded:
                continue
            facts, fdc_ids = await nutrition(repo, d, cache)
            recipe = advisory.Recipe(
                name=d["name"][:160], name_en=d["name_en"][:160], description=d["description"], prep_time_minutes=d["prep_minutes"],
                difficulty=d["difficulty"], required_equipment=d["equipment"], styles=d["styles"], base_servings=d["servings"],
                instructions=d["steps"], source=d["source"], source_url=d["source_url"], image_url=d["image_url"], nutrition=facts,
            )  # fmt: skip
            db.add(recipe)
            await db.flush()
            used = set()  # one row per catalogue food and recipe (uq_recipe_ingredients_recipe_food)
            for ing, fdc_id in zip(d["ingredients"], fdc_ids, strict=True):
                food = None if ing["staple"] else catalogue_of(ing["name"], ids)
                food = None if food in used else food
                used.add(food)
                tied += food is not None
                db.add(advisory.RecipeIngredient(
                    recipe_id=recipe.id, food_item_id=food, name=ing["name"][:120], staple=ing["staple"], fdc_id=fdc_id, unit=ing["unit"],
                    quantity=Decimal(str(round(ing["quantity"], 2))) if ing["quantity"] is not None else None,
                    grams=Decimal(str(round(ing["grams"], 1))) if ing["grams"] is not None else None,
                ))  # fmt: skip
            counts[d["source"]] = counts.get(d["source"], 0) + 1
            with_nutrition += facts is not None
        print(
            f"recipes: {counts}, total {sum(counts.values())}; with nutrition {with_nutrition}; ingredients tied to the catalogue {tied}"
        )
        if dry_run:
            await db.rollback()
            print("dry run: nothing written")
        else:
            await db.commit()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    asyncio.run(main(ap.parse_args().dry_run))
