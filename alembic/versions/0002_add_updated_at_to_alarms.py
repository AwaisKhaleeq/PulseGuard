"""add_updated_at_to_alarms

Revision ID: 0002_add_updated_at_to_alarms
Revises: 0001_initial
Create Date: 2025-09-13 16:40:00.000000

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '0002_add_updated_at_to_alarms'
down_revision = '0001_initial'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Add updated_at column to alarms table
    op.add_column('alarms', sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()')))


def downgrade() -> None:
    # Remove updated_at column from alarms table
    op.drop_column('alarms', 'updated_at')
