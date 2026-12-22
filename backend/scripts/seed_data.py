"""Seed a local dev database with one demo user, storage, a 23-food catalogue, 8 stock entries and 9 recipes.

Run from backend/:  uv run python -m scripts.seed_data
Safe to re-run: rows that already exist (matched by unique name or email) are left alone. Then prints the tables
in the public schema with their row counts.
"""

import asyncio
from datetime import date, timedelta
from decimal import Decimal

from sqlalchemy import delete, select, text

from app.core.db import SessionLocal, engine
from app.core.models import advisory, identity, inventory
from app.core.security import hash_password
from app.modules.inventory.domain.rules import DEFAULT_STORAGE

DEMO_EMAIL = "demo@example.com"
DEMO_PASSWORD = "demo1234"  # dev only: the seed account for local testing, never deployed

CATEGORIES = ["Vegetables", "Fruit", "Meat", "Seafood", "Dairy & Eggs", "Dry Goods"]

# name, category, unit, freshness classifier supports it, shelf life in days.
# shortcut: sample shelf lives; advisory-3.3a replaces them with USDA FoodKeeper values per zone
FOODS = [
    ("Tomato", "Vegetables", "pcs", True, 7),
    ("Cucumber", "Vegetables", "pcs", True, 7),
    ("Eggplant", "Vegetables", "pcs", True, 7),
    ("Bitter melon", "Vegetables", "pcs", True, 5),
    ("Banana", "Fruit", "pcs", True, 5),
    ("Orange", "Fruit", "pcs", True, 21),
    ("Papaya", "Fruit", "pcs", True, 5),
    ("Bok choy", "Vegetables", "bunch", False, 4),
    ("Garlic", "Vegetables", "bulb", False, 90),
    ("Milk", "Dairy & Eggs", "l", False, 7),
    ("Eggs", "Dairy & Eggs", "pcs", False, 28),
    ("Beef", "Meat", "g", False, 120),
    ("Salmon", "Seafood", "g", False, 2),
    ("Rice", "Dry Goods", "kg", False, 365),
    ("Pasta", "Dry Goods", "g", False, 365),
    ("Mango", "Fruit", "pcs", False, 5),
    ("Yogurt", "Dairy & Eggs", "g", False, 14),
    ("Shrimp", "Seafood", "g", False, 2),
    ("Bell pepper", "Vegetables", "pcs", False, 7),
    ("Chicken", "Meat", "g", False, 2),
    ("Potato", "Vegetables", "kg", False, 21),
    ("Onion", "Vegetables", "pcs", False, 30),
    ("Carrot", "Vegetables", "pcs", False, 21),
]

# food, section, quantity, freshness, bought N days ago
STOCK = [
    ("Tomato", "Crisper Drawer", "4", "Semi-Fresh", 5),
    ("Cucumber", "Crisper Drawer", "2", "Fresh", 1),
    ("Eggplant", "Crisper Drawer", "1", "Rotten", 9),
    ("Milk", "Upper Shelf", "1", "Fresh", 2),
    ("Eggs", "Upper Shelf", "10", "Fresh", 4),
    ("Beef", "Freezer", "500", "Fresh", 10),
    ("Rice", "Dry Rack", "2", "Fresh", 30),
    ("Banana", "Dry Rack", "3", "Semi-Fresh", 4),
]

# name, minutes, difficulty, equipment (any one is enough), styles, base servings, ingredients (food, quantity, unit),
# steps. The 9 dishes the Recipe Wizard had in frontend/src/lib/recipes.ts, now served by POST /recipes/suggest
RECIPES = [
    ("Tomato and bok choy egg drop soup", 15, "easy", ["hob", "pan"], ["quick", "soup", "light"], 2,
     [("Tomato", "2", "pcs"), ("Bok choy", "1", "bunch"), ("Eggs", "2", "pcs")],
     ["Simmer chopped tomatoes 5 min", "Add bok choy, then pour in beaten eggs", "Season and serve hot"]),
    ("Garlic bok choy stir-fry", 10, "easy", ["pan", "hob"], ["quick", "stirfry", "light"], 2,
     [("Bok choy", "1", "bunch"), ("Garlic", "1", "bulb")],
     ["Fry sliced garlic until golden", "Toss in bok choy for 3 min", "Splash of soy sauce, serve"]),
    ("Tomato rice bowl with fried egg", 20, "easy", ["ricecooker", "pan"], ["light"], 2,
     [("Tomato", "2", "pcs"), ("Eggs", "2", "pcs"), ("Rice", "0.3", "kg"), ("Onion", "1", "pcs")],
     ["Cook rice with diced tomatoes and onion", "Fry an egg per bowl", "Top the rice, add pepper"]),
    ("Banana pancakes", 15, "easy", ["pan"], ["quick", "snack"], 2,
     [("Banana", "2", "pcs"), ("Eggs", "2", "pcs"), ("Milk", "0.1", "l")],
     ["Mash bananas with eggs and milk", "Cook small rounds 2 min a side", "Serve warm"]),
    ("Air-fried salmon with garlic", 18, "medium", ["airfryer", "oven"], ["light", "quick"], 2,
     [("Salmon", "300", "g"), ("Carrot", "2", "pcs"), ("Garlic", "1", "bulb")],
     ["Thaw the salmon in the fridge first", "Air-fry salmon and carrot sticks 12 min", "Finish with crushed garlic"]),
    ("Chicken and potato braise", 40, "medium", ["hob", "pan"], ["stirfry"], 4,
     [("Chicken", "500", "g"), ("Potato", "0.5", "kg"), ("Onion", "1", "pcs"), ("Carrot", "2", "pcs")],
     ["Brown the chicken", "Add vegetables and a cup of water", "Simmer covered 30 min"]),
    ("Mango yogurt cup", 5, "easy", [], ["snack", "quick", "light"], 1,
     [("Mango", "1", "pcs"), ("Yogurt", "150", "g")],
     ["Dice the mango", "Layer with yogurt", "Chill or eat straight away"]),
    ("Steamed eggs with shrimp", 15, "easy", ["steamer", "microwave", "ricecooker"], ["light", "quick", "soup"], 2,
     [("Eggs", "3", "pcs"), ("Shrimp", "100", "g")],
     ["Whisk eggs with an equal amount of water", "Lay shrimp on top", "Steam 10 min until just set"]),
    ("Beef and bell pepper stir-fry", 15, "easy", ["pan", "hob"], ["stirfry", "quick"], 2,
     [("Beef", "300", "g"), ("Bell pepper", "2", "pcs"), ("Onion", "1", "pcs"), ("Garlic", "1", "bulb")],
     ["Slice beef thin, sear on high heat", "Add peppers and onion for 3 min", "Season with garlic and soy"]),
]


