"""assessment opinions: the ONNX and Gemini opinions behind each scan item (backend-3.2)

Revision ID: a3c1e5f20b7d
Revises: 789fdc2ee939
Create Date: 2026-11-25 21:00:00.000000

"""
from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = 'a3c1e5f20b7d'
down_revision: str | Sequence[str] | None = '789fdc2ee939'
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

LABELS = "('Fresh', 'Semi-Fresh', 'Rotten')"


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column('freshness_assessments', sa.Column('detector_food_name', sa.String(length=120), nullable=True))
    op.add_column('freshness_assessments', sa.Column('detector_freshness_label', sa.String(length=20), nullable=True))
    op.add_column('freshness_assessments', sa.Column('llm_food_name', sa.String(length=120), nullable=True))
    op.add_column('freshness_assessments', sa.Column('llm_freshness_label', sa.String(length=20), nullable=True))
    op.add_column('freshness_assessments', sa.Column('models_disagree', sa.Boolean(), server_default=sa.false(), nullable=False))
    op.create_check_constraint(op.f('ck_freshness_assessments_detector_freshness_label'), 'freshness_assessments', f"detector_freshness_label IN {LABELS}")
    op.create_check_constraint(op.f('ck_freshness_assessments_llm_freshness_label'), 'freshness_assessments', f"llm_freshness_label IN {LABELS}")


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_constraint(op.f('ck_freshness_assessments_llm_freshness_label'), 'freshness_assessments', type_='check')
    op.drop_constraint(op.f('ck_freshness_assessments_detector_freshness_label'), 'freshness_assessments', type_='check')
    op.drop_column('freshness_assessments', 'models_disagree')
    op.drop_column('freshness_assessments', 'llm_freshness_label')
    op.drop_column('freshness_assessments', 'llm_food_name')
    op.drop_column('freshness_assessments', 'detector_freshness_label')
    op.drop_column('freshness_assessments', 'detector_food_name')
