"""door shelf compartment

Data only: every refrigerator gets the fourth compartment of the fridge studio, the door shelf at 7 C (new
households get it from inventory DEFAULT_STORAGE). Downgrade removes the empty ones only, so no food is lost.

Revision ID: b2f9165ae420
Revises: bcf54ec1fef0
Create Date: 2026-11-21 21:08:42.942691

"""
from collections.abc import Sequence

from alembic import op

# revision identifiers, used by Alembic.
revision: str = 'b2f9165ae420'
down_revision: str | Sequence[str] | None = 'bcf54ec1fef0'
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.execute(
        """
        INSERT INTO storage_sections (storage_location_id, name, temperature)
        SELECT l.id, 'Door Shelf', 7 FROM storage_locations l
        WHERE l.storage_type = 'refrigerator'
          AND NOT EXISTS (SELECT 1 FROM storage_sections s WHERE s.storage_location_id = l.id AND s.name = 'Door Shelf')
        """
    )


def downgrade() -> None:
    op.execute(
        """
        DELETE FROM storage_sections s WHERE s.name = 'Door Shelf'
          AND NOT EXISTS (SELECT 1 FROM inventory_entries e WHERE e.storage_section_id = s.id)
        """
    )
