"""Cook tab (user decision 2026-12-05): dishes the AI proposes from the kitchen, food to use soon first and spoiled food
never (domain/cook.py), each user's own; a heart keeps one across batches. The week menu is in plan_router.py."""

import asyncio
import logging
import uuid
from dataclasses import replace
from datetime import date, timedelta
from typing import Annotated, Literal

from fastapi import APIRouter, File, Header, Query, UploadFile
from pydantic import BaseModel, Field

from app.core.config import settings
from app.core.deps import CurrentHouseholdId, CurrentUserId, SessionDep
from app.core.exceptions import NotFound, PayloadTooLarge, TooManyRequests, Unavailable
from app.core.gemini import is_overloaded, is_rate_limited
from app.core.rate_limit import Limit
from app.modules.advisory.domain import cook, meals
from app.modules.advisory.domain.recipes import VIETNAMESE, Stock, Suggestion, browse
from app.modules.advisory.domain.shopping_ideas import _allergic
from app.modules.advisory.infrastructure.cook_ai import (
    PICK_PROMPT,
    PROMPT,
    TONIGHT,
    get_cook_writer,
    kitchen_text,
)
from app.modules.advisory.infrastructure.cook_repository import SqlCookRepository, _dish
from app.modules.advisory.infrastructure.meal_repository import SqlMealRepository
from app.modules.advisory.infrastructure.models import CookPick
from app.modules.advisory.infrastructure.plan_repository import SqlPlanRepository
from app.modules.advisory.infrastructure.repository import SqlAdvisoryRepository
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
PICK_ASKS = Limit(10, 24 * 3600, "AI picks used up for today")  # 10 a day per user (user decision 2026-12-20)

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
    recipe_id: uuid.UUID | None = Field(None, description="The library recipe it was copied from; null: written by the AI")
    image_url: str | None = Field(None, description="The library recipe's photo, from its source")
    source_url: str | None = Field(None, description="Where the library recipe comes from")
    nutrition: dict[str, list[float | str]] | None = Field(
        None, description="One serving of the library recipe, summed from USDA FoodData Central rows: {nutrient: [amount, unit]}; null: not enough data"
    )


class LibraryCardRead(BaseModel):
    recipe_id: uuid.UUID
    name: str
    style: Style = Field(..., description="Picks the card's icon and colour when there is no photo")
    image_url: str | None
    minutes: int = Field(..., description="Total time, preparation included")
    servings: int = Field(..., description="People the recipe is written for")
    vietnamese: bool = Field(..., description="A Vietnamese dish (Bách hoá Xanh or written for the app), not a translated one")
    have: int = Field(..., description="Fresh ingredients at home now (seasonings left out)")
    need: int = Field(..., description="Fresh ingredients the recipe takes")
    use_soon: int = Field(..., description="Of those at home, how many should be used soon")
    kcal: float | None = Field(..., description="One serving's energy from USDA rows; null: not enough data")


class LibraryRead(BaseModel):
    items: list[LibraryCardRead]
    total: int = Field(..., description="Recipes that fit, for paging")


class PickAsk(BaseModel):
    equipment: list[Equipment] | None = Field(None, description="Tools for this meal; null: those in the kitchen profile")
    styles: list[Wanted] = Field(default_factory=list, max_length=2, description="Kinds of dish wanted this time; empty: any")
    max_minutes: int | None = Field(None, ge=10, le=240, description="Longest total time; null: any")
    wish: str = Field("", max_length=200, description="What the user feels like eating, in their own words")


class PickCardRead(LibraryCardRead):
    reason: str = Field(..., description="The AI's one line on why it suits the user now; empty: none")


class PicksRead(BaseModel):
    items: list[PickCardRead] = Field(..., description="Best first; empty: nothing asked yet or nothing fits")
    ask: PickAsk | None = Field(..., description="The choices they were picked for (to ask again); null: never asked")
    note: Literal["unavailable", "limit", "failed"] | None = Field(
        ..., description="Why the code's order stands in for the AI: not set up, today's picks used up, the AI failed; null: picked by the AI"
    )
    stale: bool = Field(..., description="The kitchen changed (food added, used up or changed state) since they were picked")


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
        saved=d.saved, photo_url=d.photo_url, recipe_id=d.recipe_id, image_url=d.image_url, source_url=d.source_url,
        nutrition=(d.nutrition or {}).get("per_serving"), ingredients=[ingredient_read(c) for c in cook.check(d, kitchen)],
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


