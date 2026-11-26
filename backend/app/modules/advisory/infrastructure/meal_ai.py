"""Gemini reads a photo of a cooked dish for the meal log: the dish, its ingredients and their grams. It returns
names and weights only; the figures come from USDA FoodData Central (domain/meals.py)."""

from functools import cache

from pydantic import BaseModel, Field

from app.core import gemini
from app.core.config import settings


class DishIngredient(BaseModel):
    name: str = Field(description="The USDA FoodData Central (SR Legacy) description it would be filed under, in USDA's style, e.g. 'Rice noodles, cooked', 'Mung beans, mature seeds, sprouted, raw', 'Soup, beef broth or bouillon, ready-to-serve', 'Sauce, fish, ready-to-serve'")
    label: str = Field(description="Short Vietnamese name of the ingredient for the user, e.g. 'Bánh phở'")
    grams: float = Field(description="Estimated edible weight in grams of this ingredient in the portion shown")


class DishGuess(BaseModel):
    dish: str = Field(description="The dish as people call it, in Vietnamese for a Vietnamese dish, e.g. 'Phở bò'; empty if there is no food")
    ingredients: list[DishIngredient] = Field(description="Every visible ingredient of the portion; empty if there is no food")


PROMPT = """You help a user log what they ate. Look at the photo of a cooked dish or meal and estimate one portion as shown.

Rules:
- dish: the dish name as people say it (Vietnamese for Vietnamese food, e.g. "Cơm tấm sườn", "Phở bò"; else English).
- ingredients: every visible component of the portion, including rice, noodles, meat, vegetables, sauce, broth and cooking oil when they are clearly there. Merge tiny garnishes into one item.
- name: the USDA FoodData Central (SR Legacy) description the ingredient would be filed under, written in USDA's own style "Food, part, state as eaten", e.g. "Rice, white, long-grain, regular, cooked", "Pork, fresh, loin, cooked, broiled", "Sauce, fish, ready-to-serve", "Soup, beef broth or bouillon, ready-to-serve", "Lettuce, green leaf, raw". Broth is the ready-to-serve kind, never the dry cube.
- label: the short Vietnamese name of that ingredient for the user.
- grams: your best estimate of the edible weight in the portion shown. Use typical Vietnamese portion sizes when the scale is unclear.
- Report only names and weights. Never give calories, nutrients, health advice or diet advice.
- If there is no food in the photo, return an empty dish and an empty list."""


class GeminiDishReader:
    def __init__(self, model: str) -> None:
        self.model = model
        self._client = gemini.client()

    async def read(self, image: bytes, mime_type: str) -> DishGuess:
        return await gemini.ask_json(self._client, self.model, PROMPT, image, mime_type, DishGuess)


@cache  # one client for the process
def get_dish_reader() -> GeminiDishReader | None:
    """None without GEMINI_API_KEY: the meal photo needs the model; the log itself still works by hand."""
    return GeminiDishReader(settings.gemini_model) if settings.gemini_api_key else None
