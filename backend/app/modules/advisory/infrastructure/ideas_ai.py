"""Gemini proposes shopping ideas for one user from their kitchen context (2026-11-27). Names, amounts and a reason
only; domain/shopping_ideas.py filters what it returns before anyone sees it."""

from decimal import Decimal
from functools import cache
from typing import Literal

from pydantic import BaseModel, Field

from app.core import gemini
from app.core.config import settings
from app.modules.advisory.domain.shopping_ideas import Idea


class IdeaGuess(BaseModel):
    name: str = Field(description="The food to buy, as a shopper would write it, in the user's language")
    quantity: float = Field(description="How much to buy for the household for about a week")
    unit: Literal["pcs", "g", "kg", "ml", "l", "pack", "bunch", "bulb"]
    zone: Literal["Fridge", "Freezer", "Pantry"] = Field(description="Where it is kept once bought")
    category: Literal["Vegetables", "Fruit", "Meat", "Seafood", "Dairy & Eggs", "Dry Goods", "Other"]
    reason: str = Field(description="One short line on why, tied to the user's context, without any number")


class IdeaList(BaseModel):
    ideas: list[IdeaGuess] = Field(description="Six ideas, most useful first")


PROMPT = """You help one person plan their grocery shopping. From their kitchen context below, propose six foods to buy.

Rules:
- Use the context: their eating goals and diet, what ran out or was thrown away lately, what is in the fridge, the
  ingredients missing for recipes they could cook, and the dishes they ate recently (for balance and variety).
- Never propose a food they are allergic to or that their diet rules out. Never propose what is already on the list.
- Prefer fresh foods: vegetables, fruit, meat, fish, eggs, dairy. Amounts for {people} people for about a week.
- reason: one short line in {language}, tied to their context, e.g. "you used it up lately", "more protein for your
  goal", "missing for a stir-fry you can cook". Never write numbers or digits, calories, nutrients, prices, health
  claims or medical advice.
- name and reason in {language}.

Kitchen context:
{context}"""


class GeminiIdeaWriter:
    def __init__(self, model: str) -> None:
        self.model = model
        self._client = gemini.client()

    async def ideas(self, context: str, people: int, language: str) -> list[Idea]:
        prompt = PROMPT.format(context=context, people=people, language=language)
        found = await gemini.ask_json(self._client, self.model, prompt, None, "", IdeaList)
        return [Idea(g.name, Decimal(str(g.quantity)), g.unit, g.zone, g.category, g.reason) for g in found.ideas]


@cache  # one client for the process
def get_idea_writer() -> GeminiIdeaWriter | None:
    """None without GEMINI_API_KEY: the shopping list works without ideas."""
    return GeminiIdeaWriter(settings.gemini_model) if settings.gemini_api_key else None
