"""Cook tab (user decision 2026-12-05): dishes the AI proposes from the kitchen, food to use soon first and spoiled food
never (domain/cook.py), each user's own; a heart keeps one across batches; a week of dinners laid out by code."""

import asyncio
import logging
import uuid
from dataclasses import replace
from datetime import date, timedelta
from typing import Annotated, Literal

from fastapi import APIRouter, File, Header, UploadFile
from pydantic import BaseModel, Field

from app.core.config import settings
from app.core.deps import CurrentHouseholdId, CurrentUserId, SessionDep
from app.core.exceptions import NotFound, PayloadTooLarge, TooManyRequests, Unavailable
from app.core.gemini import is_overloaded, is_rate_limited
from app.core.rate_limit import Limit
from app.modules.advisory.domain import cook, meals
from app.modules.advisory.domain.recipes import Stock
from app.modules.advisory.infrastructure.cook_ai import (
    PROMPT,
    get_cook_writer,
    kitchen_text,
)
from app.modules.advisory.infrastructure.cook_repository import SqlCookRepository, _dish
from app.modules.advisory.infrastructure.meal_repository import SqlMealRepository
from app.modules.advisory.interfaces.meal_schemas import (
    DishDraftRead,
    DraftIngredientRead,
)
from app.modules.advisory.interfaces.meals_router import MIN_MATCH, _food
from app.modules.identity.domain.entities import Equipment
from app.modules.identity.infrastructure.models import User
from app.modules.identity.interfaces.schemas import KitchenProfile
from app.modules.inventory.domain import rules as inventory_rules
from app.modules.inventory.domain.entities import Unit
from app.modules.inventory.infrastructure.repository import SqlEntryRepository
from app.modules.recognition.infrastructure import storage
from app.modules.recognition.infrastructure.images import clean_image

log = logging.getLogger(__name__)
router = APIRouter(prefix="/cook", tags=["cook"])
ASKS = Limit(20, 24 * 3600, "You have asked for today's dishes many times; try again tomorrow")

Style = Literal["soup", "stirfry", "braise", "steam", "grill", "salad", "rice_noodle", "other"]
# What the user asks for this time (step 2 of the Cook tab), as the model is told it
Wanted = Literal["quick", "light", "soup", "stirfry", "snack"]
WANTED = {"quick": "quick, under 15 minutes", "light": "light", "soup": "soup or broth", "stirfry": "stir-fry or braise", "snack": "snack"}


class CookIngredientRead(BaseModel):
    label: str = Field(..., description="Ingredient name")
    quantity: float | None = Field(..., description="Amount for the dish's servings; for kitchen food in its entry's unit")
    unit: Unit | None = Field(..., description="Unit of quantity")
    staple: bool = Field(..., description="Seasoning or staple assumed at home: never to buy")
    entry_id: uuid.UUID | None = Field(..., description="Kitchen entry it is taken from now; null: not at home")
    quantity_left: float | None = Field(..., description="How much that entry still holds, in its unit")
    use_soon: bool = Field(..., description="That entry should be used soon")
    grams: float = Field(..., description="Edible grams in one serving (for logging the meal)")
    fdc_id: int | None = Field(..., description="USDA FoodData Central food it counts as when the meal is logged")


class CookDishRead(BaseModel):
    id: uuid.UUID
    name: str
    style: Style = Field(..., description="Picks the card's icon and colour")
    minutes: int = Field(..., description="Total time, preparation included")
    servings: int = Field(..., description="People the quantities are for")
    summary: str = Field(..., description="One line on the dish; may be empty")
    ingredients: list[CookIngredientRead]
    steps: list[str]
    saved: bool = Field(..., description="Kept with the heart: survives new batches")
    photo_url: str | None = Field(..., description="The user's photo once cooked")


class CookIdeasRead(BaseModel):
    dishes: list[CookDishRead] = Field(..., description="Saved dishes first, then the latest batch")
    stale: bool = Field(..., description="The kitchen changed (food added, used up or changed state) since the last batch")
    available: bool = Field(..., description="False when the AI is not set up on this server")


class CookAsk(BaseModel):
    servings: int = Field(2, ge=1, le=12, description="People to cook for")
    max_minutes: int | None = Field(None, ge=10, le=240, description="Longest total time; null: any")
    equipment: list[Equipment] | None = Field(None, description="Tools for this meal; null: those in the kitchen profile")
    styles: list[Wanted] = Field(default_factory=list, max_length=2, description="Kinds of dish wanted this time; empty: any")


class CookSave(BaseModel):
    saved: bool


class PlannedDinnerRead(BaseModel):
    day: date
    dish: CookDishRead | None = Field(..., description="null: no dish fits that day")


class LeftoverRead(BaseModel):
    entry_id: uuid.UUID
    name: str
    freshness: str | None


