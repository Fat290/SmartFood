import uuid
from collections.abc import AsyncIterator
from datetime import date, timedelta
from pathlib import Path

import httpx
import pytest
from sqlalchemy import func, select, text, update
from sqlalchemy.exc import SQLAlchemyError

from app.core.db import SessionLocal
from app.main import app
from app.modules.advisory.domain import meals
from app.modules.advisory.infrastructure import meal_ai
from app.modules.advisory.infrastructure.meal_ai import DishGuess
from app.modules.advisory.infrastructure.models import MealLog, NutritionFood
from app.modules.recognition.infrastructure import storage
from tests.accounts import delete_accounts
from tests.test_vision import jpeg_with_gps


def test_portion_and_total_come_from_usda_per_100g() -> None:
    rice = {"energy_kcal": [130.0, "kcal"], "protein": [2.7, "g"], "vitamin_c": [0.0, "mg"]}
    part = meals.portion(rice, 250)
    assert part == {"energy_kcal": [325.0, "kcal"], "protein": [6.8, "g"]}  # only the shown nutrients
    assert meals.total([part, {"energy_kcal": [100.0, "kcal"], "fat": [3.0, "g"]}]) == {
        "energy_kcal": [425.0, "kcal"], "protein": [6.8, "g"], "fat": [3.0, "g"],
    }  # fmt: skip
    assert meals.total([]) == {}


def test_a_match_must_name_the_same_food() -> None:
    assert meals.same_food("Pork, fresh, belly, cooked", "Pork, fresh, belly, raw")  # state differs: same food
    assert meals.same_food("Mung beans, mature seeds, sprouted, raw", "Mung beans, mature seeds, sprouted, raw")
    assert meals.same_food("Soup, beef broth or bouillon, ready-to-serve", "Soup, beef broth or bouillon canned, ready-to-serve")
    # Long shared prefix, other organ: the user picks instead (found with a real "Bún bò Huế" photo)
    assert not meals.same_food("Pork, fresh, variety meats and by-products, blood, cooked", "Pork, fresh, variety meats and by-products, brain, cooked, braised")
    assert not meals.same_food("Swamp cabbage, cooked, boiled", "Cabbage, red, cooked, boiled, drained, with salt")


def test_streak_counts_days_in_a_row_up_to_today() -> None:
    today = date(2026, 12, 5)
    d = lambda n: today - timedelta(days=n)
    assert meals.streak({d(0), d(1), d(2), d(4)}, today) == 3
    assert meals.streak({d(1), d(2)}, today) == 2  # today not logged yet: the streak still stands
    assert meals.streak({d(2), d(3)}, today) == 0  # yesterday missed: broken
    assert meals.streak(set(), today) == 0


class FakeReader:
    """Stands in for Gemini: names and grams only, like the real prompt."""

    async def read(self, image: bytes) -> DishGuess:
        return DishGuess.model_validate(
            {"dish": "Cơm gà", "ingredients": [
                {"name": "Rice, white, short-grain, enriched, cooked", "label": "Cơm", "grams": 200},
                {"name": "Chicken, broilers or fryers, breast, meat only, cooked, roasted", "label": "Ức gà", "grams": 120.4},
                {"name": "zzzz unknown thing", "label": "Nước chấm", "grams": 15},
            ]}
        )  # fmt: skip


@pytest.fixture
async def client(monkeypatch: pytest.MonkeyPatch) -> AsyncIterator[httpx.AsyncClient]:
    try:
        async with SessionLocal() as s:
            await s.execute(text("SELECT 1"))
            if not await s.scalar(select(func.count()).select_from(NutritionFood)):
                pytest.skip("FoodData Central is not loaded (uv run python -m scripts.ingest_fooddata)")
    except (OSError, SQLAlchemyError):
        pytest.skip("Postgres is not running")
    monkeypatch.setattr(meal_ai, "get_dish_reader", FakeReader)  # never call Gemini from tests
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test/api/v1") as c:
        yield c


