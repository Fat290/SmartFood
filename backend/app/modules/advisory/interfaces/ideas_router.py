"""AI shopping ideas (2026-11-27): each user's own, asked for with a button once a day, added to the shared list
with a tap."""

import uuid
from dataclasses import asdict
from datetime import date, timedelta
from decimal import Decimal

from fastapi import APIRouter, Header, Response, status
from pydantic import BaseModel, Field

from app.core import events
from app.core.deps import CurrentHouseholdId, CurrentUserId, SessionDep
from app.modules.advisory.application import shopping_ideas, use_cases
from app.modules.advisory.domain.shopping_ideas import Idea
from app.modules.advisory.infrastructure.ideas_ai import get_idea_writer
from app.modules.advisory.infrastructure.ideas_repository import SqlIdeaRepository
from app.modules.advisory.infrastructure.meal_repository import SqlMealRepository
from app.modules.advisory.infrastructure.repository import SqlAdvisoryRepository
from app.modules.identity.infrastructure.models import User
from app.modules.identity.interfaces.schemas import KitchenProfile
from app.modules.inventory.application import shopping as shopping_cases
from app.modules.inventory.domain.entities import Unit, Zone
from app.modules.inventory.infrastructure.repository import (
    SqlCatalogRepository,
    SqlEntryRepository,
    SqlRecordRepository,
    SqlShoppingRepository,
)
from app.modules.inventory.interfaces.schemas import ShoppingItemRead
from app.modules.inventory.interfaces.shopping_router import item_read

router = APIRouter(prefix="/shopping/ideas", tags=["shopping"])


class IdeaRead(BaseModel):
    id: uuid.UUID = Field(..., description="Idea id")
    name: str = Field(..., description="What to buy")
    quantity: float = Field(..., description="How much, for the household")
    unit: Unit = Field(..., description="Unit of quantity")
    zone: Zone = Field(..., description="Where it is kept once bought")
    category: str = Field(..., description="Aisle it goes under")
    reason: str = Field(..., description="Why, in one line without any figure; may be empty")


class IdeasRead(BaseModel):
    ideas: list[IdeaRead] = Field(..., description="The user's open ideas")
    can_ask: bool = Field(..., description="False once today's batch has been asked for")


class IdeaAdd(BaseModel):
    quantity: float | None = Field(None, gt=0, le=9999, description="The amount chosen; defaults to the idea's")


def _read(ideas: list[Idea], can_ask: bool) -> IdeasRead:
    return IdeasRead(ideas=[IdeaRead(**{**asdict(i), "quantity": float(i.quantity)}) for i in ideas], can_ask=can_ask)


@router.get("", response_model=IdeasRead)
async def list_ideas(session: SessionDep, user_id: CurrentUserId) -> IdeasRead:
    """The signed-in user's open ideas and whether they may ask for today's batch."""
    return _read(*await shopping_ideas.list_ideas(SqlIdeaRepository(session), user_id, date.today()))


@router.post("", response_model=IdeasRead)
async def ask_ideas(
    session: SessionDep, household_id: CurrentHouseholdId, user_id: CurrentUserId, accept_language: str | None = Header(None)
) -> IdeasRead:
    """Ask the AI for today's ideas (once a day per user, 429 after): from the user's eating profile, what ran out,
    what is in stock, what recipes miss and what they ate this week. Allergens, foods already on the list and any
    figure in a reason are filtered out by code."""
    today = date.today()
    user = await session.get(User, user_id)
    profile = KitchenProfile.model_validate(user.kitchen_profile if user else {}).model_dump()
    entries, shopping = SqlEntryRepository(session), SqlShoppingRepository(session)
    stock = [f"{e.name} ({e.freshness_state or 'not checked'})" for e in await entries.list(household_id, None, "active", None)]
    finished = [f.name for f in await shopping_cases.suggestions(SqlRecordRepository(session), entries, shopping, household_id, today)]
    recipes = await use_cases.suggest_recipes(
        SqlAdvisoryRepository(session), entries, household_id, today, equipment=set(profile["equipment"]), styles=set(),
        max_minutes=None, servings=profile["household_size"], prioritize_expiring=True,
    )
    missing = sorted({u.ingredient.name for s in recipes[:3] for u in s.uses if u.entry_id is None})
    meals = SqlMealRepository(session)
    dishes = [m.dish_name for d in range(7) for m in await meals.day(user_id, today - timedelta(days=d))]
    on_list = {i.name for i in await shopping.list(household_id) if not i.is_done}
    found = await shopping_ideas.ask_ideas(
        SqlIdeaRepository(session), get_idea_writer(), user_id, today, profile=profile, stock=stock, finished=finished,
        missing=missing, dishes=dishes, on_list=on_list, language="Vietnamese" if (accept_language or "").lower().startswith("vi") else "English",
    )
    return _read(found, False)


@router.post("/{idea_id}/add", response_model=ShoppingItemRead, status_code=status.HTTP_201_CREATED)
async def add_idea(idea_id: uuid.UUID, body: IdeaAdd, session: SessionDep, household_id: CurrentHouseholdId, user_id: CurrentUserId) -> ShoppingItemRead:
    """Put an idea on the shared list (summed with the same food already there); it leaves the user's ideas."""
    shopping = SqlShoppingRepository(session)
    item = await shopping_ideas.add_idea(
        SqlIdeaRepository(session), shopping, SqlCatalogRepository(session), household_id, user_id, idea_id,
        Decimal(str(body.quantity)) if body.quantity else None,
    )
    events.publish(household_id, user_id, "shopping", "added", item.name)
    return await item_read(shopping, item)


@router.delete("/{idea_id}", status_code=status.HTTP_204_NO_CONTENT)
async def dismiss_idea(idea_id: uuid.UUID, session: SessionDep, user_id: CurrentUserId) -> Response:
    await shopping_ideas.dismiss_idea(SqlIdeaRepository(session), user_id, idea_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
