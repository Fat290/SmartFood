"""Rebuild the demo kitchen so every feature has something to show: four people sharing one kitchen, a fifth alone in
hers (to try joining by code), a full fridge, 40 days of used and thrown-away food, a shopping list, two weeks of
meals, reminders and one batch of AI ideas.

Run from backend/ after scripts.seed_data:  uv run python -m scripts.seed_demo   (--no-ai: skip the two Gemini calls)
Each run wipes and rebuilds the demo accounts' kitchens (stock, records, shopping list, meals, reminders, ideas);
their scan history and assistant chats stay. No other account or household is changed. Dev only.
"""

import asyncio
import random
import sys
import uuid
from datetime import date, datetime, time, timedelta
from decimal import Decimal
from typing import Any

import httpx
from sqlalchemy import delete, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import SessionLocal, engine
from app.core.models import advisory, identity, inventory, notification
from app.core.security import create_access_token, hash_password
from app.main import app
from app.modules.advisory.application import use_cases
from app.modules.advisory.domain import notifications as notify
from app.modules.advisory.infrastructure.repository import SqlAdvisoryRepository
from app.modules.inventory.infrastructure.repository import (
    SqlEntryRepository,
    SqlStorageRepository,
)
from scripts.seed_data import DEMO_EMAIL, DEMO_PASSWORD

# Who shares the demo kitchen: the first owns it. Every account signs in with DEMO_PASSWORD
PEOPLE = [("Demo User", DEMO_EMAIL), ("Minh Anh", "minhanh@example.com"), ("Hoàng", "hoang@example.com"), ("Lan", "lan@example.com")]
ALONE = ("Thu", "thu@example.com")  # owns an empty kitchen of her own
KITCHEN, CODE = "Bếp nhà Demo", "DEMO42"
ALONE_KITCHEN, ALONE_CODE = "Bếp của Thu", "BEPTHU"

PROFILE = {
    "equipment": ["pan", "hob", "microwave", "ricecooker", "airfryer"],
    "diet": [],
    "tastes": ["quick", "soup"],
    "household_size": 4,
    "allergies": ["đậu phộng"],
    "goals": ["Ăn nhiều rau hơn"],
    "daily_kcal_target": 1800,
}

# Vietnamese name -> the catalogue food it is (category, shelf life and classifier support come with it)
FOOD = {
    "Cà chua": "Tomato", "Dưa leo": "Cucumber", "Cà tím": "Eggplant", "Khổ qua": "Bitter melon", "Chuối": "Banana",
    "Cam": "Orange", "Đu đủ": "Papaya", "Cải thìa": "Bok choy", "Tỏi": "Garlic", "Sữa tươi": "Milk", "Trứng gà": "Eggs",
    "Thịt bò": "Beef", "Cá hồi": "Salmon", "Gạo": "Rice", "Mì Ý": "Pasta", "Xoài": "Mango", "Sữa chua": "Yogurt",
    "Tôm": "Shrimp", "Ớt chuông": "Bell pepper", "Thịt gà": "Chicken", "Khoai tây": "Potato", "Hành tây": "Onion",
    "Cà rốt": "Carrot",
}  # fmt: skip
# ...and the category of the foods outside the catalogue
OTHER = {
    "Táo": "Fruit", "Dâu tây": "Fruit", "Rau muống": "Vegetables", "Xà lách": "Vegetables", "Nấm rơm": "Vegetables",
    "Giá đỗ": "Vegetables", "Bông cải xanh": "Vegetables", "Hành lá": "Vegetables", "Thịt heo": "Meat", "Thịt bằm": "Meat",
    "Cá basa": "Seafood", "Phô mai": "Dairy & Eggs", "Đậu hũ": "Other", "Bánh mì": "Dry Goods", "Nước mắm": "Dry Goods",
    "Nước tương": "Dry Goods",
}  # fmt: skip

