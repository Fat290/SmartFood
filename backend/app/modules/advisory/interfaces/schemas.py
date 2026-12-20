import uuid
from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, Field

from app.modules.advisory.domain.notifications import NotificationType
from app.modules.identity.domain.entities import Equipment
from app.modules.inventory.domain.entities import Unit
from app.modules.inventory.interfaces.schemas import EntryRead

MealStyle = Literal["quick", "light", "soup", "stirfry", "snack"]


class PredictRequest(BaseModel):
    entry_ids: list[uuid.UUID] | None = Field(None, description="Entries to (re)calculate; null for every active entry")


class ZoneAdviceRead(BaseModel):
    zone: Literal["Pantry", "Fridge", "Freezer"] = Field(..., description="Storage zone")
    window: str | None = Field(..., description="FoodKeeper storage time there, as written, e.g. '1-2 Weeks'")
    tip: str | None = Field(..., description="FoodKeeper tip for that zone")
    use_by: date | None = Field(..., description="Purchase day + the shortest FoodKeeper time there")
    remaining_days: int | None = Field(..., description="Days from today to use_by")


class StorageAdviceRead(BaseModel):
    """Preservation Inspector: USDA FoodKeeper by zone for one entry (rule-based, not AI). Semi-Fresh and Rotten food
    gets no zones, only its hard-coded advice (rule 1)."""

    entry_id: uuid.UUID = Field(..., description="Inventory entry")
    zone: Literal["Pantry", "Fridge", "Freezer"] = Field(..., description="Where it is now")
    advice: str | None = Field(..., description="Hard-coded advice for its state")
    record: str | None = Field(..., description="FoodKeeper product it was matched to, e.g. 'Tomatoes'; null: no match")
    record_id: int | None = Field(..., description="FoodKeeper record id")
    zones: list[ZoneAdviceRead] = Field(..., description="Current zone first, then the other zones FoodKeeper documents")


class PredictionRead(BaseModel):
    entry_id: uuid.UUID = Field(..., description="Inventory entry")
    name: str = Field(..., description="Food name")
    remaining_days: int | None = Field(..., description="Days to the use-by date; always null for Semi-Fresh and Rotten")
    use_by: date | None = Field(..., description="Predicted use-by date; null for Semi-Fresh and Rotten (rule 1)")
    method: Literal["foodkeeper_rule", "catalog_default", "manual"] = Field(..., description="Where the number came from")
    source: str | None = Field(..., description="FoodKeeper record used, e.g. 'Tomatoes (record 123), 1-2 Weeks'")


class CalendarOutcomeRead(BaseModel):
    name: str = Field(..., description="Food name")
    reason: str | None = Field(..., description="Why it was thrown away, or the planned dish it went into")


class CalendarDay(BaseModel):
    day: date = Field(..., description="Calendar day")
    entries: list[EntryRead] = Field(..., description="Active entries reaching their date that day, most urgent first")
    used: list[CalendarOutcomeRead] = Field(..., description="Food used that day, each name once")
    discarded: list[CalendarOutcomeRead] = Field(..., description="Food thrown away that day, each name once")


class CalendarRead(BaseModel):
    month: str = Field(..., description="YYYY-MM")
    days: list[CalendarDay] = Field(..., description="Only days with something due, used or thrown away")


class NotificationRead(BaseModel):
    id: uuid.UUID = Field(..., description="Notification id")
    inventory_entry_id: uuid.UUID | None = Field(..., description="Entry it is about")
    type: NotificationType = Field(..., description="Kind of reminder")
    message: str = Field(..., description="Hard-coded text from the state, never generated")
    is_read: bool = Field(..., description="Read by the user")
    scheduled_at: datetime = Field(..., description="When it was raised")


class RecipeFilters(BaseModel):
    available_equipment: list[Equipment] = Field(default_factory=list, description="Kitchen tools at hand; empty: no filter")
    cuisine_style: list[MealStyle] = Field(default_factory=list, description="Meal styles wanted; empty: any")
    max_prep_time: int | None = Field(None, ge=5, le=300, description="Minutes at most, 5-300")
    servings: int = Field(2, ge=1, le=20, description="People to cook for; quantities scale to it")


class SuggestRequest(RecipeFilters):
    prioritize_expiring: bool = Field(True, description="Rank recipes that use up Semi-Fresh or soon-dated food first")


class IngredientRead(BaseModel):
    food_item_id: uuid.UUID | None = Field(..., description="Catalogue food; null when the recipe names a food outside the catalogue")
    name: str = Field(..., description="Food name")
    quantity: float | None = Field(..., description="Scaled to the servings asked for")
    unit: Unit | None = Field(..., description="Unit of quantity")
    entry_id: uuid.UUID | None = Field(..., description="Inventory entry that covers it; null when missing")
    use_soon: bool = Field(..., description="It is Semi-Fresh or reaches its date within 3 days")


class RecipeSuggestionRead(BaseModel):
    recipe_id: uuid.UUID = Field(..., description="Recipe id")
    name: str = Field(..., description="Recipe name")
    description: str | None = Field(..., description="Short description")
    prep_time_minutes: int = Field(..., description="Minutes")
    difficulty: str = Field(..., description="easy, medium or hard")
    required_equipment: list[str] = Field(..., description="Any one of these tools is enough")
    styles: list[str] = Field(..., description="Meal styles")
    servings: int = Field(..., description="Servings the quantities are for")
    match_percentage: int = Field(..., description="Share of ingredients at home (spoiled food never counts)")
    match_score: int = Field(..., description="Ranking score: match plus a bonus per use-soon ingredient")
    matched_ingredients: list[IngredientRead] = Field(..., description="Ingredients at home")
    missing_ingredients: list[IngredientRead] = Field(..., description="Ingredients to buy")
    instructions: list[str] = Field(..., description="Steps")


class MealPlanRequest(RecipeFilters):
    days: int = Field(7, ge=1, le=7, description="Days to plan, today first")


class PlannedDayRead(BaseModel):
    day: date = Field(..., description="The day of this dinner")
    meal: RecipeSuggestionRead | None = Field(..., description="null: no recipe fits with what is left")


class UnplannedRead(BaseModel):
    entry_id: uuid.UUID = Field(..., description="Inventory entry")
    name: str = Field(..., description="Food name")
    freshness: str | None = Field(..., description="Semi-Fresh, or Fresh / unchecked with a near date")


class MealPlanRead(BaseModel):
    days: list[PlannedDayRead] = Field(..., description="One dinner a day; each recipe and each entry used once")
    unplanned: list[UnplannedRead] = Field(..., description="Use-soon food no planned meal uses: eat it some other way")
