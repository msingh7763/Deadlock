"""Add the missing analysis job creation timestamp.

Revision ID: phase9_jobs_created_at
Revises: phase8_jobs_schema
Create Date: 2026-08-22
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "phase9_jobs_created_at"
down_revision: Union[str, None] = "phase8_jobs_schema"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "analysis_jobs",
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )


def downgrade() -> None:
    op.drop_column("analysis_jobs", "created_at")
