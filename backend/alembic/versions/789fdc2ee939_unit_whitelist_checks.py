"""unit whitelist checks

Revision ID: 789fdc2ee939
Revises: 5d5af03b5c06
Create Date: 2026-11-22 12:18:30.280863

"""
from collections.abc import Sequence

import pgvector.sqlalchemy  # noqa: F401  # Vector columns render as pgvector.sqlalchemy.vector.VECTOR; ruff --fix (post_write hook) drops the noqa when used

from alembic import op

# The whitelist as of this revision (models.UNITS); every stored unit was already one of these (checked 2026-11-22)
UNITS = "('pcs', 'g', 'kg', 'ml', 'l', 'pack', 'bunch', 'bulb')"
CHECKS = (
    ("unit", "inventory_entries", "unit"),
    ("unit", "shopping_items", "unit"),
    ("unit", "usage_records", "unit"),
    ("unit", "waste_records", "unit"),
    ("unit", "recipe_ingredients", "unit"),
    ("default_unit", "food_items", "default_unit"),
)

# revision identifiers, used by Alembic.
revision: str = '789fdc2ee939'
down_revision: str | Sequence[str] | None = '5d5af03b5c06'
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    for name, table, column in CHECKS:
        op.create_check_constraint(name, table, f"{column} IN {UNITS}")


def downgrade() -> None:
    """Downgrade schema."""
    for name, table, _ in CHECKS:
        op.drop_constraint(name, table, type_="check")  # the naming convention adds the ck_<table>_ prefix