# In stock: name, section, quantity, unit, bought N days ago at, best before in N days, added by (index in PEOPLE)
STOCK = [
    ("Cà chua", "Crisper Drawer", "6", "pcs", 2, "18:02", 5, 1),
    ("Dưa leo", "Crisper Drawer", "3", "pcs", 2, "18:03", 5, 1),
    ("Ớt chuông", "Crisper Drawer", "3", "pcs", 2, "18:04", 5, 1),
    ("Cà tím", "Crisper Drawer", "2", "pcs", 6, "17:40", 1, 0),
    ("Khổ qua", "Crisper Drawer", "2", "pcs", 8, "09:15", -3, 2),
    ("Cà rốt", "Crisper Drawer", "5", "pcs", 4, "10:20", 17, 3),
    ("Cải thìa", "Crisper Drawer", "2", "bunch", 3, "10:21", 1, 3),
    ("Rau muống", "Crisper Drawer", "1", "bunch", 1, "17:30", 2, 0),
    ("Cam", "Crisper Drawer", "6", "pcs", 3, "19:10", 18, 0),
    ("Táo", "Crisper Drawer", "4", "pcs", 5, "11:00", 20, 2),
    ("Thịt gà", "Upper Shelf", "600", "g", 1, "17:31", 1, 0),
    ("Cá hồi", "Upper Shelf", "300", "g", 0, "08:40", 2, 2),
    ("Trứng gà", "Upper Shelf", "8", "pcs", 5, "09:05", 23, 1),
    ("Sữa chua", "Upper Shelf", "400", "g", 4, "10:22", 10, 3),
    ("Đậu hũ", "Upper Shelf", "2", "pcs", 4, "10:23", -1, 3),
    ("Đu đủ", "Upper Shelf", "1", "pcs", 5, "09:06", 0, 1),
    ("Sữa tươi", "Door Shelf", "1", "l", 3, "19:11", 4, 0),
    ("Phô mai", "Door Shelf", "200", "g", 7, "16:00", 30, 2),
    ("Thịt bò", "Freezer", "500", "g", 10, "18:30", 110, 0),
    ("Tôm", "Freezer", "400", "g", 6, "17:41", 84, 2),
    ("Thịt heo", "Freezer", "700", "g", 12, "18:00", 100, 1),
    ("Gạo", "Dry Rack", "4", "kg", 20, "09:00", 345, 0),
    ("Mì Ý", "Dry Rack", "500", "g", 15, "09:30", 350, 3),
    ("Tỏi", "Dry Rack", "4", "bulb", 9, "18:20", 81, 1),
    ("Hành tây", "Dry Rack", "4", "pcs", 9, "18:21", 21, 1),
    ("Khoai tây", "Dry Rack", "2", "kg", 7, "16:01", 14, 2),
    ("Chuối", "Dry Rack", "5", "pcs", 1, "08:15", 4, 3),
    ("Xoài", "Dry Rack", "3", "pcs", 5, "09:07", 0, 0),
    ("Nước mắm", "Dry Rack", "500", "ml", 25, "09:00", 300, 0),
]

# The states a food in stock has had, oldest first (state, source, N days ago at, by); the last one is its state now.
# Only the seven foods the classifier knows get one; the rest stay unchecked (CLAUDE.md rule 1)
CHECKS = {
    "Cà chua": [("Fresh", "scan", 2, "18:02", 1)],
    "Dưa leo": [("Fresh", "scan", 2, "18:03", 1)],
    "Cam": [("Fresh", "scan", 3, "19:10", 0)],
    "Chuối": [("Fresh", "scan", 1, "08:15", 3)],
    "Cà tím": [("Fresh", "scan", 6, "17:40", 0), ("Semi-Fresh", "recheck", 3, "19:00", 3)],
    "Khổ qua": [("Fresh", "scan", 8, "09:15", 2), ("Semi-Fresh", "recheck", 4, "18:45", 2), ("Rotten", "recheck", 0, "08:10", 0)],
    "Đu đủ": [("Fresh", "scan", 5, "09:06", 1), ("Semi-Fresh", "user", 0, "08:12", 1)],
}

# Taken from food that is still in stock: name, quantity, N days ago at, by
TAKEN = [("Gạo", "1", 2, "18:00", 3), ("Trứng gà", "2", 1, "08:10", 1), ("Cam", "2", 1, "20:15", 0), ("Sữa tươi", "0.5", 0, "08:20", 0), ("Cà chua", "2", 0, "08:30", 2)]

