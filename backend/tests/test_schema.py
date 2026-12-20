from sqlalchemy import CheckConstraint

from app.core.models import Base
from app.modules.advisory.infrastructure.models import EMBEDDING_DIM

TABLES = {
    "households",
    "users",
    "auth_identities",
    "auth_sessions",
    "password_resets",
    "pending_signups",
    "body_profiles",
    "chat_conversations",
    "chat_messages",
    "chat_summaries",
    "nutrition_foods",
    "storage_locations",
    "storage_sections",
    "food_categories",
    "food_items",
    "inventory_entries",
    "shopping_items",
    "shopping_ideas",
    "barcode_products",
    "freshness_events",
    "usage_records",
    "waste_records",
    "ai_model_versions",
    "ai_scans",
    "ai_detections",
    "freshness_assessments",
    "assessment_corrections",
    "meal_logs",
    "cook_ideas", "cook_picks",
    "planned_meals",
    "shelf_life_predictions",
    "recipes",
    "recipe_ingredients",
    "food_knowledge_chunks",
    "notifications",
    "push_subscriptions",
}


def test_every_table_is_registered() -> None:
    assert set(Base.metadata.tables) == TABLES


def test_embedding_dimension() -> None:
    column = Base.metadata.tables["food_knowledge_chunks"].c.embedding
    assert column.type.dim == EMBEDDING_DIM == 768  # type: ignore[attr-defined]


def test_freshness_states_are_the_classifier_labels() -> None:
    table = Base.metadata.tables["freshness_assessments"]
    checks = {c.name: str(c.sqltext) for c in table.constraints if isinstance(c, CheckConstraint)}
    assert checks["ck_freshness_assessments_freshness_label"] == "freshness_label IN ('Fresh', 'Semi-Fresh', 'Rotten')"
