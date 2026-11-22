"""households and google sign-in

UC10: storage and stock move from one user to a household. Every existing user becomes the owner of a household of
their own (household id = user id, so the backfill needs no lookup table); inventory_entries keeps user_id as "added by".

Revision ID: c4e2a695b654
Revises: f82a82af14ef
Create Date: 2026-11-20 09:53:06.383731

"""
from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = 'c4e2a695b654'
down_revision: str | Sequence[str] | None = 'f82a82af14ef'
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        'households',
        sa.Column('name', sa.String(length=80), nullable=False),
        sa.Column('invite_code', sa.String(length=12), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('id', sa.Uuid(), server_default=sa.text('gen_random_uuid()'), nullable=False),
        sa.PrimaryKeyConstraint('id', name=op.f('pk_households')),
        sa.UniqueConstraint('invite_code', name=op.f('uq_households_invite_code')),
    )
    # Old accounts get a hex code; the owner can issue a new one from Settings
    op.execute(
        "INSERT INTO households (id, name, invite_code) "
        "SELECT id, left(full_name, 70) || '''s kitchen', upper(substr(md5(id::text), 1, 6)) FROM users"
    )

    op.add_column('users', sa.Column('household_id', sa.Uuid(), nullable=True))
    op.add_column('users', sa.Column('household_role', sa.String(length=10), server_default=sa.text("'owner'"), nullable=False))
    op.add_column('users', sa.Column('google_sub', sa.String(length=64), nullable=True))
    op.alter_column('users', 'password_hash', existing_type=sa.VARCHAR(length=255), nullable=True)
    op.execute("UPDATE users SET household_id = id")
    op.alter_column('users', 'household_id', nullable=False)
    op.create_index(op.f('ix_users_household_id'), 'users', ['household_id'], unique=False)
    op.create_unique_constraint(op.f('uq_users_google_sub'), 'users', ['google_sub'])
    op.create_foreign_key(op.f('fk_users_household_id_households'), 'users', 'households', ['household_id'], ['id'], ondelete='RESTRICT')
    op.create_check_constraint(op.f('ck_users_household_role'), 'users', "household_role IN ('owner', 'member')")

    for table in ('storage_locations', 'inventory_entries'):
        op.add_column(table, sa.Column('household_id', sa.Uuid(), nullable=True))
        op.execute(f"UPDATE {table} SET household_id = user_id")
        op.alter_column(table, 'household_id', nullable=False)
        op.create_index(op.f(f'ix_{table}_household_id'), table, ['household_id'], unique=False)
        op.create_foreign_key(op.f(f'fk_{table}_household_id_households'), table, 'households', ['household_id'], ['id'], ondelete='CASCADE')
    op.drop_column('storage_locations', 'user_id')  # drops its index and foreign key too


def downgrade() -> None:
    """Downgrade schema. Members who joined another household get its storage back under the owner."""
    op.add_column('storage_locations', sa.Column('user_id', sa.Uuid(), nullable=True))
    op.execute(
        "UPDATE storage_locations sl SET user_id = u.id FROM users u "
        "WHERE u.household_id = sl.household_id AND u.household_role = 'owner'"
    )
    op.alter_column('storage_locations', 'user_id', nullable=False)
    op.create_index(op.f('ix_storage_locations_user_id'), 'storage_locations', ['user_id'], unique=False)
    op.create_foreign_key(op.f('fk_storage_locations_user_id_users'), 'storage_locations', 'users', ['user_id'], ['id'], ondelete='CASCADE')
    for table in ('storage_locations', 'inventory_entries'):
        op.drop_column(table, 'household_id')
    op.drop_constraint(op.f('ck_users_household_role'), 'users', type_='check')
    op.drop_column('users', 'household_role')
    op.drop_column('users', 'google_sub')
    op.drop_column('users', 'household_id')
    op.execute("DELETE FROM users WHERE password_hash IS NULL")  # Google-only accounts cannot exist before this revision
    op.alter_column('users', 'password_hash', existing_type=sa.VARCHAR(length=255), nullable=False)
    op.drop_table('households')
