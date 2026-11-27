"""backfill shopping aisles

Revision ID: d24a95d8b665
Revises: e5b1abb299bb
Create Date: 2026-11-27 01:24:06.099062

"""
from collections.abc import Sequence

from alembic import op

# revision identifiers, used by Alembic.
revision: str = 'd24a95d8b665'
down_revision: str | Sequence[str] | None = 'e5b1abb299bb'
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Items added before aisles existed: the catalogue food's category, else that of the household's latest food of
    the same name (the rule add_item uses for a typed name), else Other."""
    op.execute(
        """
        UPDATE shopping_items s SET category = COALESCE(
            (SELECT fc.name FROM food_items fi JOIN food_categories fc ON fc.id = fi.category_id
              WHERE fi.id = s.food_item_id OR lower(fi.name) = lower(s.name) LIMIT 1),
            (SELECT COALESCE(e.custom_category, fc.name) FROM inventory_entries e
               LEFT JOIN food_items fi ON fi.id = e.food_item_id LEFT JOIN food_categories fc ON fc.id = fi.category_id
              WHERE e.household_id = s.household_id AND lower(COALESCE(e.custom_name, fi.name)) = lower(s.name)
              ORDER BY e.created_at DESC LIMIT 1),
            'Other')
        WHERE s.category IS NULL
        """
    )


def downgrade() -> None:
    """Nothing to undo: the column stays, its values were only filled in."""
