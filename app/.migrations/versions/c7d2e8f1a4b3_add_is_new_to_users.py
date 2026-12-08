"""add is_new column to users

Revision ID: c7d2e8f1a4b3
Revises: 017829ce6066
Create Date: 2026-12-07 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'c7d2e8f1a4b3'
down_revision = '017829ce6066'
branch_labels = None
depends_on = None


def _has_is_new():
    columns = sa.inspect(op.get_bind()).get_columns('users')
    return any(c['name'] == 'is_new' for c in columns)


def upgrade():
    # Skip if the column was already added outside of migrations.
    if _has_is_new():
        return
    with op.batch_alter_table('users', schema=None) as batch_op:
        batch_op.add_column(
            sa.Column('is_new', sa.Boolean(), nullable=False, server_default=sa.false())
        )


def downgrade():
    if not _has_is_new():
        return
    with op.batch_alter_table('users', schema=None) as batch_op:
        batch_op.drop_column('is_new')
