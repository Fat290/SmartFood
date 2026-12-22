"""Build "Bếp nhà Nguyễn": ten people sharing one kitchen with about three months of use behind them (user request
2026-12-22). Food is bought every few days, then used up or thrown away (less of it thrown away as the weeks go by),
with freshness checks on the foods the classifier knows. The shared menu comes from the recipe library. It records
who cooked each meal and each person's portion of it, meals eaten out, snacks, reminders, a shopping list, everyone's
profile and body data, and the menu of the coming week.

Run from backend/ once the recipe library is imported:  uv run python -m scripts.seed_family
On the server:  docker compose -f docker-compose.prod.yml exec backend python -m scripts.seed_family
Each run wipes and rebuilds this kitchen and its ten accounts' data (stock, records, shopping list, menu, meals,
reminders, cook ideas, body data), dated back from today; their scans and chats stay. It stops before any change when
someone else lives in the kitchen. Every account signs in with the demo password. No AI is called.
"""

import asyncio
import random
import uuid
from datetime import date, datetime, timedelta
from decimal import ROUND_HALF_UP, Decimal
from typing import Any

import httpx
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import SessionLocal, engine
from app.core.models import advisory, identity, inventory, notification
from app.core.security import create_access_token, hash_password
from app.main import app
from app.modules.advisory.application import use_cases
from app.modules.advisory.domain import cook, plan
from app.modules.advisory.domain import notifications as notify
from app.modules.advisory.infrastructure.cook_repository import ingredient_json
from app.modules.advisory.infrastructure.meal_repository import SqlMealRepository
from app.modules.advisory.infrastructure.repository import SqlAdvisoryRepository
from app.modules.advisory.interfaces.meal_schemas import MealIngredientIn
from app.modules.advisory.interfaces.meals_router import add_meal
from app.modules.advisory.interfaces.plan_router import _log_portion
from app.modules.inventory.infrastructure.repository import (
    SqlEntryRepository,
    SqlStorageRepository,
)
from scripts.seed_data import DEMO_PASSWORD
from scripts.seed_demo import FOOD, MEALS, USDA, at, cart

KITCHEN, CODE = "Bếp nhà Nguyễn", "NGUYEN"
DAYS = 90  # of history before today
OWNER = 3  # Hà runs the kitchen

# name, body (cm, kg, born, sex, activity) or None (under 18), own profile, portions they take, how often they log a
# meal, how often they cook, out at weekday breakfast and lunch (work or school)
FAMILY: list[tuple[str, tuple[int, float, int, str, str] | None, dict[str, Any], tuple[float, ...], float, int, bool]] = [
    ("Nguyễn Văn Hùng", (168, 66.0, 1956, "male", "light"), {"goals": ["Ăn ít muối"], "tastes": ["soup"], "daily_kcal_target": 1900}, (1, 1, 1.5), 0.75, 1, False),
    ("Lê Thị Mai", (155, 52.0, 1959, "female", "light"), {"tastes": ["soup", "light"]}, (0.5, 1, 1), 0.7, 5, False),
    ("Nguyễn Minh Tuấn", (172, 74.5, 1984, "male", "moderate"), {"goals": ["Giảm cân"], "daily_kcal_target": 2100}, (1, 1.5, 2), 0.85, 2, True),
    ("Trần Thu Hà", (158, 53.0, 1987, "female", "moderate"), {"goals": ["Ăn nhiều rau hơn"], "allergies": ["đậu phộng"], "daily_kcal_target": 1700}, (0.5, 1, 1), 0.95, 6, True),
    ("Nguyễn Minh Đức", (175, 70.0, 1990, "male", "active"), {"goals": ["Nhiều đạm hơn"], "tastes": ["stirfry"], "daily_kcal_target": 2600}, (1, 1.5, 2), 0.6, 2, True),
    ("Phạm Ngọc Lan", (160, 50.0, 1992, "female", "light"), {"diet": ["Không ăn nội tạng"], "tastes": ["quick"]}, (0.5, 1, 1), 0.9, 3, True),
    ("Nguyễn Gia Huy", (170, 61.0, 2007, "male", "active"), {"tastes": ["stirfry", "quick"]}, (1, 1.5, 2), 0.5, 1, True),
    ("Nguyễn Khánh Linh", None, {"tastes": ["snack"]}, (0.5, 1, 1), 0.8, 1, True),
    ("Nguyễn Bảo An", None, {"allergies": ["Tôm"]}, (0.5, 1), 0.65, 0, True),
    ("Nguyễn Minh Khôi", None, {}, (0.5, 1, 1), 0.55, 0, True),
]  # fmt: skip
EMAILS = [f"nha{i:02d}@example.com" for i in range(1, len(FAMILY) + 1)]
TOOLS = {"equipment": ["pan", "hob", "ricecooker", "microwave", "steamer", "airfryer"], "household_size": len(FAMILY)}

