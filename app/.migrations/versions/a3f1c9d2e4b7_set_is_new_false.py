"""set is_new to false for all users

Revision ID: a3f1c9d2e4b7
Revises: c7d2e8f1a4b3
Create Date: 2026-12-06 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'a3f1c9d2e4b7'
down_revision = 'c7d2e8f1a4b3'
branch_labels = None
depends_on = None


users = sa.table('users', sa.column('is_new', sa.Boolean))


def upgrade():
    op.execute(users.update().values(is_new=False))


def downgrade():
    # Data-only migration: the previous per-user is_new values are not
    # recoverable, so downgrade is a no-op.
    pass
