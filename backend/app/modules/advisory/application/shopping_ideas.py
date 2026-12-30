"""AI shopping ideas for one user (2026-11-27): one batch a day, kept until each is added to the shared list or
dismissed. The model proposes; domain/shopping_ideas.py decides what is shown; the user adds each with a tap."""

import uuid
from datetime import date
from decimal import Decimal
from typing import Any, Protocol

from app.core import gemini
from app.core.exceptions import NotFound, TooManyRequests, Unavailable
from app.core.rate_limit import AI_CALLS, Limit, spend
from app.modules.advisory.domain.shopping_ideas import Idea, clean, context_text
from app.modules.advisory.infrastructure.ideas_repository import SqlIdeaRepository
from app.modules.inventory.application import shopping as shopping_cases
from app.modules.inventory.domain.entities import ShoppingItem
from app.modules.inventory.domain.repositories import (
    CatalogRepository,
    ShoppingRepository,
)

# The model calls behind "once a day": the stored batch alone let a batch that code filtered down to nothing, or N
# requests at once, each call the model again. 3, so a failed call can be tried again
ASKS = Limit(3, 24 * 3600, "You have had today's ideas; ask again tomorrow")


class IdeaWriter(Protocol):
    async def ideas(self, context: str, people: int, language: str) -> list[Idea]: ...


async def list_ideas(ideas: SqlIdeaRepository, user_id: uuid.UUID, today: date) -> tuple[list[Idea], bool]:
    """The user's open ideas, and whether they may still ask today."""
    return await ideas.open(user_id), not await ideas.asked_on(user_id, today)


async def ask_ideas(
    ideas: SqlIdeaRepository,
    writer: IdeaWriter | None,
    user_id: uuid.UUID,
    today: date,
    *,
    profile: dict[str, Any],
    stock: list[str],
    finished: list[str],
    missing: list[str],
    dishes: list[str],
    on_list: set[str],
    language: str,
) -> list[Idea]:
    """Once a day per user: a batch of at most six checked ideas, added to the open ones."""
    if writer is None:
        raise Unavailable("AI ideas are not set up on this server")
    if await ideas.asked_on(user_id, today):
        raise TooManyRequests("You have had today's ideas; ask again tomorrow")
    spend((ASKS, str(user_id), 1), (AI_CALLS, "all", 1))
    try:
        raw = await writer.ideas(context_text(profile, stock, finished, missing, dishes), int(profile.get("household_size") or 2), language)
    except Exception as exc:
        if gemini.is_rate_limited(exc):
            raise TooManyRequests("The AI has reached its limit for now; try again later") from exc
        if gemini.is_overloaded(exc):
            raise Unavailable("The AI is busy right now; try again in a moment") from exc
        raise
    await ideas.add_many(user_id, today, clean(raw, list(profile.get("allergies") or []), on_list))
    await ideas.commit()
    return await ideas.open(user_id)


async def add_idea(
    ideas: SqlIdeaRepository,
    shopping: ShoppingRepository,
    catalog: CatalogRepository,
    household_id: uuid.UUID,
    user_id: uuid.UUID,
    idea_id: uuid.UUID,
    quantity: Decimal | None,
) -> ShoppingItem:
    """The user took an idea: it goes on the shared list (summed with the same food already there) and leaves theirs."""
    idea = await ideas.get_open(user_id, idea_id)
    if idea is None:
        raise NotFound("Idea not found")
    await ideas.set_status(idea_id, "added")  # committed with the list item below
    return await shopping_cases.add_item(
        shopping,
        catalog,
        household_id,
        user_id,
        name=idea.name,
        quantity=quantity or idea.quantity,
        unit=idea.unit,
        zone=idea.zone,  # type: ignore[arg-type]  # clean() keeps it to a Zone
        category=idea.category,
    )


async def dismiss_idea(ideas: SqlIdeaRepository, user_id: uuid.UUID, idea_id: uuid.UUID) -> None:
    if await ideas.get_open(user_id, idea_id) is None:
        raise NotFound("Idea not found")
    await ideas.set_status(idea_id, "dismissed")
    await ideas.commit()