async def seed() -> None:
    async with SessionLocal() as db, db.begin():
        categories = {c.name: c for c in (await db.scalars(select(inventory.FoodCategory))).all()}
        for name in CATEGORIES:
            if name not in categories:
                categories[name] = inventory.FoodCategory(name=name)
                db.add(categories[name])
        await db.flush()

        foods = {f.name: f for f in (await db.scalars(select(inventory.FoodItem))).all()}
        for name, category, unit, supported, days in FOODS:
            if name not in foods:
                foods[name] = inventory.FoodItem(
                    name=name,
                    category_id=categories[category].id,
                    default_unit=unit,
                    freshness_supported=supported,
                    default_shelf_life_days=days,
                )
                db.add(foods[name])
        await db.flush()

        existing = {r.name: r for r in (await db.scalars(select(advisory.Recipe))).all()}
        for name, minutes, difficulty, equipment, styles, servings, ingredients, steps in RECIPES:
            recipe = existing.get(name)
            if recipe is None:
                recipe = advisory.Recipe(name=name, prep_time_minutes=minutes, difficulty=difficulty)
                db.add(recipe)
            # Re-running refreshes every field and the ingredient list, so catalogue edits here reach the database
            recipe.prep_time_minutes, recipe.difficulty = minutes, difficulty
            recipe.required_equipment, recipe.styles, recipe.base_servings, recipe.instructions = equipment, styles, servings, steps
            await db.flush()
            await db.execute(delete(advisory.RecipeIngredient).where(advisory.RecipeIngredient.recipe_id == recipe.id))
            for food, quantity, unit in ingredients:
                db.add(advisory.RecipeIngredient(recipe_id=recipe.id, food_item_id=foods[food].id, name=food, quantity=Decimal(quantity), unit=unit))

        if await db.scalar(select(identity.User).where(identity.User.email == DEMO_EMAIL)):
            return  # the demo user and its kitchen are already there
        household = identity.Household(name="Demo kitchen", invite_code="DEMO42", kitchen={"equipment": ["pan", "hob", "microwave", "ricecooker"], "household_size": 2})
        db.add(household)
        await db.flush()
        user = identity.User(
            household_id=household.id,
            household_role="owner",
            full_name="Demo User",
            email=DEMO_EMAIL,
            onboarded=True,  # shared demo: straight to the kitchen
            kitchen_profile={"diet": []},
        )
        db.add(user)
        await db.flush()
        # Verified: the shared demo account never waits for a mailed code
        db.add(identity.AuthIdentity(
            user_id=user.id, provider="password", subject=DEMO_EMAIL, email=DEMO_EMAIL, email_verified=True,
            password_hash=hash_password(DEMO_PASSWORD),
        ))  # fmt: skip

        sections: dict[str, inventory.StorageSection] = {}
        for loc_name, loc_type, loc_sections in DEFAULT_STORAGE:  # the same fridge and pantry a new account gets
            location = inventory.StorageLocation(household_id=household.id, name=loc_name, storage_type=loc_type)
            db.add(location)
            await db.flush()
            for sec_name, temperature in loc_sections:
                sections[sec_name] = inventory.StorageSection(
                    storage_location_id=location.id, name=sec_name, temperature=temperature
                )
                db.add(sections[sec_name])
        await db.flush()

        today = date.today()
        for food, section, quantity, freshness, age in STOCK:
            bought = today - timedelta(days=age)
            item = foods[food]
            db.add(
                inventory.InventoryEntry(
                    household_id=household.id,
                    user_id=user.id,
                    food_item_id=item.id,
                    storage_section_id=sections[section].id,
                    quantity=Decimal(quantity),
                    unit=item.default_unit,
                    purchase_date=bought,
                    expiry_date=bought + timedelta(days=item.default_shelf_life_days or 0),
                    freshness_state=freshness,
                )
            )


async def report() -> None:
    async with engine.connect() as conn:
        names = (
            await conn.execute(
                text("SELECT table_name FROM information_schema.tables WHERE table_schema = 'public' ORDER BY table_name")
            )
        ).scalars().all()
        print(f"{len(names)} tables in public:")
        for name in names:
            # Names come from information_schema, not from input; quoted as identifiers
            rows = await conn.scalar(text(f'SELECT count(*) FROM "{name}"'))
            print(f"  {name:<24} {rows} rows")
        vector = await conn.scalar(text("SELECT extversion FROM pg_extension WHERE extname = 'vector'"))
        print(f"pgvector extension: {vector}")


async def main() -> None:
    await seed()
    await report()
    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