# What the family buys: name, section, quantity, unit, days it takes them to use it, days it keeps, chance it spoils
# first, chance it is in a shop. The names are seed_demo's: FOOD maps them to the catalogue
GROCERIES = [
    ("Cà chua", "Crisper Drawer", "10", "pcs", 4, 7, 0.15, 0.8, "Vegetables"),
    ("Dưa leo", "Crisper Drawer", "6", "pcs", 4, 7, 0.1, 0.5, "Vegetables"),
    ("Cải thìa", "Crisper Drawer", "3", "bunch", 2, 4, 0.25, 0.6, "Vegetables"),
    ("Rau muống", "Crisper Drawer", "3", "bunch", 1, 3, 0.25, 0.7, "Vegetables"),
    ("Xà lách", "Crisper Drawer", "2", "bunch", 2, 4, 0.3, 0.4, "Vegetables"),
    ("Giá đỗ", "Crisper Drawer", "400", "g", 1, 2, 0.35, 0.3, "Vegetables"),
    ("Nấm rơm", "Crisper Drawer", "300", "g", 2, 3, 0.3, 0.3, "Vegetables"),
    ("Cà rốt", "Crisper Drawer", "8", "pcs", 6, 21, 0.05, 0.4, "Vegetables"),
    ("Khổ qua", "Crisper Drawer", "3", "pcs", 3, 5, 0.15, 0.25, "Vegetables"),
    ("Cà tím", "Crisper Drawer", "3", "pcs", 3, 7, 0.12, 0.25, "Vegetables"),
    ("Ớt chuông", "Crisper Drawer", "4", "pcs", 4, 7, 0.1, 0.25, "Vegetables"),
    ("Bông cải xanh", "Crisper Drawer", "2", "pcs", 3, 5, 0.2, 0.3, "Vegetables"),
    ("Hành lá", "Crisper Drawer", "2", "bunch", 3, 5, 0.2, 0.5, "Vegetables"),
    ("Cam", "Crisper Drawer", "10", "pcs", 6, 21, 0.05, 0.5, "Fruit"),
    ("Táo", "Crisper Drawer", "8", "pcs", 6, 20, 0.05, 0.3, "Fruit"),
    ("Dâu tây", "Crisper Drawer", "1", "pack", 2, 3, 0.4, 0.15, "Fruit"),
    ("Chuối", "Dry Rack", "12", "pcs", 4, 5, 0.2, 0.5, "Fruit"),
    ("Xoài", "Dry Rack", "5", "pcs", 3, 5, 0.2, 0.3, "Fruit"),
    ("Đu đủ", "Upper Shelf", "1", "pcs", 3, 5, 0.25, 0.25, "Fruit"),
    ("Thịt gà", "Upper Shelf", "1200", "g", 2, 2, 0.1, 0.5, "Meat"),
    ("Thịt bằm", "Upper Shelf", "500", "g", 1, 2, 0.1, 0.3, "Meat"),
    ("Cá hồi", "Upper Shelf", "500", "g", 1, 2, 0.1, 0.15, "Seafood"),
    ("Thịt heo", "Freezer", "1000", "g", 3, 100, 0.02, 0.6, "Meat"),
    ("Thịt bò", "Freezer", "600", "g", 4, 110, 0.02, 0.4, "Meat"),
    ("Cá basa", "Freezer", "800", "g", 4, 84, 0.02, 0.3, "Seafood"),
    ("Tôm", "Freezer", "500", "g", 4, 84, 0.02, 0.3, "Seafood"),
    ("Trứng gà", "Upper Shelf", "30", "pcs", 5, 23, 0.03, 0.5, "Dairy & Eggs"),
    ("Sữa chua", "Upper Shelf", "1000", "g", 4, 14, 0.05, 0.4, "Dairy & Eggs"),
    ("Đậu hũ", "Upper Shelf", "4", "pcs", 2, 4, 0.15, 0.4, "Other"),
    ("Sữa tươi", "Door Shelf", "4", "l", 3, 7, 0.08, 0.7, "Dairy & Eggs"),
    ("Gạo", "Dry Rack", "10", "kg", 12, 345, 0.0, 0.15, "Dry Goods"),
    ("Bánh mì", "Dry Rack", "10", "pcs", 1, 2, 0.15, 0.4, "Dry Goods"),
    ("Khoai tây", "Dry Rack", "2", "kg", 7, 14, 0.08, 0.2, "Vegetables"),
    ("Hành tây", "Dry Rack", "6", "pcs", 7, 21, 0.05, 0.25, "Vegetables"),
    ("Tỏi", "Dry Rack", "5", "bulb", 12, 81, 0.02, 0.2, "Vegetables"),
    ("Nước mắm", "Dry Rack", "1000", "ml", 30, 300, 0.0, 0.05, "Dry Goods"),
]  # fmt: skip
WHOLE = {"pcs", "bunch", "bulb", "pack"}  # counted in whole pieces