# Foods that came and went over the last 40 days: name, quantity, unit, section
GONE = [
    ("Dâu tây", "1", "pack", "Crisper Drawer"), ("Xà lách", "1", "bunch", "Crisper Drawer"), ("Nấm rơm", "200", "g", "Crisper Drawer"),
    ("Giá đỗ", "200", "g", "Crisper Drawer"), ("Bông cải xanh", "1", "pcs", "Crisper Drawer"), ("Cải thìa", "1", "bunch", "Crisper Drawer"),
    ("Cà chua", "4", "pcs", "Crisper Drawer"), ("Dưa leo", "2", "pcs", "Crisper Drawer"), ("Cà rốt", "3", "pcs", "Crisper Drawer"),
    ("Cam", "4", "pcs", "Crisper Drawer"), ("Đu đủ", "1", "pcs", "Crisper Drawer"), ("Thịt bằm", "300", "g", "Upper Shelf"),
    ("Thịt gà", "500", "g", "Upper Shelf"), ("Trứng gà", "6", "pcs", "Upper Shelf"), ("Sữa chua", "400", "g", "Upper Shelf"),
    ("Sữa tươi", "1", "l", "Door Shelf"), ("Cá basa", "400", "g", "Freezer"), ("Tôm", "300", "g", "Freezer"),
    ("Bánh mì", "2", "pcs", "Dry Rack"), ("Chuối", "4", "pcs", "Dry Rack"), ("Xoài", "2", "pcs", "Dry Rack"), ("Khoai tây", "1", "kg", "Dry Rack"),
]  # fmt: skip
SPOILS = {"Dâu tây", "Xà lách", "Nấm rơm", "Giá đỗ", "Cải thìa", "Cà chua", "Đu đủ", "Sữa tươi", "Bánh mì", "Chuối"}  # get thrown away

# Shared shopping list: name, quantity, unit, zone, source, added N days ago at, by (who first, then the others), bought
CART = [
    ("Bánh mì", "2", "pcs", "Pantry", "manual", 1, "20:30", (0, 1), False),
    ("Sữa tươi", "2", "l", "Fridge", "used_up", 2, "08:50", (1,), False),
    ("Xà lách", "1", "bunch", "Fridge", "discarded", 3, "19:20", (3,), False),
    ("Nước tương", "1", "pack", "Pantry", "manual", 0, "08:05", (2,), False),
    ("Thịt bằm", "300", "g", "Fridge", "recipe", 0, "08:25", (0,), False),
    ("Hành lá", "1", "bunch", "Fridge", "manual", 0, "08:26", (0, 3), False),
    ("Trứng gà", "10", "pcs", "Fridge", "used_up", 2, "08:51", (1,), True),
    ("Chuối", "1", "bunch", "Pantry", "manual", 3, "19:21", (3,), True),
]

# Reminders of the days before, already read (the demo user's): name, state then, days left then, N days ago
SEEN = [("Khổ qua", "Semi-Fresh", None, 4), ("Cà tím", "Semi-Fresh", None, 3), ("Xoài", None, 2, 2), ("Đậu hũ", None, 1, 2)]

