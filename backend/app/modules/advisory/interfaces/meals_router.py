"""Meals tab (meal-3.7): a dish photo read by Gemini into ingredients and grams, corrected by the user, then counted
with USDA FoodData Central into a per-user daily log. The photo is cleaned of EXIF and sent to the model; since
2026-12-05 (user decision: a month "journey" of dish photos) the app uploads it again once the meal is saved, so a
cancelled draft never leaves a photo behind, and it is deleted with the meal."""

import asyncio
import logging
import uuid
from datetime import date, timedelta
from typing import Annotated, Any

from fastapi import APIRouter, File, Query, UploadFile, status

from app.core.config import settings
from app.core.deps import CurrentUserId, SessionDep
from app.core.exceptions import (
    InvalidInput,
    NotFound,
    PayloadTooLarge,
    TooManyRequests,
    Unavailable,
)
from app.core.gemini import is_overloaded, is_rate_limited
from app.core.rate_limit import AI_CALLS, Limit, check_all, spend
from app.modules.advisory.domain import meals
from app.modules.advisory.infrastructure import meal_ai
from app.modules.advisory.infrastructure.assistant_repository import (
    SqlAssistantRepository,
)
from app.modules.advisory.infrastructure.meal_repository import SqlMealRepository
from app.modules.advisory.infrastructure.models import MealLog, NutritionFood
from app.modules.advisory.interfaces.meal_schemas import (
    DishDraftRead,
    DraftIngredientRead,
    FoodRead,
    MealCreate,
    MealDayRead,
    MealIngredientIn,
    MealIngredientRead,
    MealRead,
    MealSummaryDayRead,
    MealSummaryRead,
)
from app.modules.identity.infrastructure.models import User
from app.modules.recognition.infrastructure import storage
from app.modules.recognition.infrastructure.images import clean_image

log = logging.getLogger(__name__)
router = APIRouter(prefix="/meals", tags=["meals"])
MEALS = Limit(settings.meal_daily_limit, 24 * 3600, f"You have read today's {settings.meal_daily_limit} dish photos; try again tomorrow")
SERVER_MEALS = Limit(settings.scan_server_daily_limit, 24 * 3600, "The app has used today's photo reads for everyone; try again tomorrow")


def _food(row: NutritionFood) -> FoodRead:
    return FoodRead(fdc_id=row.fdc_id, description=row.description, per_100g={k: row.nutrients[k] for k in meals.SHOWN if k in row.nutrients})


# The model names each ingredient the way USDA files it ("Mung beans, mature seeds, sprouted, raw"); below this
# trigram similarity the closest row was a different food in tests (morning glory -> red cabbage 0.47, Vietnamese
# pork sausage -> Polish sausage 0.45), so the ingredient is shown without a match for the user to pick one
MIN_MATCH = 0.55


def _read(m: MealLog) -> MealRead:
    return MealRead(
        id=m.id, dish_name=m.dish_name, eaten_on=m.eaten_on, created_at=m.created_at, totals=m.totals,
        meal_type=m.meal_type, photo_url=m.photo_url,  # type: ignore[arg-type]  # the column holds MealType values only
        ingredients=[MealIngredientRead.model_validate(i) for i in m.ingredients],
    )  # fmt: skip


