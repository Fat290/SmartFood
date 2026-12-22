"""mailed codes for changes in Settings (purpose 'confirm')

Revision ID: b3c1d2e4f5a6
Revises: 7e1d85f57b71
Create Date: 2026-12-21 23:00:00

"""
from collections.abc import Sequence

from alembic import op

revision: str = 'b3c1d2e4f5a6'
down_revision: str | Sequence[str] | None = '7e1d85f57b71'
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.drop_constraint(op.f('ck_password_resets_purpose'), 'password_resets', type_='check')
    op.create_check_constraint(op.f('ck_password_resets_purpose'), 'password_resets', "purpose IN ('reset', 'verify', 'confirm')")


def downgrade() -> None:
    op.execute("DELETE FROM password_resets WHERE purpose = 'confirm'")
    op.drop_constraint(op.f('ck_password_resets_purpose'), 'password_resets', type_='check')
    op.create_check_constraint(op.f('ck_password_resets_purpose'), 'password_resets', "purpose IN ('reset', 'verify')")