# The USDA FoodData Central row (nutrition_foods, scripts.ingest_fooddata) each meal ingredient is counted as
USDA = {
    "Cơm trắng": 168878, "Xôi": 169711, "Bánh phở": 168914, "Bún": 168914, "Mì Ý": 169737, "Bánh mì": 172675, "Yến mạch": 173904,
    "Thịt bò": 168636, "Thịt bò bằm": 174033, "Ức gà": 171477, "Đùi gà": 172389, "Thịt heo": 168231, "Cá hồi": 175168,
    "Cá basa": 175166, "Tôm": 175180, "Trứng ốp la": 173423, "Trứng luộc": 173424, "Đậu hũ": 172475, "Đậu xanh": 174257,
    "Sữa tươi": 171265, "Sữa chua": 171284, "Dầu ăn": 748366, "Sốt cà chua": 170054, "Cải thìa": 170391, "Dưa leo": 169225,
    "Xà lách": 168431, "Cà chua": 170457, "Cà tím": 169229, "Cà rốt": 170393, "Bí đỏ": 168449, "Hành lá": 170005,
    "Thơm": 169124, "Chuối": 173944, "Xoài": 169910, "Cam": 169918, "Đu đủ": 169926,
}  # fmt: skip
# Dishes per meal of the day: name, grams of each ingredient for one person
MEALS: dict[str, list[tuple[str, dict[str, int]]]] = {
    "breakfast": [
        ("Phở bò", {"Bánh phở": 280, "Thịt bò": 80, "Hành lá": 10}),
        ("Bánh mì trứng ốp la", {"Bánh mì": 100, "Trứng ốp la": 100, "Dưa leo": 40}),
        ("Xôi đậu xanh", {"Xôi": 350, "Đậu xanh": 100}),
        ("Yến mạch chuối sữa", {"Yến mạch": 60, "Chuối": 120, "Sữa tươi": 250}),
    ],
    "lunch": [
        ("Cơm gà xào cải thìa", {"Cơm trắng": 280, "Ức gà": 130, "Cải thìa": 120, "Dầu ăn": 10}),
        ("Cơm thịt kho trứng", {"Cơm trắng": 280, "Thịt heo": 120, "Trứng luộc": 50}),
        ("Bún thịt nướng", {"Bún": 280, "Thịt heo": 120, "Xà lách": 50, "Dưa leo": 40}),
        ("Mì Ý bò bằm", {"Mì Ý": 250, "Thịt bò bằm": 100, "Sốt cà chua": 120}),
        ("Cơm cá hồi áp chảo", {"Cơm trắng": 250, "Cá hồi": 130, "Dưa leo": 60}),
    ],
    "dinner": [
        ("Canh chua cá basa", {"Cơm trắng": 280, "Cá basa": 130, "Cà chua": 80, "Thơm": 60}),
        ("Bò xào cải thìa", {"Cơm trắng": 280, "Thịt bò": 110, "Cải thìa": 150, "Dầu ăn": 10}),
        ("Cà tím đậu hũ sốt cà", {"Cơm trắng": 280, "Cà tím": 200, "Đậu hũ": 120, "Sốt cà chua": 60, "Dầu ăn": 10}),
        ("Gà kho gừng", {"Cơm trắng": 280, "Đùi gà": 140, "Cà rốt": 60}),
        ("Tôm rim, canh bí đỏ", {"Cơm trắng": 280, "Tôm": 120, "Bí đỏ": 150, "Dầu ăn": 10}),
    ],
    "snack": [("Sữa chua xoài", {"Sữa chua": 150, "Xoài": 150}), ("Chuối", {"Chuối": 240}), ("Cam", {"Cam": 250}), ("Đu đủ", {"Đu đủ": 300})],
}
MEAL_DAYS = 14


def at(days: int, clock: str) -> datetime:
    """Local time `clock`, N days ago; never in the future (a run early in the morning)."""
    moment = datetime.combine(date.today() - timedelta(days=days), time.fromisoformat(clock)).astimezone()
    return min(moment, datetime.now().astimezone() - timedelta(minutes=1))