class CookWeekRead(BaseModel):
    days: list[PlannedDinnerRead]
    leftovers: list[LeftoverRead] = Field(..., description="Food to use soon that no dinner uses")


async def _kitchen(session: SessionDep, household_id: uuid.UUID) -> cook.Kitchen:
    today = date.today()
    active = await SqlEntryRepository(session).list(household_id, None, "active", None)
    return cook.Kitchen(
        [Stock(e.id, e.food_item_id, e.freshness_state, inventory_rules.days_left(e, today), e.name) for e in active],
        {e.id: (e.quantity, e.unit) for e in active},
    )


def _read(d: cook.Dish, kitchen: cook.Kitchen) -> CookDishRead:
    assert d.id is not None
    return CookDishRead(
        id=d.id, name=d.name, style=d.style, minutes=d.minutes, servings=d.servings, summary=d.summary, steps=d.steps,  # type: ignore[arg-type]
        saved=d.saved, photo_url=d.photo_url,
        ingredients=[
            CookIngredientRead(
                label=c.ingredient.label, quantity=float(c.ingredient.quantity) if c.ingredient.quantity is not None else None,
                unit=c.ingredient.unit, staple=c.ingredient.staple, entry_id=c.entry_id,  # type: ignore[arg-type]
                quantity_left=float(c.quantity_left) if c.quantity_left is not None else None, use_soon=c.use_soon,
                grams=c.ingredient.grams, fdc_id=c.ingredient.fdc_id,
            )
            for c in cook.check(d, kitchen)
        ],
    )  # fmt: skip


async def _ideas(session: SessionDep, user_id: uuid.UUID, kitchen: cook.Kitchen) -> CookIdeasRead:
    repo = SqlCookRepository(session)
    last = await repo.last_key(user_id)
    return CookIdeasRead(
        dishes=[_read(d, kitchen) for d in await repo.all(user_id)],
        stale=last != cook.stock_key(kitchen.stock),
        available=get_cook_writer() is not None,
    )


@router.get("/ideas", response_model=CookIdeasRead)
async def list_cook_ideas(session: SessionDep, household_id: CurrentHouseholdId, user_id: CurrentUserId) -> CookIdeasRead:
    """The user's dishes checked against the kitchen now (what is at home, what to buy), and whether the kitchen changed
    since they were made (the app then asks for new ones)."""
    return await _ideas(session, user_id, await _kitchen(session, household_id))


@router.post("/ideas", response_model=CookIdeasRead)
async def ask_cook_ideas(
    body: CookAsk, session: SessionDep, household_id: CurrentHouseholdId, user_id: CurrentUserId, accept_language: str | None = Header(None)
) -> CookIdeasRead:
    """New dishes in place of those not saved: food to use soon first, spoiled food never, the user's tools, diet,
    tastes and allergies (allergens are also filtered out by code). Each ingredient is matched to a USDA food so a
    cooked dish can be logged with figures from USDA, never from the model."""
    writer = get_cook_writer()
    if writer is None:
        raise Unavailable("AI dishes are not set up on this server")
    ASKS.hit(str(user_id))
    kitchen = await _kitchen(session, household_id)
    user = await session.get(User, user_id)
    profile = KitchenProfile.model_validate(user.kitchen_profile if user else {})
    repo = SqlCookRepository(session)
    current = await repo.all(user_id)
    shown = cook.usable(kitchen.stock)[:60]
    language = "Vietnamese" if (accept_language or "").lower().startswith("vi") else "English"
    prompt = PROMPT.format(
        servings=body.servings, minutes=body.max_minutes or 120, avoid=", ".join(d.name for d in current) or "none", language=language,
        profile="\n".join(f"- {k}: {', '.join(v) or 'none'}" for k, v in (
            ("Tools for this meal (use no other)", body.equipment if body.equipment is not None else profile.equipment),
            ("Kind of dish wanted this time", [WANTED[s] for s in body.styles]), ("Diet rules", profile.diet), ("Usual tastes", profile.tastes),
            ("Allergies (never use)", profile.allergies),
        )),
        kitchen=kitchen_text(shown, kitchen.quantities),
    )  # fmt: skip
    try:
        raw = await asyncio.wait_for(writer.dishes(prompt, shown, body.servings), timeout=settings.inference_timeout_seconds * 2)
    except Exception as exc:
        log.exception("Cook ideas failed")
        if is_rate_limited(exc):
            raise TooManyRequests("The AI has reached its limit for now; try again later") from exc
        if is_overloaded(exc) or isinstance(exc, TimeoutError):
            raise Unavailable("The AI is busy right now; try again in a moment") from exc
        raise Unavailable("The AI could not suggest dishes now; try again") from exc
    dishes = cook.clean(raw, shown, list(profile.allergies), {d.name for d in current if d.saved})
    limit = min(body.max_minutes or 240, 15 if "quick" in body.styles and len(body.styles) == 1 else 240)
    dishes = [d for d in dishes if d.minutes <= limit]  # the time the user picked is a limit, not a hint
    meal_repo = SqlMealRepository(session)
    matched = []
    for d in dishes:
        ings = []
        for i in d.ingredients:
            row = next((f for f in await meal_repo.closest(i.usda_name, 5, MIN_MATCH) if meals.same_food(i.usda_name, f.description)), None) if i.usda_name else None
            ings.append(replace(i, fdc_id=row.fdc_id if row else None))
        matched.append(replace(d, ingredients=ings))
    dropped = await repo.replace_unsaved(user_id, matched, cook.stock_key(kitchen.stock))
    await repo.commit()
    for url in dropped:
        await _drop_photo(url)
    return await _ideas(session, user_id, kitchen)


