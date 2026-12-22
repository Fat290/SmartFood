import uuid
from datetime import date, datetime
from decimal import Decimal
from typing import Any

from pgvector.sqlalchemy import Vector
from sqlalchemy import (
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base, UUIDPk, created_at, one_of
from app.modules.inventory.infrastructure.models import UNITS

PREDICTION_METHODS = ("foodkeeper_rule", "catalog_default", "manual")
DIFFICULTIES = ("easy", "medium", "hard")
# shortcut: 768 fits base-size multilingual embedding models; the RAG embedding model is not chosen yet (MEMORY.md).
# Changing it means a migration that rebuilds this column.
EMBEDDING_DIM = 768


class ShelfLifePrediction(UUIDPk, Base):
    __tablename__ = "shelf_life_predictions"
    __table_args__ = (CheckConstraint(one_of("prediction_method", PREDICTION_METHODS), name="prediction_method"),)

    inventory_entry_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("inventory_entries.id", ondelete="CASCADE"), index=True)
    # Food-safety rule 1: Semi-Fresh and Rotten never get a day count, so both stay NULL for them
    predicted_remaining_days: Mapped[Decimal | None] = mapped_column(Numeric(6, 1))
    predicted_use_by_date: Mapped[date | None] = mapped_column(Date)
    prediction_method: Mapped[str] = mapped_column(String(20))
    input_snapshot: Mapped[dict[str, Any]] = mapped_column(JSONB, server_default=text("'{}'::jsonb"))
    confidence: Mapped[Decimal | None] = mapped_column(Numeric(4, 3))
    created_at: Mapped[datetime] = created_at()


class Recipe(UUIDPk, Base):
    __tablename__ = "recipes"
    __table_args__ = (CheckConstraint(one_of("difficulty", DIFFICULTIES), name="difficulty"),)

    name: Mapped[str] = mapped_column(String(160), unique=True)
    description: Mapped[str | None] = mapped_column(Text)
    prep_time_minutes: Mapped[int]
    difficulty: Mapped[str] = mapped_column(String(10))
    required_equipment: Mapped[list[str]] = mapped_column(JSONB, server_default=text("'[]'::jsonb"))
    instructions: Mapped[list[str]] = mapped_column(JSONB, server_default=text("'[]'::jsonb"))
    # Meal styles of the Recipe Wizard (quick, light, soup, stirfry, snack) and the servings the quantities are for
    styles: Mapped[list[str]] = mapped_column(JSONB, server_default=text("'[]'::jsonb"))
    base_servings: Mapped[int] = mapped_column(server_default=text("2"))
    # Where it comes from (user decision 2026-12-19, scripts.import_recipes): seed, themealdb, bachhoaxanh, gemini
    source: Mapped[str] = mapped_column(String(20), server_default=text("'seed'"))
    source_url: Mapped[str | None] = mapped_column(Text)
    name_en: Mapped[str | None] = mapped_column(String(160))
    image_url: Mapped[str | None] = mapped_column(Text)
    # One serving, summed in code from USDA FoodData Central rows (never written by an LLM):
    # {"per_serving": {"energy_kcal": [412.0, "kcal"], ...}, "matched_grams": 610.0, "total_grams": 655.0}
    nutrition: Mapped[dict[str, Any] | None] = mapped_column(JSONB(none_as_null=True))  # SQL NULL, not JSON null


class RecipeIngredient(UUIDPk, Base):
    __tablename__ = "recipe_ingredients"
    __table_args__ = (
        UniqueConstraint("recipe_id", "food_item_id", name="uq_recipe_ingredients_recipe_food"),
        CheckConstraint(one_of("unit", UNITS), name="unit"),
    )

    recipe_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("recipes.id", ondelete="CASCADE"), index=True)
    # A catalogue food when one matches; otherwise only `name` (most imported ingredients are not in the catalogue)
    food_item_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("food_items.id", ondelete="RESTRICT"), index=True)
    name: Mapped[str] = mapped_column(String(120))
    quantity: Mapped[Decimal | None] = mapped_column(Numeric(10, 2))
    unit: Mapped[str | None] = mapped_column(String(20))
    staple: Mapped[bool] = mapped_column(server_default=text("false"))  # seasoning assumed at home: not counted in a match
    grams: Mapped[Decimal | None] = mapped_column(Numeric(10, 1))
    fdc_id: Mapped[int | None] = mapped_column(ForeignKey("nutrition_foods.fdc_id", ondelete="SET NULL"))  # its USDA row


class FoodKnowledgeChunk(UUIDPk, Base):
    """RAG source passages (FoodKeeper); answers may only cite these (backend/CLAUDE.md, RAG guardrail)."""

    __tablename__ = "food_knowledge_chunks"

    food_item_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("food_items.id", ondelete="SET NULL"), index=True)
    # Citation shown with a RAG answer: the FoodKeeper product name and record id
    title: Mapped[str] = mapped_column(String(200), server_default=text("''"))
    source_ref: Mapped[str] = mapped_column(String(80), server_default=text("''"), index=True)
    content: Mapped[str] = mapped_column(Text)
    embedding: Mapped[list[float] | None] = mapped_column(Vector(EMBEDDING_DIM))