async def accounts(db: AsyncSession) -> tuple[identity.Household, list[identity.User], identity.User]:
    """The demo kitchen with its four people and the fifth in her own; stops before any change when someone who is
    not a demo account lives in either."""
    demo = await db.scalar(select(identity.User).where(identity.User.email == DEMO_EMAIL))
    if demo is None:
        raise SystemExit("The demo user is missing: run `uv run python -m scripts.seed_data` first")
    kitchen = await db.get_one(identity.Household, demo.household_id)
    own = await db.scalar(select(identity.Household).where(identity.Household.invite_code == ALONE_CODE))
    homes = [h.id for h in (kitchen, own) if h]
    emails = [email for _, email in (*PEOPLE, ALONE)]
    if await db.scalar(select(identity.User.id).where(identity.User.household_id.in_(homes), identity.User.email.not_in(emails)).limit(1)):
        raise SystemExit("Someone who is not a demo account shares a demo kitchen; nothing was changed")
    kitchen.name, kitchen.invite_code = KITCHEN, CODE
    if own is None:
        own = identity.Household(name=ALONE_KITCHEN, invite_code=ALONE_CODE)
        db.add(own)
        await db.flush()
        await SqlStorageRepository(db).create_default(own.id)  # the fridge and pantry a new account gets
    users = []
    for (name, email), home in [*((p, kitchen) for p in PEOPLE), (ALONE, own)]:
        user = await db.scalar(select(identity.User).where(identity.User.email == email))
        if user is None:
            user = identity.User(full_name=name, email=email, household_id=home.id, onboarded=True)
            db.add(user)
            await db.flush()
            db.add(identity.AuthIdentity(
                user_id=user.id, provider="password", subject=email, email=email, email_verified=True,
                password_hash=hash_password(DEMO_PASSWORD),
            ))  # fmt: skip
        user.household_id, user.household_role = home.id, "owner" if email in (DEMO_EMAIL, ALONE[1]) else "member"
        users.append(user)
    await db.flush()
    return kitchen, users[:-1], users[-1]


async def wipe(db: AsyncSession, households: list[uuid.UUID], users: list[uuid.UUID]) -> None:
    # Entries take their records, state history, predictions and reminders with them (ON DELETE CASCADE)
    await db.execute(delete(inventory.InventoryEntry).where(inventory.InventoryEntry.household_id.in_(households)))
    await db.execute(delete(inventory.ShoppingItem).where(inventory.ShoppingItem.household_id.in_(households)))
    await db.execute(delete(advisory.MealLog).where(advisory.MealLog.user_id.in_(users)))
    await db.execute(delete(advisory.CookIdea).where(advisory.CookIdea.user_id.in_(users)))
    await db.execute(delete(advisory.PlannedMeal).where(advisory.PlannedMeal.household_id.in_(households)))
    await db.execute(delete(advisory.ShoppingIdea).where(advisory.ShoppingIdea.user_id.in_(users)))
    await db.execute(delete(notification.Notification).where(notification.Notification.user_id.in_(users)))


async def stock(db: AsyncSession, kitchen: identity.Household, people: list[identity.User]) -> None:
    foods = {f.name: f for f in (await db.scalars(select(inventory.FoodItem))).all()}
    sections = {
        s.name: s.id
        for s in await db.scalars(
            select(inventory.StorageSection)
            .join(inventory.StorageLocation, inventory.StorageSection.storage_location_id == inventory.StorageLocation.id)
            .where(inventory.StorageLocation.household_id == kitchen.id)
        )
    }

    def entry(name: str, section: str, quantity: str, unit: str, who: identity.User, bought: datetime, **more: Any) -> inventory.InventoryEntry:
        item = foods[FOOD[name]] if name in FOOD else None
        row = inventory.InventoryEntry(
            household_id=kitchen.id,
            user_id=who.id,
            food_item_id=item.id if item else None,
            storage_section_id=sections[section],
            custom_name=name,
            custom_category=None if item else OTHER[name],
            quantity=Decimal(quantity),
            unit=unit,
            purchase_date=bought.date(),
            created_at=bought,
            **more,
        )
        db.add(row)
        return row

    today = date.today()
    active = {}
    for name, section, quantity, unit, days, clock, keeps, who in STOCK:
        checks = CHECKS.get(name, [])
        active[name] = entry(
            name, section, quantity, unit, people[who], at(days, clock),
            expiry_date=today + timedelta(days=keeps),
            freshness_state=checks[-1][0] if checks else None,
            freshness_checked_at=at(*checks[-1][2:4]) if checks else None,
        )  # fmt: skip

    rng = random.Random(8)  # the same history on every run
    gone: list[tuple[inventory.InventoryEntry, bool, datetime, identity.User]] = []
    for day in range(40, 0, -1):
        for thrown in [False] * rng.choice((0, 1, 1, 2, 2, 3)) + [True] * (rng.random() < 0.45):
            name, quantity, unit, section = rng.choice([g for g in GONE if not thrown or g[0] in SPOILS])
            bought = at(day + rng.randint(1, 5), f"{rng.randint(8, 20):02d}:{rng.randint(0, 59):02d}")
            row = entry(name, section, quantity, unit, rng.choice(people), bought, status="discarded" if thrown else "consumed")
            gone.append((row, thrown, at(day, f"{rng.randint(11, 20):02d}:{rng.randint(0, 59):02d}"), rng.choice(people + people[:1])))
    await db.flush()  # the records below need the entries' ids

    for name, checks in CHECKS.items():
        for state, source, days, clock, who in checks:
            db.add(inventory.FreshnessEvent(inventory_entry_id=active[name].id, user_id=people[who].id, freshness_state=state, source=source, recorded_at=at(days, clock)))
    for name, quantity, days, clock, who in TAKEN:
        db.add(inventory.UsageRecord(inventory_entry_id=active[name].id, user_id=people[who].id, quantity=Decimal(quantity), unit=active[name].unit, recorded_at=at(days, clock)))
    for row, thrown, when, user in gone:
        record = inventory.WasteRecord if thrown else inventory.UsageRecord
        reason = rng.choice(("Bị hỏng", "Quá hạn", None)) if thrown else None
        db.add(record(inventory_entry_id=row.id, user_id=user.id, quantity=row.quantity, unit=row.unit, reason=reason, recorded_at=when))
        row.quantity = Decimal(0)  # all of it went

    cart(db, kitchen, people, foods)
    for name, was, left, days in SEEN:
        due = notify.due(name, was, left)
        assert due, name
        db.add(notification.Notification(user_id=people[0].id, inventory_entry_id=active[name].id, type=due.type, message=due.message, is_read=True, scheduled_at=at(days, "08:00")))


