"""add recommendation source scores

Revision ID: 20260518_0002
Revises: 20260510_0001
Create Date: 2026-05-18
"""
from collections.abc import Sequence

from alembic import op
import sqlalchemy as sa


revision: str = "20260518_0002"
down_revision: str | Sequence[str] | None = "20260510_0001"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "recommendations",
        sa.Column("source_scores", sa.JSON(), nullable=False, server_default=sa.text("'{}'")),
    )


def downgrade() -> None:
    op.drop_column("recommendations", "source_scores")