@router.get("/library", response_model=LibraryRead)
async def list_library(
    session: SessionDep,
    household_id: CurrentHouseholdId,
    user_id: CurrentUserId,
    q: Annotated[str, Query(max_length=80, description="Part of the name, either language, diacritics optional")] = "",
    equipment: Annotated[list[Equipment] | None, Query(description="Tools for this meal; none given: those in the kitchen profile")] = None,
    styles: Annotated[list[Wanted], Query(max_length=2, description="Kinds of dish wanted; empty: any")] = [],  # noqa: B006  # FastAPI copies query defaults
    max_minutes: Annotated[int | None, Query(ge=10, le=240, description="Longest total time; null: any")] = None,
    vietnamese: Annotated[bool, Query(description="Only Vietnamese dishes")] = False,
    limit: Annotated[int, Query(ge=1, le=60)] = 24,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> LibraryRead:
    """The recipe library (user decision 2026-12-19, in place of the AI's six dishes): recipes that fit this meal's
    tools, kinds and time, those using food to use soon first, then the share of their fresh food at home (seasonings
    left out), spoiled food never at home. Recipes naming one of the user's allergies are left out."""
    found, _, _ = await _browse(session, user_id, household_id, PickAsk(equipment=equipment, styles=styles, max_minutes=max_minutes), q, vietnamese)
    return LibraryRead(total=len(found), items=[_card(s) for s in found[offset : offset + limit]])


async def _browse(
    session: SessionDep, user_id: uuid.UUID, household_id: uuid.UUID, ask: PickAsk, q: str = "", vietnamese: bool = False
) -> tuple[list[Suggestion], cook.Kitchen, KitchenProfile]:
    user = await session.get(User, user_id)
    profile = KitchenProfile.model_validate(user.kitchen_profile if user else {})
    kitchen = await _kitchen(session, household_id)
    found = browse(
        await SqlAdvisoryRepository(session).recipes(), kitchen.stock, query=q, equipment=set(ask.equipment if ask.equipment is not None else profile.equipment),
        styles=set(ask.styles), max_minutes=ask.max_minutes, vietnamese=vietnamese, allergic=lambda name: _allergic(name, list(profile.allergies)),
    )  # fmt: skip
    return found, kitchen, profile


def _card(s: Suggestion) -> LibraryCardRead:
    return LibraryCardRead(
        recipe_id=s.recipe.id, name=s.recipe.name, style=cook.from_recipe(s.recipe).style, image_url=s.recipe.image_url,  # type: ignore[arg-type]
        minutes=s.recipe.prep_time_minutes, servings=s.recipe.base_servings, vietnamese=s.recipe.source in VIETNAMESE,
        have=sum(u.entry_id is not None for u in s.uses), need=len(s.uses), use_soon=sum(u.use_soon for u in s.uses),
        kcal=_kcal(s),
    )  # fmt: skip


def _kcal(s: Suggestion) -> float | None:
    return ((s.recipe.nutrition or {}).get("per_serving", {}).get("energy_kcal") or [None])[0]


async def _picks(session: SessionDep, user_id: uuid.UUID, household_id: uuid.UUID) -> PicksRead:
    row = await session.get(CookPick, user_id)
    if row is None:
        return PicksRead(items=[], ask=None, note=None, stale=False)
    ask = PickAsk.model_validate(row.ask)
    found, kitchen, _ = await _browse(session, user_id, household_id, ask)
    fits = {s.recipe.id: s for s in found}  # a recipe gone or no longer fitting (a new allergy) is left out
    return PicksRead(
        items=[PickCardRead(**_card(fits[rid]).model_dump(), reason=p["reason"]) for p in row.picks if (rid := uuid.UUID(p["recipe_id"])) in fits],
        ask=ask, note=row.note, stale=row.stock_key != cook.stock_key(kitchen.stock),  # type: ignore[arg-type]
    )  # fmt: skip


@router.get("/picks", response_model=PicksRead)
async def list_cook_picks(session: SessionDep, household_id: CurrentHouseholdId, user_id: CurrentUserId) -> PicksRead:
    """The dishes picked for the user's last ask, checked against the kitchen now."""
    return await _picks(session, user_id, household_id)


@router.post("/picks", response_model=PicksRead)
async def pick_cook_dishes(
    body: PickAsk, session: SessionDep, household_id: CurrentHouseholdId, user_id: CurrentUserId, accept_language: str | None = Header(None)
) -> PicksRead:
    """The AI picks 15 of the library's best fits by code (tools, kinds, time, allergies; use-soon food first) for this
    user: what they wish for, their kitchen, diet and tastes, the dishes they hearted, ate lately or planned, and the
    energy left today. It only chooses and gives a reason; names and figures stay the library's. Without the AI, over
    10 asks a day or on a failure the code's order stands, with a note saying why (user decisions 2026-12-20)."""
    found, kitchen, profile = await _browse(session, user_id, household_id, body)
    candidates = found[: cook.CANDIDATES]
    writer = get_cook_writer()
    note: Literal["unavailable", "limit", "failed"] | None = None
    raw: list[tuple[int, str]] = []
    if writer is None:
        note = "unavailable"
    elif candidates:
        try:
            PICK_ASKS.hit(str(user_id))
            prompt = await _pick_prompt(session, user_id, household_id, body, candidates, kitchen, profile, accept_language)
            raw = await asyncio.wait_for(writer.picks(prompt), timeout=settings.inference_timeout_seconds * 2)
        except TooManyRequests:
            note = "limit"
        except Exception as exc:
            log.exception("Cook picks failed")
            note = "limit" if is_rate_limited(exc) else "failed"
    values = {
        "picks": [{"recipe_id": str(rid), "reason": why} for rid, why in cook.choose(raw, [s.recipe.id for s in candidates])],
        "ask": body.model_dump(mode="json"), "stock_key": cook.stock_key(kitchen.stock), "note": note,
    }  # fmt: skip
    row = await session.get(CookPick, user_id)
    if row is None:
        session.add(CookPick(user_id=user_id, **values))
    else:
        for key, value in values.items():
            setattr(row, key, value)
    await session.commit()
    return await _picks(session, user_id, household_id)


async def _pick_prompt(
    session: SessionDep, user_id: uuid.UUID, household_id: uuid.UUID, ask: PickAsk, candidates: list[Suggestion], kitchen: cook.Kitchen,
    profile: KitchenProfile, language: str | None,
) -> str:
    """What the AI is told. Body data never goes (CLAUDE.md §1b): only the kcal left today, from the user's own target."""
    today = date.today()
    liked = [d.name for d in await SqlCookRepository(session).all(user_id) if d.saved]
    meal_repo = SqlMealRepository(session)
    eaten = [m.dish_name for m in await meal_repo.eaten(user_id, 10)]
    planned = [m.dish.name for m in await SqlPlanRepository(session, household_id).between(today, today + timedelta(days=6)) if not m.cooked]
    left = None
    if profile.daily_kcal_target:
        left = profile.daily_kcal_target - sum(float((m.totals.get("energy_kcal") or [0])[0]) for m in await meal_repo.day(user_id, today))
    about = {
        "What they feel like eating now": f'"{ask.wish}"' if ask.wish.strip() else "nothing written",
        "Kinds of dish asked": ", ".join(WANTED[s] for s in ask.styles) or "any",
        "Diet rules and goals": ", ".join([*profile.diet, *profile.goals]) or "none",
        "Usual tastes": ", ".join(profile.tastes) or "none",
        "Dishes they liked": ", ".join(liked[:10]) or "none",
        "Eaten lately": ", ".join(eaten) or "none",
        "Planned for the coming days": ", ".join(planned[:14]) or "none",
        "Energy left today": f"{max(0, round(left))} kcal" if left is not None else "unknown",
    }
    recipes = "\n".join(
        f"{n}. {s.recipe.name} | {s.recipe.prep_time_minutes} min | {sum(u.entry_id is not None for u in s.uses)}/{len(s.uses)} | "
        f"{', '.join(u.ingredient.name for u in s.uses if u.use_soon) or 'no'} | {round(k) if (k := _kcal(s)) else '?'}"
        for n, s in enumerate(candidates, start=1)
    )
    return PICK_PROMPT.format(
        count=cook.PICKS, language="Vietnamese" if (language or "").lower().startswith("vi") else "English",
        profile="\n".join(f"- {k}: {v}" for k, v in about.items()), kitchen=kitchen_text(cook.usable(kitchen.stock)[:60], kitchen.quantities), recipes=recipes,
    )  # fmt: skip


@router.post("/library/{recipe_id}", response_model=CookDishRead)
async def open_library_recipe(recipe_id: uuid.UUID, session: SessionDep, household_id: CurrentHouseholdId, user_id: CurrentUserId) -> CookDishRead:
    """The user's copy of a library recipe, checked against the kitchen like an AI dish, so the heart, the week menu
    and "cooked" work the same. Opening another recipe replaces a copy that was not saved, as a new batch did."""
    recipe = next((r for r in await SqlAdvisoryRepository(session).recipes(recipe_id) if r.source != "seed"), None)
    if recipe is None:
        raise NotFound("Recipe not found")
    kitchen = await _kitchen(session, household_id)
    repo = SqlCookRepository(session)
    row, dropped = await repo.copy_of(user_id, cook.from_recipe(recipe), cook.stock_key(kitchen.stock))
    await repo.commit()
    for url in dropped:
        await _drop_photo(url)
    return _read((await repo.dishes([row]))[0], kitchen)


@router.patch("/ideas/{idea_id}", response_model=CookDishRead)
async def save_cook_idea(idea_id: uuid.UUID, body: CookSave, session: SessionDep, household_id: CurrentHouseholdId, user_id: CurrentUserId) -> CookDishRead:
    """Keep a dish with the heart (it survives new batches), or let it go."""
    repo = SqlCookRepository(session)
    row = await repo.get(user_id, idea_id)
    if row is None:
        raise NotFound("Dish not found")
    row.saved = body.saved
    await repo.commit()
    return _read((await repo.dishes([row]))[0], await _kitchen(session, household_id))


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
    return _read((await repo.dishes([row]))[0], await _kitchen(session, household_id))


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