@router.post("/analyze", response_model=DishDraftRead)
async def analyze_meal(
    file: Annotated[UploadFile, File(description="Photo of the dish, JPEG, PNG or WebP, at most 10 MB")],
    session: SessionDep,
    user_id: CurrentUserId,
) -> DishDraftRead:
    """Read a dish photo: the dish, its ingredients and estimated grams, each matched to a USDA food. Nothing is saved
    and the photo is not kept; the user corrects the draft and saves it with POST /meals."""
    reader = meal_ai.get_dish_reader()
    if reader is None:
        raise Unavailable("Reading dish photos needs the AI model, which is not set up on this server")
    uses = ((MEALS, str(user_id), 1), (SERVER_MEALS, "all", 1), (AI_CALLS, "all", 1))
    check_all(*uses)  # refused before seconds of decoding
    data = await file.read(settings.scan_max_bytes + 1)
    if len(data) > settings.scan_max_bytes:
        raise PayloadTooLarge("The photo is larger than 10 MB")
    image, _ = await asyncio.to_thread(clean_image, data)  # EXIF out before the photo leaves the server
    spend(*uses)  # a file that is not a photo used up no read
    try:
        guess = await asyncio.wait_for(reader.read(image), timeout=settings.inference_timeout_seconds)
    except Exception as exc:
        log.exception("Dish photo failed")
        if is_rate_limited(exc):
            raise TooManyRequests("The AI model has reached its usage limit. Try again later") from exc
        if is_overloaded(exc) or isinstance(exc, TimeoutError):
            raise Unavailable("The AI model is busy right now. Try again in a minute") from exc
        raise Unavailable(f"The model could not read this photo ({type(exc).__name__}). Try again") from exc
    repo = SqlMealRepository(session)
    items = []
    for ing in guess.ingredients[:30]:
        # The most alike row that still names the same food; none: the user picks one
        row = next((f for f in await repo.closest(ing.name, 5, MIN_MATCH) if meals.same_food(ing.name, f.description)), None)
        grams = min(meals.MAX_GRAMS, max(1.0, round(ing.grams)))
        items.append(DraftIngredientRead(label=ing.label.strip() or ing.name, name=ing.name, grams=grams, food=_food(row) if row else None))
    return DishDraftRead(dish=guess.dish.strip(), ingredients=items)


@router.get("/foods", response_model=list[FoodRead])
async def search_foods(
    session: SessionDep,
    _: CurrentUserId,
    q: Annotated[str, Query(min_length=2, max_length=80, description="English food name, e.g. 'rice noodles'")],
) -> list[FoodRead]:
    """USDA FoodData Central foods for a name, to pick another match for an ingredient: whole-word matches first,
    else the most alike descriptions (typos, other word order)."""
    rows = await SqlAssistantRepository(session).nutrition(q, k=8) or await SqlMealRepository(session).closest(q, 8, 0.3)
    return [_food(r) for r in rows]


async def add_meal(
    repo: SqlMealRepository, user_id: uuid.UUID, eaten_on: date, dish_name: str, meal_type: str | None, ingredients: list[MealIngredientIn],
    planned_meal_id: uuid.UUID | None = None,
) -> MealLog:
    """A meal with its figures worked out from the USDA foods and grams; `planned_meal_id`: the kitchen's menu meal it
    is a portion of. Not committed."""
    foods = await repo.foods([i.fdc_id for i in ingredients if i.fdc_id is not None])
    rows: list[dict[str, Any]] = []
    parts: list[meals.Nutrients] = []
    for i in ingredients:
        food = foods.get(i.fdc_id) if i.fdc_id is not None else None
        if i.fdc_id is not None and food is None:
            raise NotFound(f"USDA food {i.fdc_id} not found")
        part = meals.portion(food.nutrients, i.grams) if food else {}
        parts.append(part)
        rows.append({
            "label": i.label.strip(), "grams": i.grams, "fdc_id": food.fdc_id if food else None,
            "description": food.description if food else None, "nutrients": part,
        })  # fmt: skip
    return await repo.add(user_id, eaten_on, dish_name.strip(), rows, meals.total(parts), meal_type, planned_meal_id)


@router.post("", response_model=MealRead, status_code=status.HTTP_201_CREATED)
async def create_meal(body: MealCreate, session: SessionDep, user_id: CurrentUserId) -> MealRead:
    """Log a meal eaten today; earlier days are for looking back only. The figures are computed here from the USDA
    foods and grams sent, never taken from the client."""
    today = date.today()
    eaten_on = body.eaten_on or today
    if abs((eaten_on - today).days) > 1:  # one day of slack: a client in another zone, a save around midnight
        raise InvalidInput("A meal can only be logged for today")
    repo = SqlMealRepository(session)
    meal = await add_meal(repo, user_id, eaten_on, body.dish_name, body.meal_type, body.ingredients)
    await repo.commit()
    return _read(meal)


MAX_SUMMARY_DAYS = 62  # a month view with its spill-over weeks