async def test_meal_photo_to_daily_log(client: httpx.AsyncClient) -> None:
    email = f"meal-{uuid.uuid4().hex[:10]}@example.com"
    try:
        r = await client.post("/auth/register", json={"full_name": "Meal", "email": email, "password": "secret123"})
        auth = {"Authorization": f"Bearer {r.json()['access_token']}"}

        r = await client.post("/meals/analyze", headers=auth, files={"file": ("dish.jpg", jpeg_with_gps(), "image/jpeg")})
        assert r.status_code == 200, r.text
        draft = r.json()
        assert draft["dish"] == "Cơm gà"
        rice, chicken, sauce = draft["ingredients"]
        assert rice["food"] and "rice" in rice["food"]["description"].lower() and "energy_kcal" in rice["food"]["per_100g"]
        assert chicken["food"] and chicken["grams"] == 120  # rounded to whole grams
        assert sauce["food"] is None  # no USDA match: shown, not counted

        assert (await client.get("/meals/foods", headers=auth, params={"q": "banana"})).json()[0]["fdc_id"]

        body = {
            "dish_name": "Cơm gà",
            "ingredients": [
                {"label": "Cơm", "grams": 250, "fdc_id": rice["food"]["fdc_id"]},  # the user corrected the grams
                {"label": "Nước chấm", "grams": 15, "fdc_id": None},
            ],
        }
        r = await client.post("/meals", headers=auth, json=body)
        assert r.status_code == 201, r.text
        meal = r.json()
        kcal_100 = rice["food"]["per_100g"]["energy_kcal"][0]
        assert meal["totals"]["energy_kcal"][0] == pytest.approx(kcal_100 * 2.5, abs=0.1)  # computed here, from USDA
        assert meal["ingredients"][1]["nutrients"] == {}

        bad = {**body, "ingredients": [{"label": "X", "grams": 10, "fdc_id": 999999999}]}
        assert (await client.post("/meals", headers=auth, json=bad)).status_code == 404
        assert (await client.post("/meals", headers=auth, json={**body, "ingredients": [{"label": "X", "grams": 0}]})).status_code == 422
        for days in (3, -2, -9):  # today only, with a day of slack for time zones
            other = (date.today() + timedelta(days=days)).isoformat()
            assert (await client.post("/meals", headers=auth, json={**body, "eaten_on": other})).status_code == 422, days

        assert (await client.patch("/users/me/kitchen-profile", headers=auth, json={"daily_kcal_target": 2000})).status_code == 200
        day = (await client.get("/meals", headers=auth)).json()
        assert [m["id"] for m in day["meals"]] == [meal["id"]] and day["target_kcal"] == 2000
        assert day["totals"]["energy_kcal"] == meal["totals"]["energy_kcal"]

        assert (await client.delete(f"/meals/{meal['id']}", headers=auth)).status_code == 204
        assert (await client.get("/meals", headers=auth)).json()["meals"] == []
        assert (await client.delete(f"/meals/{meal['id']}", headers=auth)).status_code == 404
    finally:
        await delete_accounts(email)


async def test_meal_type_photo_and_summary(client: httpx.AsyncClient, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setattr(storage, "get_storage", lambda: storage.LocalImageStorage(str(tmp_path), "http://test"))
    email = f"meal-{uuid.uuid4().hex[:10]}@example.com"
    try:
        r = await client.post("/auth/register", json={"full_name": "Meal", "email": email, "password": "secret123"})
        auth = {"Authorization": f"Bearer {r.json()['access_token']}"}
        body = {"dish_name": "Phở", "meal_type": "breakfast", "ingredients": [{"label": "Bánh phở", "grams": 200, "fdc_id": None}]}
        meal = (await client.post("/meals", headers=auth, json=body)).json()
        assert meal["meal_type"] == "breakfast" and meal["photo_url"] is None
        assert (await client.post("/meals", headers=auth, json={**body, "meal_type": "brunch"})).status_code == 422

        r = await client.post(f"/meals/{meal['id']}/photo", headers=auth, files={"file": ("dish.jpg", jpeg_with_gps(), "image/jpeg")})
        assert r.status_code == 200, r.text
        url = r.json()["photo_url"]
        assert url.startswith("http://test/media/meals/")
        saved = tmp_path / url.removeprefix("http://test/media/")
        assert saved.exists()

        # A meal of an earlier day takes no new photo
        old = (await client.post("/meals", headers=auth, json=body)).json()
        async with SessionLocal() as s, s.begin():
            await s.execute(update(MealLog).where(MealLog.id == uuid.UUID(old["id"])).values(eaten_on=date.today() - timedelta(days=9)))
        r = await client.post(f"/meals/{old['id']}/photo", headers=auth, files={"file": ("dish.jpg", jpeg_with_gps(), "image/jpeg")})
        assert r.status_code == 422, r.text

        today = date.today()
        week = (await client.get("/meals/summary", headers=auth, params={"start": (today - timedelta(days=6)).isoformat(), "end": today.isoformat()})).json()
        assert week["streak"] == 1
        assert [(d["day"], d["meals"], d["photo_url"]) for d in week["days"]] == [(today.isoformat(), 1, url)]
        too_long = {"start": (today - timedelta(days=70)).isoformat(), "end": today.isoformat()}
        assert (await client.get("/meals/summary", headers=auth, params=too_long)).status_code == 422

        assert (await client.delete(f"/meals/{meal['id']}", headers=auth)).status_code == 204
        assert not saved.exists()  # the photo goes with the meal
        assert (await client.post(f"/meals/{meal['id']}/photo", headers=auth, files={"file": ("d.jpg", jpeg_with_gps(), "image/jpeg")})).status_code == 404
    finally:
        await delete_accounts(email)