@router.patch("/ideas/{idea_id}", response_model=CookDishRead)
async def save_cook_idea(idea_id: uuid.UUID, body: CookSave, session: SessionDep, household_id: CurrentHouseholdId, user_id: CurrentUserId) -> CookDishRead:
    """Keep a dish with the heart (it survives new batches), or let it go."""
    repo = SqlCookRepository(session)
    row = await repo.get(user_id, idea_id)
    if row is None:
        raise NotFound("Dish not found")
    row.saved = body.saved
    await repo.commit()
    return _read(_dish(row), await _kitchen(session, household_id))


@router.post("/ideas/{idea_id}/photo", response_model=CookDishRead)
async def upload_cook_photo(
    idea_id: uuid.UUID,
    file: Annotated[UploadFile, File(description="Photo of the cooked dish, JPEG, PNG or WebP, at most 10 MB")],
    session: SessionDep,
    household_id: CurrentHouseholdId,
    user_id: CurrentUserId,
) -> CookDishRead:
    """The user's photo of the dish once cooked (EXIF stripped); the card shows it instead of the style icon, and the
    dish is kept (saved) so a new batch does not drop it."""
    repo = SqlCookRepository(session)
    row = await repo.get(user_id, idea_id)
    if row is None:
        raise NotFound("Dish not found")
    data = await file.read(settings.scan_max_bytes + 1)
    if len(data) > settings.scan_max_bytes:
        raise PayloadTooLarge("The photo is larger than 10 MB")
    image, mime_type = await asyncio.to_thread(clean_image, data)
    ext = {"image/png": "png", "image/webp": "webp"}.get(mime_type, "jpg")
    row.saved = True
    old, row.photo_url = row.photo_url, await storage.get_storage().save(image, f"{idea_id}-{uuid.uuid4().hex[:8]}.{ext}", mime_type, folder="cook")
    await repo.commit()
    if old:
        await _drop_photo(old)
    return _read(_dish(row), await _kitchen(session, household_id))


async def _drop_photo(url: str) -> None:
    try:  # best effort: a photo left in storage is not worth a failed request
        await storage.get_storage().delete(url)
    except Exception:
        log.exception("Could not delete cook photo %s", url)


@router.get("/ideas/{idea_id}/meal", response_model=DishDraftRead)
async def cook_meal_draft(idea_id: uuid.UUID, session: SessionDep, user_id: CurrentUserId) -> DishDraftRead:
    """One person's portion of a cooked dish as a meal-log draft (the USDA foods matched when the dish was made), for
    the user to correct and save with POST /meals like a dish photo's draft. Staples count only when matched."""
    row = await SqlCookRepository(session).get(user_id, idea_id)
    if row is None:
        raise NotFound("Dish not found")
    d = _dish(row)
    foods = await SqlMealRepository(session).foods([i.fdc_id for i in d.ingredients if i.fdc_id is not None])
    return DishDraftRead(
        dish=d.name,
        ingredients=[
            DraftIngredientRead(
                label=i.label, name=i.usda_name or i.label, grams=min(meals.MAX_GRAMS, max(1.0, round(i.grams))),
                food=_food(foods[i.fdc_id]) if i.fdc_id in foods else None,
            )
            for i in d.ingredients
            if i.grams > 0
        ],
    )  # fmt: skip


@router.get("/week", response_model=CookWeekRead)
async def cook_week(session: SessionDep, household_id: CurrentHouseholdId, user_id: CurrentUserId) -> CookWeekRead:
    """The user's dishes laid over the next seven dinners so food that spoils first is eaten first (Semi-Fresh food only
    today, spoiled food never); the food to use soon that no dinner uses is listed apart."""
    kitchen = await _kitchen(session, household_id)
    planned, left = cook.week(await SqlCookRepository(session).all(user_id), kitchen)
    today = date.today()
    return CookWeekRead(
        days=[PlannedDinnerRead(day=today + timedelta(days=n), dish=_read(d, kitchen) if d else None) for n, d in enumerate(planned)],
        leftovers=[LeftoverRead(entry_id=s.entry_id, name=s.name, freshness=s.freshness) for s in left],
    )