@router.post("/{meal_id}/photo", response_model=MealRead)
async def upload_meal_photo(
    meal_id: uuid.UUID,
    file: Annotated[UploadFile, File(description="Photo of the dish, JPEG, PNG or WebP, at most 10 MB")],
    session: SessionDep,
    user_id: CurrentUserId,
) -> MealRead:
    """Keep the dish photo of a saved meal (EXIF stripped), replacing the one it had. Today's meals only."""
    repo = SqlMealRepository(session)
    meal = await repo.get(user_id, meal_id)
    if meal is None:
        raise NotFound("Meal not found")
    if meal.eaten_on < date.today() - timedelta(days=1):  # one day of slack: other time zones, a save around midnight
        raise InvalidInput("Only a meal eaten today can have a photo")
    data = await file.read(settings.scan_max_bytes + 1)
    if len(data) > settings.scan_max_bytes:
        raise PayloadTooLarge("The photo is larger than 10 MB")
    image, mime_type = await asyncio.to_thread(clean_image, data)
    store = storage.get_storage()
    ext = {"image/png": "png", "image/webp": "webp"}.get(mime_type, "jpg")
    old, meal.photo_url = meal.photo_url, await store.save(image, f"{meal_id}-{uuid.uuid4().hex[:8]}.{ext}", mime_type, folder="meals")
    await repo.commit()
    if old:
        await _drop_photo(old)
    return _read(meal)


async def _drop_photo(url: str) -> None:
    # Best effort: the meal is already gone or re-photographed; a photo left in storage is not worth a failed request
    try:
        await storage.get_storage().delete(url)
    except Exception:
        log.exception("Could not delete meal photo %s", url)


@router.get("/summary", response_model=MealSummaryRead)
async def meal_summary(
    session: SessionDep,
    user_id: CurrentUserId,
    start: Annotated[date, Query(description="First day, YYYY-MM-DD")],
    end: Annotated[date, Query(description="Last day, YYYY-MM-DD; at most 62 days after start")],
) -> MealSummaryRead:
    """Per logged day: meals, kcal and the first dish photo (the week strip and the month journey), plus the streak."""
    if end < start or (end - start).days >= MAX_SUMMARY_DAYS:
        raise InvalidInput(f"Pick a range of 1 to {MAX_SUMMARY_DAYS} days")
    repo = SqlMealRepository(session)
    by_day: dict[date, list[MealLog]] = {}
    for m in await repo.between(user_id, start, end):
        by_day.setdefault(m.eaten_on, []).append(m)
    today = date.today()
    days = [
        MealSummaryDayRead(
            day=d, meals=len(ms), kcal=meals.total([m.totals for m in ms]).get("energy_kcal", [0.0])[0],
            photo_url=next((m.photo_url for m in ms if m.photo_url), None),
        )
        for d, ms in sorted(by_day.items())
    ]  # fmt: skip
    return MealSummaryRead(days=days, streak=meals.streak(await repo.logged_days(user_id, today - timedelta(days=400)), today))


@router.get("", response_model=MealDayRead)
async def meal_day(
    session: SessionDep,
    user_id: CurrentUserId,
    day: Annotated[date | None, Query(description="YYYY-MM-DD; default today")] = None,
) -> MealDayRead:
    """One day of the log with its totals and the user's own kcal target."""
    day = day or date.today()
    logged = await SqlMealRepository(session).day(user_id, day)
    user = await session.get(User, user_id)
    target = (user.kitchen_profile or {}).get("daily_kcal_target") if user else None
    return MealDayRead(
        day=day, meals=[_read(m) for m in logged], totals=meals.total([m.totals for m in logged]),
        target_kcal=target if isinstance(target, int) else None,
    )  # fmt: skip


@router.delete("/{meal_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_meal(meal_id: uuid.UUID, session: SessionDep, user_id: CurrentUserId) -> None:
    repo = SqlMealRepository(session)
    meal = await repo.get(user_id, meal_id)
    photo = meal.photo_url if meal else None
    if not await repo.delete(user_id, meal_id):
        raise NotFound("Meal not found")
    await repo.commit()
    if photo:
        await _drop_photo(photo)
