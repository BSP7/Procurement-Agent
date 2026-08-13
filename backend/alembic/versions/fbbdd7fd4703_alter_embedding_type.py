"""alter_embedding_type

Revision ID: fbbdd7fd4703
Revises: 534a9ac5ade8
Create Date: 2026-08-12 19:45:19.321484

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'fbbdd7fd4703'
down_revision: Union[str, Sequence[str], None] = '534a9ac5ade8'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    bind = op.get_bind()
    if bind.engine.name == "postgresql":
        op.execute("CREATE EXTENSION IF NOT EXISTS vector;")
        op.execute("ALTER TABLE procurement_policies ALTER COLUMN embedding TYPE vector(768) USING embedding::text::vector;")


def downgrade() -> None:
    """Downgrade schema."""
    bind = op.get_bind()
    if bind.engine.name == "postgresql":
        op.execute("ALTER TABLE procurement_policies ALTER COLUMN embedding TYPE JSONB USING embedding::text::jsonb;")