class NutritionFood(Base):
    """USDA FoodData Central (Foundation Foods + SR Legacy, public domain), loaded by scripts.ingest_fooddata. The
    assistant may state a nutrient amount only when it cites one of these rows."""

    __tablename__ = "nutrition_foods"
    # Fuzzy name search (pg_trgm word_similarity): the model sends a short English name, rows are long descriptions
    __table_args__ = (
        Index(
            "ix_nutrition_foods_description_trgm",
            "description",
            postgresql_using="gin",
            postgresql_ops={"description": "gin_trgm_ops"},
        ),
    )

    fdc_id: Mapped[int] = mapped_column(primary_key=True, autoincrement=False)
    description: Mapped[str] = mapped_column(Text)  # e.g. "Chicken, broilers or fryers, breast, meat only, raw"
    data_type: Mapped[str] = mapped_column(String(30))  # foundation_food / sr_legacy_food
    category: Mapped[str | None] = mapped_column(String(120))
    # Per 100 g: {"energy_kcal": [165.0, "kcal"], "protein": [31.0, "g"], ...}; only the nutrients the assistant shows
    nutrients: Mapped[dict[str, Any]] = mapped_column(JSONB, server_default=text("'{}'::jsonb"))


CHAT_ROLES = ("user", "assistant")


class ChatConversation(UUIDPk, Base):
    """One conversation with the kitchen assistant; private to its user (not the household)."""

    __tablename__ = "chat_conversations"

    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    title: Mapped[str] = mapped_column(String(120))
    # Before created_at: inside the class body that name is the column, not the helper any more
    updated_at: Mapped[datetime] = created_at()  # set on every new message; the list is newest first
    created_at: Mapped[datetime] = created_at()


class ChatMessage(UUIDPk, Base):
    __tablename__ = "chat_messages"
    __table_args__ = (CheckConstraint(one_of("role", CHAT_ROLES), name="role"),)

    conversation_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("chat_conversations.id", ondelete="CASCADE"), index=True)
    role: Mapped[str] = mapped_column(String(10))
    content: Mapped[str] = mapped_column(Text)
    # Assistant replies only: the cited sources, the proposed actions (profile, shopping) and the fixed food-safety
    # notices, as the API sends them
    sources: Mapped[list[dict[str, Any]]] = mapped_column(JSONB, server_default=text("'[]'::jsonb"))
    actions: Mapped[list[dict[str, Any]]] = mapped_column(JSONB, server_default=text("'[]'::jsonb"))
    notices: Mapped[list[dict[str, Any]]] = mapped_column(JSONB, server_default=text("'[]'::jsonb"))
    created_at: Mapped[datetime] = created_at()


class ChatSummary(Base):
    """The running summary of a conversation's older turns (2026-12-01): the model gets it plus the last few
    messages. A table of its own, so adding it never has to lock chat_conversations."""

    __tablename__ = "chat_summaries"

    conversation_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("chat_conversations.id", ondelete="CASCADE"), primary_key=True)
    summary: Mapped[str] = mapped_column(Text, server_default=text("''"))
    covers: Mapped[int] = mapped_column(server_default=text("0"))  # how many of the oldest messages it folds in
    updated_at: Mapped[datetime] = created_at()


class MealLog(UUIDPk, Base):
    """One meal the user logged (meal-3.7): dish, the ingredients they confirmed and the figures computed from USDA
    FoodData Central at save time. Since 2026-12-05 (user decision) also which meal of the day it was and the dish
    photo, kept for the month "journey" (uploaded after the meal is saved, deleted with it)."""

    __tablename__ = "meal_logs"
    __table_args__ = (
        Index("ix_meal_logs_user_day", "user_id", "eaten_on"),
        UniqueConstraint("user_id", "planned_meal_id", name="uq_meal_logs_user_planned_meal"),
    )

    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    eaten_on: Mapped[date]
    dish_name: Mapped[str] = mapped_column(String(120))
    # [{"label": "Bánh phở", "grams": 200, "fdc_id": 168931, "description": "Rice noodles, cooked", "nutrients": {...}}]
    ingredients: Mapped[list[dict[str, Any]]] = mapped_column(JSONB)
    totals: Mapped[dict[str, Any]] = mapped_column(JSONB)  # {"energy_kcal": [512.3, "kcal"], ...}
    # breakfast, lunch, dinner or snack (domain/meals.py MEAL_TYPES); null on meals logged before 2026-12-05
    meal_type: Mapped[str | None] = mapped_column(String(10))
    photo_url: Mapped[str | None] = mapped_column(String(500))
    # The kitchen's menu meal this portion was of (user decision 2026-12-22): each member logs their own, once
    planned_meal_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("planned_meals.id", ondelete="SET NULL"))
    created_at: Mapped[datetime] = created_at()