SLOTS = {"breakfast": "06:45", "lunch": "11:30", "dinner": "18:30"}  # when the meal is cooked
HOME = {"breakfast": 0.6, "lunch": 0.4, "dinner": 0.95}  # chance a weekday meal is cooked at home; weekends 0.9


def kcal(r: Any) -> float:
    return float(((r.nutrition or {}).get("per_serving") or {}).get("energy_kcal", [0])[0])


def part(quantity: Decimal, unit: str, share: float) -> Decimal:
    step = Decimal(1) if unit in WHOLE else Decimal("0.01")
    return min(quantity, max(step, (quantity * Decimal(str(share))).quantize(step, ROUND_HALF_UP)))


async def accounts(db: AsyncSession) -> tuple[identity.Household, list[identity.User]]:
    """The kitchen and its ten people, made when missing; stops before any change when someone else lives there."""
    kitchen = await db.scalar(select(identity.Household).where(identity.Household.invite_code == CODE))
    if kitchen and await db.scalar(select(identity.User.id).where(identity.User.household_id == kitchen.id, identity.User.email.not_in(EMAILS)).limit(1)):
        raise SystemExit(f"Someone who is not one of {EMAILS[0]}..{EMAILS[-1]} lives in the kitchen {CODE}; nothing was changed")
    if kitchen is None:
        kitchen = identity.Household(name=KITCHEN, invite_code=CODE)
        db.add(kitchen)
        await db.flush()
        await SqlStorageRepository(db).create_default(kitchen.id)  # the fridge and pantry a new account gets
    kitchen.name, kitchen.kitchen, kitchen.created_at = KITCHEN, TOOLS, at(DAYS + 3, "20:00")
    people = []
    for i, ((name, _, profile, *_), email) in enumerate(zip(FAMILY, EMAILS, strict=True)):
        user = await db.scalar(select(identity.User).where(identity.User.email == email))
        if user is None:
            user = identity.User(full_name=name, email=email, household_id=kitchen.id)
            db.add(user)
            await db.flush()
            db.add(identity.AuthIdentity(
                user_id=user.id, provider="password", subject=email, email=email, email_verified=True, password_hash=hash_password(DEMO_PASSWORD),
            ))  # fmt: skip
        user.full_name, user.household_id, user.household_role = name, kitchen.id, "owner" if i == OWNER else "member"
        user.onboarded, user.kitchen_profile, user.created_at = True, profile, at(DAYS + 3 - i // 3, f"{20 + i % 3}:15")
        people.append(user)
    await db.flush()
    return kitchen, people


async def wipe(db: AsyncSession, kitchen: uuid.UUID, users: list[uuid.UUID]) -> None:
    # Entries take their records, state history, predictions and reminders with them (ON DELETE CASCADE)
    await db.execute(delete(inventory.InventoryEntry).where(inventory.InventoryEntry.household_id == kitchen))
    await db.execute(delete(inventory.ShoppingItem).where(inventory.ShoppingItem.household_id == kitchen))
    await db.execute(delete(advisory.MealLog).where(advisory.MealLog.user_id.in_(users)))
    await db.execute(delete(advisory.PlannedMeal).where(advisory.PlannedMeal.household_id == kitchen))
    for table in (advisory.CookIdea, advisory.CookPick, advisory.ShoppingIdea, notification.Notification, identity.BodyRow):
        await db.execute(delete(table).where(table.user_id.in_(users)))


async def stock(db: AsyncSession, kitchen: identity.Household, people: list[identity.User], rng: random.Random) -> None:
    """Every shop of the last DAYS days and what became of each food: used up, thrown away, or still in the kitchen."""
    foods = {f.name: f for f in (await db.scalars(select(inventory.FoodItem))).all()}
    sections = {
        s.name: s.id
        for s in await db.scalars(
            select(inventory.StorageSection)
            .join(inventory.StorageLocation, inventory.StorageSection.storage_location_id == inventory.StorageLocation.id)
            .where(inventory.StorageLocation.household_id == kitchen.id)
        )
    }
    adults = [p for p, f in zip(people, FAMILY, strict=True) if f[1]]
    today, checked = date.today(), list[inventory.InventoryEntry]()
    for ago in range(DAYS, -1, -1):
        if ago < DAYS and rng.random() > 0.4:  # a shop every two or three days
            continue
        buyer, clock = rng.choice(adults), f"{rng.randint(7, 19):02d}:{rng.randint(0, 59):02d}"
        for name, section, amount, unit, lasts, keeps, spoils, often, category in GROCERIES:
            if rng.random() >= often:
                continue
            item = foods.get(FOOD.get(name, ""))
            quantity, bought = Decimal(amount), at(ago, clock)
            row = inventory.InventoryEntry(
                id=uuid.uuid4(), household_id=kitchen.id, user_id=buyer.id, food_item_id=item.id if item else None,
                storage_section_id=sections[section], custom_name=name, custom_category=None if item else category, quantity=quantity, unit=unit,
                purchase_date=bought.date(), expiry_date=bought.date() + timedelta(days=keeps), created_at=bought,
            )  # fmt: skip
            db.add(row)
            await db.flush()  # before its records: the models have no relationship() to order the inserts by
            # What happens to it, in days after the shop: the family throws away less as the weeks go by
            states: list[tuple[int, str]] = [(0, "Fresh")]
            if rng.random() < spoils * (0.4 + 1.2 * ago / DAYS):
                end = keeps + rng.randint(0, 2)
                states += [(max(1, keeps - 1), "Semi-Fresh"), (max(1, end - rng.randint(0, 1)), "Rotten")]
                outcomes = [(rng.randint(1, end - 1), 0.5, False)] if end > 1 else []
                outcomes.append((end, 1.0, True))
            else:
                end = max(1, lasts + rng.randint(-1, 1))
                outcomes = [(max(1, end // 2), 0.5, False), (end, 1.0, False)] if end > 2 else [(end, 1.0, False)]
            left = quantity
            for after, share, thrown in outcomes:
                if after > ago or left == 0:  # still to come
                    continue
                taken = left if share == 1.0 else part(quantity, unit, share)
                when, who = at(ago - after, f"{rng.randint(11, 20):02d}:{rng.randint(0, 59):02d}"), rng.choice(adults if thrown else people)
                record = inventory.WasteRecord if thrown else inventory.UsageRecord
                db.add(record(
                    inventory_entry_id=row.id, user_id=who.id, quantity=taken, unit=unit, recorded_at=when,
                    reason=rng.choice(("Bị hỏng", "Quá hạn", None)) if thrown else None,
                ))  # fmt: skip
                left -= taken
                if left == 0:
                    row.status = "discarded" if thrown else "consumed"
            row.quantity = left
            # Freshness only from the classifier for the foods it knows, or set by a person (CLAUDE.md rule 1)
            if item and item.freshness_supported:
                for after, state in (s for s in states if s[0] <= ago):
                    when = at(ago - after, clock if after == 0 else {"Semi-Fresh": "08:30"}.get(state, "09:30"))
                    source = "scan" if after == 0 else rng.choice(("recheck", "user"))
                    db.add(inventory.FreshnessEvent(inventory_entry_id=row.id, user_id=(buyer if after == 0 else rng.choice(adults)).id, freshness_state=state, source=source, recorded_at=when))
                    row.freshness_state, row.freshness_checked_at = state, when
                checked.append(row)
            # The bell of every member: the day before its date, and once found spoiled
            for after, due in ((keeps - 1, notify.due(name, None, 1)), *((a, notify.due(name, "Rotten", None)) for a, s in states if s == "Rotten")):
                if due and 1 <= after <= ago and (row.status == "active" or after <= end):
                    for p in people:
                        db.add(notification.Notification(
                            user_id=p.id, inventory_entry_id=row.id, type=due.type, message=due.message, is_read=ago - after > 1 or rng.random() < 0.5,
                            scheduled_at=at(ago - after, "08:00"),
                        ))  # fmt: skip
    # Two foods still in the kitchen were checked again: one to use soon, one spoiled (the Fridge's warnings)
    old = sorted((r for r in checked if r.status == "active" and r.freshness_state == "Fresh" and r.purchase_date <= today - timedelta(days=2)), key=lambda r: r.purchase_date)
    for row, (state, source, ago, clock) in zip(old, [("Rotten", "recheck", 0, "07:50"), ("Semi-Fresh", "user", 1, "19:00")], strict=False):
        when = at(ago, clock)
        db.add(inventory.FreshnessEvent(inventory_entry_id=row.id, user_id=people[OWNER].id, freshness_state=state, source=source, recorded_at=when))
        row.freshness_state, row.freshness_checked_at = state, when
    cart(db, kitchen, people, foods)
    assert today == date.today(), "the run crossed midnight: run it again"


async def menu(db: AsyncSession, kitchen: identity.Household, people: list[identity.User], rng: random.Random) -> int:
    """The shared menu from the recipe library: three meals a day for DAYS days and the coming week, who cooked each,
    each person's portion (the app's own `_log_portion`), and what they ate out or between meals. Returns meals logged."""
    sides = ("sốt", "muối", "nước", "mứt", "siro", "kem", "sinh tố", "trà", "cách")  # sauces, pickles, drinks: not a meal
    recipes = [r for r in await SqlAdvisoryRepository(db).recipes() if r.source != "seed" and 150 <= kcal(r) <= 1000 and not r.name.lower().startswith(sides)]
    viet = [r for r in recipes if r.source != "themealdb"]
    recipes = viet if len(viet) >= 40 else recipes
    allergies = [(p.id, p.full_name, f[2].get("allergies", [])) for p, f in zip(people, FAMILY, strict=True)]
    safe = [r for r in recipes if not plan.allergic(cook.from_recipe(r), allergies)]
    risky = [r for r in recipes if r not in safe]
    mains = [r for r in safe if "snack" not in r.styles and kcal(r) >= 300]
    mornings = [r for r in safe if {"quick", "light", "snack"} & set(r.styles) and kcal(r) <= 650] or mains
    if len(mains) < 20:
        raise SystemExit(f"Only {len(mains)} library recipes fit a family meal: import the recipe library first (scripts.import_recipes)")
    starch = ("gạo", "cơm", "bún", "phở", "mì", "miến", "nui", "bánh", "xôi", "khoai")  # a dish eaten without rice
    have = set(await db.scalars(select(advisory.NutritionFood.fdc_id).where(advisory.NutritionFood.fdc_id.in_(USDA.values()))))
    meals = SqlMealRepository(db)
    cooks = [p for p, f in zip(people, FAMILY, strict=True) for _ in range(f[5])]
    adults = [p for p, f in zip(people, FAMILY, strict=True) if f[1]]
    now, recent, logged = datetime.now().astimezone(), list[str](), 0

    async def by_hand(user: identity.User, day: date, kind: str) -> None:
        dish, grams = rng.choice(MEALS[kind])
        parts = [MealIngredientIn(label=k, grams=g, fdc_id=USDA[k]) for k, g in grams.items() if USDA[k] in have]
        if parts:
            await add_meal(meals, user.id, day, dish, kind, parts)

    for ago in range(DAYS, -7, -1):
        day = date.today() - timedelta(days=ago)
        weekend = day.weekday() >= 5
        logs = [rng.random() < f[4] for f in FAMILY]  # who logs their meals today: a day is logged whole or not at all
        for slot, clock in SLOTS.items():
            done = at(ago, clock) + timedelta(hours=1) < now  # cooked by now
            away = [f[6] and not weekend and slot != "dinner" for f in FAMILY]
            if ago == -5 and slot == "dinner":  # a meal out, as a note on the menu
                db.add(advisory.PlannedMeal(household_id=kitchen.id, added_by=people[OWNER].id, day=day, slot=slot, name="Ăn ngoài", servings=len(people)))
                continue
            if rng.random() >= (0.9 if weekend else HOME[slot]) and not (ago == -3 and slot == "dinner"):
                for p, log in zip(people, logs, strict=True):  # nothing cooked: everyone eats out
                    if done and ago >= 0 and slot != "dinner" and log:
                        await by_hand(p, day, slot)
                        logged += 1
                continue
            if ago == -3 and slot == "dinner" and risky:
                recipe = risky[0]  # a coming dinner with an allergen: the menu warns who (user decision 2026-12-22)
            else:
                recipe = rng.choice([r for r in (mornings if slot == "breakfast" else mains) if r.name not in recent[-12:]])
            recent.append(recipe.name)
            eaters = [p for p, out in zip(people, away, strict=True) if not out and rng.random() < 0.9]
            dish = plan.scaled(cook.from_recipe(recipe), max(2, len(eaters)))
            cooked = done and ago >= 0
            chef = rng.choice([c for c in cooks if c in eaters] or cooks)
            row = advisory.PlannedMeal(
                id=uuid.uuid4(), household_id=kitchen.id, added_by=rng.choice(adults).id, day=day, slot=slot, name=dish.name[:120], style=dish.style,
                minutes=dish.minutes, servings=dish.servings, summary=dish.summary, ingredients=[ingredient_json(i) for i in dish.ingredients],
                steps=dish.steps, created_at=at(max(ago, 0) + rng.randint(1, 4), "21:00"),
                cooked_at=at(ago, clock) if cooked else None, cooked_by=chef.id if cooked else None,
            )  # fmt: skip
            db.add(row)
            if not cooked:
                continue
            for p, out, f, log in zip(people, away, FAMILY, logs, strict=True):
                if p in eaters and (p is chef or log):
                    portions = rng.choice(f[3])
                    logged += await _log_portion(db, p.id, row, portions)
                    if slot != "breakfast" and USDA["Cơm trắng"] in have and not any(w in i.name.lower() for i in recipe.ingredients for w in starch):
                        rice = [MealIngredientIn(label="Cơm trắng", grams=200 * portions, fdc_id=USDA["Cơm trắng"])]
                        await add_meal(meals, p.id, day, "Cơm trắng", slot, rice)  # rice with the dish, logged on its own
                        logged += 1
                elif out and log:  # at work or school
                    await by_hand(p, day, slot)
                    logged += 1
        if ago >= 0:
            for p, log in zip(people, logs, strict=True):
                if log and rng.random() < 0.35 and at(ago, "15:30") < now:
                    await by_hand(p, day, "snack")
                    logged += 1
    return logged


async def body(db: AsyncSession, people: list[identity.User]) -> None:
    for p, (_, data, *_) in zip(people, FAMILY, strict=True):
        if data:
            height, weight, born, sex, activity = data
            db.add(identity.BodyRow(user_id=p.id, height_cm=height, weight_kg=Decimal(str(weight)), birth_year=born, sex=sex, activity=activity))


async def check(people: list[identity.User]) -> None:
    """Storage times computed the way the app does, then a self-check of what each screen will read."""
    today = date.today()
    headers = {"Authorization": f"Bearer {create_access_token(people[OWNER].id)}"}
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://seed/api/v1", headers=headers, timeout=180) as api:

        async def call(method: str, path: str, **kw: Any) -> Any:
            r = await api.request(method, path, **kw)
            if r.is_error:
                raise RuntimeError(f"{method} {path}: {r.status_code} {r.text[:300]}")
            return r.json()

        await call("POST", "/advisory/predictions/calculate", json={"entry_ids": None})
        summary = await call("GET", "/inventory/summary")
        used, thrown = (sum(d[k] for d in summary["last_30_days"]) for k in ("used", "discarded"))
        assert summary["total_items"] > 10 and used > 50 and thrown > 3, (summary["total_items"], used, thrown)
        feed = await call("GET", "/inventory/activity")
        assert len(feed["members"]) == len(people), feed["members"]
        months = sorted({(today - timedelta(days=d)).strftime("%Y-%m") for d in range(0, DAYS + 1, 15)})
        waste = [(m, (await call("GET", "/inventory/report", params={"month": m}))["waste_rate"]) for m in months]
        week = await call("GET", "/cook/plan", params={"start": str(today), "end": str(today + timedelta(days=6))})
        assert week["meals"], "no coming meals on the menu"
        kcal_days = []
        for p in people:
            token = {"Authorization": f"Bearer {create_access_token(p.id)}"}
            got = await call("GET", "/meals/summary", params={"start": str(today - timedelta(days=61)), "end": str(today)}, headers=token)
            kcal_days += [d["kcal"] for d in got["days"] if d["kcal"]]
        average = sum(kcal_days) / len(kcal_days)
        assert len(kcal_days) > len(people) * 30 and 900 < average < 3500, (len(kcal_days), average)
        print(f"stock {summary['total_items']} (score {summary['freshness_score']}, {summary['expiring_soon_count']} expiring soon, {summary['rotten_count']} spoiled)")
        print(f"30 days: {used} used, {thrown} thrown away; waste rate by month {waste}")
        print(f"feed {len(feed['events'])} events in 7 days; coming week {len(week['meals'])} meals")
        print(f"62 days of meals: {len(kcal_days)} person-days logged, {average:.0f} kcal a day on average")


async def main() -> None:
    rng = random.Random(2026)  # the same three months on every run
    async with SessionLocal() as db, db.begin():
        kitchen, people = await accounts(db)
        await wipe(db, kitchen.id, [p.id for p in people])
        await body(db, people)
        await stock(db, kitchen, people, rng)
        logged = await menu(db, kitchen, people, rng)
        kitchen_id, members = kitchen.id, [(p.id, p.reminder_days_before) for p in people]
    async with SessionLocal() as db:
        # Today's reminders for this kitchen only and without Web Push, as seed_demo does
        for user_id, days in members:
            await use_cases.generate_notifications(SqlAdvisoryRepository(db), SqlEntryRepository(db), user_id, kitchen_id, date.today(), None, days)
    await check(people)
    print(f"{logged} meals logged; kitchen '{KITCHEN}', code {CODE}: {EMAILS[0]} .. {EMAILS[-1]} (owner {EMAILS[OWNER]}), password {DEMO_PASSWORD}")
    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
