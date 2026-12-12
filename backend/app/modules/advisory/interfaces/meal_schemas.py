import uuid
from datetime import date, datetime
from typing import Any

from pydantic import BaseModel, Field

from app.modules.advisory.domain.meals import MAX_GRAMS, MealType

NUTRIENTS_DOC = 'Per nutrient [amount, unit], e.g. {"energy_kcal": [165.0, "kcal"], "protein": [31.0, "g"]}'


class FoodRead(BaseModel):
    fdc_id: int = Field(..., description="USDA FoodData Central id")
    description: str = Field(..., description="USDA description, e.g. 'Rice noodles, cooked'")
    per_100g: dict[str, list[Any]] = Field(..., description=f"Shown nutrients per 100 g. {NUTRIENTS_DOC}")


class DraftIngredientRead(BaseModel):
    label: str = Field(..., description="Ingredient name for the user (Vietnamese)")
    name: str = Field(..., description="Generic English name the USDA match was searched with")
    grams: float = Field(..., description="Weight the model guessed; the user corrects it")
    food: FoodRead | None = Field(..., description="Best USDA match; null when none was found (not counted)")


class DishDraftRead(BaseModel):
    """What the photo looks like to the model, for the user to correct. Only names and grams come from the model."""

    dish: str = Field(..., description="Dish name the model gave; empty when it saw no food")
    ingredients: list[DraftIngredientRead] = Field(..., description="Ingredients with their USDA match")


class MealIngredientIn(BaseModel):
    label: str = Field(..., min_length=1, max_length=80, description="Ingredient name as the user confirmed it")
    grams: float = Field(..., gt=0, le=MAX_GRAMS, description="Grams eaten")
    fdc_id: int | None = Field(None, description="USDA food to count it as; null: logged without figures")


class MealCreate(BaseModel):
    dish_name: str = Field(..., min_length=1, max_length=120, description="Dish name")
    eaten_on: date | None = Field(None, description="Today in the client's time zone; default the server's today. Other days are refused")
    meal_type: MealType | None = Field(None, description="Meal of the day; the app guesses it from the local hour")
    ingredients: list[MealIngredientIn] = Field(..., min_length=1, max_length=30, description="What was in it")


class MealIngredientRead(BaseModel):
    label: str = Field(..., description="Ingredient name")
    grams: float = Field(..., description="Grams eaten")
    fdc_id: int | None = Field(..., description="USDA food it was counted as")
    description: str | None = Field(..., description="USDA description it was counted as")
    nutrients: dict[str, list[Any]] = Field(..., description=f"For these grams. {NUTRIENTS_DOC}")


class MealRead(BaseModel):
    id: uuid.UUID = Field(..., description="Meal id")
    dish_name: str = Field(..., description="Dish name")
    eaten_on: date = Field(..., description="Day eaten")
    meal_type: MealType | None = Field(..., description="Meal of the day; null on meals logged before meal types")
    photo_url: str | None = Field(..., description="The dish photo; null when typed in or not uploaded")
    ingredients: list[MealIngredientRead] = Field(..., description="Ingredients with their figures")
    totals: dict[str, list[Any]] = Field(..., description=f"Whole meal, from USDA FoodData Central. {NUTRIENTS_DOC}")
    created_at: datetime = Field(..., description="When it was logged")


class MealSummaryDayRead(BaseModel):
    day: date = Field(..., description="A day with at least one meal logged")
    meals: int = Field(..., description="Meals logged that day")
    kcal: float = Field(..., description="Energy of the day, from USDA FoodData Central")
    photo_url: str | None = Field(..., description="The day's first dish photo; null: none")


class MealSummaryRead(BaseModel):
    """Several days of the log at a glance: the week strip and the month journey."""

    days: list[MealSummaryDayRead] = Field(..., description="Logged days in the range, oldest first; days with none are left out")
    streak: int = Field(..., description="Days in a row with a meal logged, ending today (today not logged yet does not break it)")


class MealDayRead(BaseModel):
    day: date = Field(..., description="The day")
    meals: list[MealRead] = Field(..., description="Meals logged that day, first first")
    totals: dict[str, list[Any]] = Field(..., description=f"The day's sum. {NUTRIENTS_DOC}")
    target_kcal: int | None = Field(..., description="The user's own kcal/day target from the kitchen profile; null: none")