IDEA_STATUSES = ("open", "added", "dismissed")


class ShoppingIdea(UUIDPk, Base):
    """Something the AI suggested one user buy (2026-11-27): their own, not the household's. One batch a day per
    user (`suggested_on`); a row stays until it is added to the shared list or dismissed."""

    __tablename__ = "shopping_ideas"
    __table_args__ = (
        CheckConstraint(one_of("status", IDEA_STATUSES), name="status"),
        CheckConstraint(one_of("unit", UNITS), name="unit"),
        Index("ix_shopping_ideas_user_day", "user_id", "suggested_on"),
    )

    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    suggested_on: Mapped[date]
    name: Mapped[str] = mapped_column(String(120))
    quantity: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    unit: Mapped[str] = mapped_column(String(20))
    zone: Mapped[str] = mapped_column(String(10))
    category: Mapped[str] = mapped_column(String(40))
    reason: Mapped[str] = mapped_column(Text)  # one short line, never a figure (CLAUDE.md rule 1)
    status: Mapped[str] = mapped_column(String(10), server_default=text("'open'"))
    created_at: Mapped[datetime] = created_at()


class CookPick(Base):
    """The library dishes the AI picked for one user's last ask in the Cook tab (user decision 2026-12-20), best first,
    each with its one-line reason; replaced by the next ask. `note` says why the code's order stands in for the AI."""

    __tablename__ = "cook_picks"

    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    picks: Mapped[list[dict[str, str]]] = mapped_column(JSONB)  # [{"recipe_id": ..., "reason": ...}]
    ask: Mapped[dict[str, Any]] = mapped_column(JSONB)  # the choices it was made for, to ask again
    stock_key: Mapped[str] = mapped_column(String(32))
    note: Mapped[str | None] = mapped_column(String(12))  # unavailable | limit | failed; None: picked by the AI
    created_at: Mapped[datetime] = created_at()


class CookIdea(UUIDPk, Base):
    """A dish the AI proposed one user cook from their kitchen (Cook tab, 2026-12-05; domain/cook.py checks it).
    A new batch replaces the dishes not saved with the heart; `stock_key` is the kitchen it was made for, so the app
    knows when to ask again."""

    __tablename__ = "cook_ideas"
    __table_args__ = (Index("ix_cook_ideas_user", "user_id", "created_at"),)

    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(120))
    style: Mapped[str] = mapped_column(String(20))  # domain/cook.py STYLES: picks the card's icon and colour
    minutes: Mapped[int]
    servings: Mapped[int]  # the quantities are for this many people
    summary: Mapped[str] = mapped_column(Text, server_default=text("''"))
    # [{"label", "quantity", "unit", "entry_id", "staple", "usda_name", "grams", "fdc_id"}]
    ingredients: Mapped[list[dict[str, Any]]] = mapped_column(JSONB)
    steps: Mapped[list[str]] = mapped_column(JSONB)
    saved: Mapped[bool] = mapped_column(server_default=text("false"))
    photo_url: Mapped[str | None] = mapped_column(String(500))  # the user's own photo once cooked
    stock_key: Mapped[str] = mapped_column(String(32))
    position: Mapped[int] = mapped_column(server_default=text("0"))  # the model's order within its batch
    created_at: Mapped[datetime] = created_at()
    # Copied from the recipe library when the user opened it (2026-12-19); its photo, link and figures are read there
    recipe_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("recipes.id", ondelete="SET NULL"))


PLAN_SLOTS = ("breakfast", "lunch", "dinner")


class PlannedMeal(UUIDPk, Base):
    """One meal of the kitchen's shared week menu (2026-12-12, domain/plan.py): a copy of the dish, so it stays when
    the person who added it asks for new ideas, or only a name ("Eating out"), then without ingredients."""

    __tablename__ = "planned_meals"
    __table_args__ = (
        CheckConstraint(one_of("slot", PLAN_SLOTS), name="slot"),
        UniqueConstraint("household_id", "day", "slot", name="uq_planned_meals_household_day_slot"),
    )

    household_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("households.id", ondelete="CASCADE"))
    added_by: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))
    day: Mapped[date]
    slot: Mapped[str] = mapped_column(String(10))
    name: Mapped[str] = mapped_column(String(120))
    style: Mapped[str] = mapped_column(String(20), server_default=text("'other'"))
    minutes: Mapped[int] = mapped_column(server_default=text("0"))
    servings: Mapped[int]  # the quantities are for this many people
    summary: Mapped[str] = mapped_column(Text, server_default=text("''"))
    ingredients: Mapped[list[dict[str, Any]]] = mapped_column(JSONB, server_default=text("'[]'::jsonb"))  # as in cook_ideas
    steps: Mapped[list[str]] = mapped_column(JSONB, server_default=text("'[]'::jsonb"))
    cooked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    cooked_by: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))
    created_at: Mapped[datetime] = created_at()
