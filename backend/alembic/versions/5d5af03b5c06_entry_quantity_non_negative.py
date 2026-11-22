"""entry quantity non negative

Revision ID: 5d5af03b5c06
Revises: b2f9165ae420
Create Date: 2026-11-21 23:35:09.745568

"""
from collections.abc import Sequence

import pgvector.sqlalchemy  # noqa: F401  # Vector columns render as pgvector.sqlalchemy.vector.VECTOR; ruff --fix (post_write hook) drops the noqa when used

from alembic import op

# revision identifiers, used by Alembic.
revision: str = '5d5af03b5c06'
down_revision: str | Sequence[str] | None = 'b2f9165ae420'
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    # Alembic autogenerate does not compare CHECK constraints: written by hand (naming convention ck_<table>_<name>)
    op.create_check_constraint("quantity_non_negative", "inventory_entries", "quantity >= 0")


def downgrade() -> None:
    op.drop_constraint("ck_inventory_entries_quantity_non_negative", "inventory_entries", type_="check")
