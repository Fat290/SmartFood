"""Cook tab (user decision 2026-12-05): dishes the AI proposes from the kitchen, food to use soon first and spoiled food
never (domain/cook.py), each user's own; a heart keeps one across batches. The week menu is in plan_router.py."""

import asyncio
import logging
import uuid
from dataclasses import replace
from datetime import date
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
    TONIGHT,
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
    take: float | None = Field(..., description="What the dish takes of that entry, in its unit; null: the units do not convert, the user says")
    entry_unit: Unit | None = Field(..., description="Unit of quantity_left and take")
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


async def _kitchen(session: SessionDep, household_id: uuid.UUID) -> cook.Kitchen:
    today = date.today()
    active = await SqlEntryRepository(session).list(household_id, None, "active", None)
    return cook.Kitchen(
        [Stock(e.id, e.food_item_id, e.freshness_state, inventory_rules.days_left(e, today), e.name) for e in active],
        {e.id: (e.quantity, e.unit) for e in active},
    )


def ingredient_read(c: cook.Checked) -> CookIngredientRead:
    i = c.ingredient
    return CookIngredientRead(
        label=i.label, quantity=float(i.quantity) if i.quantity is not None else None, unit=i.unit, staple=i.staple, entry_id=c.entry_id,  # type: ignore[arg-type]
        quantity_left=float(c.quantity_left) if c.quantity_left is not None else None, take=float(c.take) if c.take is not None else None,
        entry_unit=c.entry_unit, use_soon=c.use_soon, grams=i.grams, fdc_id=i.fdc_id,  # type: ignore[arg-type]
    )  # fmt: skip


def _read(d: cook.Dish, kitchen: cook.Kitchen) -> CookDishRead:
    assert d.id is not None
    return CookDishRead(
        id=d.id, name=d.name, style=d.style, minutes=d.minutes, servings=d.servings, summary=d.summary, steps=d.steps,  # type: ignore[arg-type]
        saved=d.saved, photo_url=d.photo_url,
        ingredients=[ingredient_read(c) for c in cook.check(d, kitchen)],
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


async def ask_ai(
    session: SessionDep, user_id: uuid.UUID, task: str, kitchen: cook.Kitchen, servings: int, minutes: int, avoid: list[str], language: str | None,
    profile: dict[str, list[str]], allergies: list[str],
) -> tuple[list[cook.Dish], list[Stock]]:
    """The model's raw dishes for `task` and the numbered food it was shown (spoiled food never). Counts against the
    user's daily asks; every failure becomes an error the app can show. The caller cleans the dishes (cook.clean)."""
    writer = get_cook_writer()
    if writer is None:
        raise Unavailable("AI dishes are not set up on this server")
    ASKS.hit(str(user_id))
    shown = cook.usable(kitchen.stock)[:60]
    prompt = PROMPT.format(
        task=task, minutes=minutes, avoid=", ".join(avoid) or "none",
        language="Vietnamese" if (language or "").lower().startswith("vi") else "English",
        profile="\n".join(f"- {k}: {', '.join(v) or 'none'}" for k, v in {**profile, "Allergies (never use)": allergies}.items()),
        kitchen=kitchen_text(shown, kitchen.quantities),
    )  # fmt: skip
    try:
        return await asyncio.wait_for(writer.dishes(prompt, shown, servings), timeout=settings.inference_timeout_seconds * 2), shown
    except Exception as exc:
        log.exception("Cook ideas failed")
        if is_rate_limited(exc):
            raise TooManyRequests("The AI has reached its limit for now; try again later") from exc
        if is_overloaded(exc) or isinstance(exc, TimeoutError):
            raise Unavailable("The AI is busy right now; try again in a moment") from exc
        raise Unavailable("The AI could not suggest dishes now; try again") from exc


async def with_usda(session: SessionDep, dishes: list[cook.Dish]) -> list[cook.Dish]:
    """Each ingredient matched to a USDA food, so a cooked dish is logged with figures from USDA, never the model's."""
    repo = SqlMealRepository(session)
    matched = []
    for d in dishes:
        ings = []
        for i in d.ingredients:
            row = next((f for f in await repo.closest(i.usda_name, 5, MIN_MATCH) if meals.same_food(i.usda_name, f.description)), None) if i.usda_name else None
            ings.append(replace(i, fdc_id=row.fdc_id if row else None))
        matched.append(replace(d, ingredients=ings))
    return matched


@router.post("/ideas", response_model=CookIdeasRead)
async def ask_cook_ideas(
    body: CookAsk, session: SessionDep, household_id: CurrentHouseholdId, user_id: CurrentUserId, accept_language: str | None = Header(None)
) -> CookIdeasRead:
    """New dishes in place of those not saved: food to use soon first, spoiled food never, the user's tools, diet,
    tastes and allergies (allergens are also filtered out by code). Each ingredient is matched to a USDA food so a
    cooked dish can be logged with figures from USDA, never from the model."""
    kitchen = await _kitchen(session, household_id)
    user = await session.get(User, user_id)
    profile = KitchenProfile.model_validate(user.kitchen_profile if user else {})
    repo = SqlCookRepository(session)
    current = await repo.all(user_id)
    raw, shown = await ask_ai(
        session, user_id, TONIGHT.format(servings=body.servings), kitchen, body.servings, body.max_minutes or 120, [d.name for d in current], accept_language,
        {
            "Tools for this meal (use no other)": list(body.equipment if body.equipment is not None else profile.equipment),
            "Kind of dish wanted this time": [WANTED[s] for s in body.styles], "Diet rules": profile.diet, "Usual tastes": profile.tastes,
        },
        profile.allergies,
    )  # fmt: skip
    dishes = cook.clean(raw, shown, list(profile.allergies), {d.name for d in current if d.saved})
    limit = min(body.max_minutes or 240, 15 if "quick" in body.styles and len(body.styles) == 1 else 240)
    dishes = [d for d in dishes if d.minutes <= limit]  # the time the user picked is a limit, not a hint
    dropped = await repo.replace_unsaved(user_id, await with_usda(session, dishes), cook.stock_key(kitchen.stock))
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