def cart(db: AsyncSession, kitchen: identity.Household, people: list[identity.User], foods: dict[str, inventory.FoodItem]) -> None:
    """The shared shopping list (CART); a catalogue food missing from `foods` goes in by its name alone."""
    for name, quantity, unit, zone, source, days, clock, by, done in CART:
        item = foods.get(FOOD.get(name, ""))
        db.add(
            inventory.ShoppingItem(
                household_id=kitchen.id,
                user_id=people[by[0]].id,
                added_by=[people[w].id for w in by],
                food_item_id=item.id if item else None,
                category=None if item else OTHER.get(name, "Other"),
                name=name,
                quantity=Decimal(quantity),
                unit=unit,
                zone=zone,
                source=source,
                is_done=done,
                done_at=at(max(days - 1, 0), "17:00") if done else None,
                created_at=at(days, clock),
            )
        )


async def through_api(user_id: uuid.UUID, ai: bool) -> None:
    """What the app itself computes, asked the way the app asks: meal figures (USDA), storage times (FoodKeeper), the
    AI's cook and shopping ideas. Ends with a self-check of what each screen will read."""
    headers = {"Authorization": f"Bearer {create_access_token(user_id)}"}
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://demo/api/v1", headers=headers, timeout=180) as api:

        async def call(method: str, path: str, **kw: Any) -> Any:
            r = await api.request(method, path, **kw)
            if r.is_error:
                raise RuntimeError(f"{method} {path}: {r.status_code} {r.text[:300]}")
            return r.json()

        await call("PATCH", "/users/me/kitchen-profile", json=PROFILE)
        today = date.today()
        for ago in range(MEAL_DAYS - 1, -1, -1):
            # Today is still going (no dinner yet); a snack two days out of three
            for kind in ("breakfast", "lunch", *(["dinner"] if ago else []), *(["snack"] if ago % 3 else [])):
                dish, grams = MEALS[kind][ago % len(MEALS[kind])]
                parts = [{"label": k, "grams": g, "fdc_id": USDA[k]} for k, g in grams.items()]
                meal = await call("POST", "/meals", json={"dish_name": dish, "meal_type": kind, "ingredients": parts})
                if ago:  # the app logs meals for today only, so the demo's history is moved back in the database
                    async with SessionLocal() as db, db.begin():
                        day = today - timedelta(days=ago)
                        await db.execute(update(advisory.MealLog).where(advisory.MealLog.id == uuid.UUID(meal["id"])).values(eaten_on=day))
        await call("POST", "/advisory/predictions/calculate", json={"entry_ids": None})

        # The week menu: a meal out, and tonight's dish once the AI has thought of some
        await call("PUT", f"/cook/plan/{today + timedelta(days=1)}/dinner", json={"name": "Ăn ngoài", "servings": 4})
        if ai:
            try:
                dishes = (await call("POST", "/cook/ideas", json={"servings": PROFILE["household_size"]}))["dishes"]
                for d in dishes[:2]:
                    await call("PATCH", f"/cook/ideas/{d['id']}", json={"saved": True})  # two hearted dishes
                await call("PUT", f"/cook/plan/{today}/dinner", json={"idea_id": dishes[0]["id"], "servings": 4})
                ideas = (await call("POST", "/shopping/ideas"))["ideas"]
                print(f"AI: {len(dishes)} cook ideas, {len(ideas)} shopping ideas")
            except RuntimeError as e:  # no key, no quota: the rest of the demo does not depend on it
                print(f"AI ideas skipped: {e}")

        summary = await call("GET", "/inventory/summary")
        assert summary["total_items"] == len(STOCK) and summary["rotten_count"] == 1, summary
        used, thrown = (sum(d[k] for d in summary["last_30_days"]) for k in ("used", "discarded"))
        assert used > 20 and thrown > 3, (used, thrown)
        feed = await call("GET", "/inventory/activity")
        assert {e["kind"] for e in feed["events"]} == {"added", "used", "discarded", "cart"}, "the feed misses a kind"
        assert len(feed["members"]) == len(PEOPLE), feed["members"]
        report = await call("GET", "/inventory/report", params={"month": today.strftime("%Y-%m")})
        to_buy = await call("GET", "/shopping/suggestions")
        assert to_buy, "nothing to suggest for the shopping list"
        meals = await call("GET", "/meals/summary", params={"start": str(today - timedelta(days=MEAL_DAYS - 1)), "end": str(today)})
        kcal = [round(d["kcal"]) for d in meals["days"]]
        assert len(kcal) == MEAL_DAYS and min(kcal) > 800, kcal
        calendar = await call("GET", "/advisory/calendar", params={"month": today.strftime("%Y-%m")})
        print(f"stock {summary['total_items']} (score {summary['freshness_score']}, {summary['expiring_soon_count']} expiring soon)")
        print(f"30 days: {used} used, {thrown} thrown away; this month's waste rate {report['waste_rate']}")
        print(f"feed {len(feed['events'])} events in 7 days; {len(to_buy)} shopping suggestions; calendar days {len(calendar['days'])}")
        print(f"meals: streak {meals['streak']}, kcal a day {min(kcal)}-{max(kcal)} (target {PROFILE['daily_kcal_target']})")


async def main() -> None:
    async with SessionLocal() as db, db.begin():
        kitchen, people, alone = await accounts(db)
        await wipe(db, [kitchen.id, alone.household_id], [u.id for u in (*people, alone)])
        await stock(db, kitchen, people)
        kitchen_id, members = kitchen.id, [(u.id, u.reminder_days_before) for u in people]
    async with SessionLocal() as db:
        # Today's reminders for the demo kitchen only and without Web Push: the hourly job (scheduler.raise_reminders)
        # goes over every account and pushes to real devices
        raised = [
            await use_cases.generate_notifications(SqlAdvisoryRepository(db), SqlEntryRepository(db), user_id, kitchen_id, date.today(), None, days)
            for user_id, days in members
        ]
    await through_api(members[0][0], ai="--no-ai" not in sys.argv)
    print(f"reminders today: {raised[0]} each for {len(raised)} people")
    print(f"kitchen '{CODE}': " + ", ".join(e for _, e in PEOPLE) + f"; alone '{ALONE_CODE}': {ALONE[1]}; password {DEMO_PASSWORD}")
    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
