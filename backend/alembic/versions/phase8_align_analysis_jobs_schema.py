"""Align analysis_jobs table with the current ORM model.

Revision ID: phase8_jobs_schema
Revises: phase7_align_sources_schema
Create Date: 2026-08-22
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "phase8_jobs_schema"
down_revision: Union[str, None] = "phase7_align_sources_schema"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "analysis_jobs",
        sa.Column("current_stage", sa.String(length=100), nullable=False, server_default="QUEUED"),
    )
    op.add_column(
        "analysis_jobs",
        sa.Column("progress_pct", sa.Float(), nullable=False, server_default="0"),
    )
    op.add_column("analysis_jobs", sa.Column("failed_at", sa.DateTime(timezone=True), nullable=True))
    op.add_column("analysis_jobs", sa.Column("error_code", sa.String(length=100), nullable=True))
    op.add_column(
        "analysis_jobs",
        sa.Column("retry_count", sa.Integer(), nullable=False, server_default="0"),
    )
    op.add_column(
        "analysis_jobs",
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )


def downgrade() -> None:
    op.drop_column("analysis_jobs", "updated_at")
    op.drop_column("analysis_jobs", "retry_count")
    op.drop_column("analysis_jobs", "error_code")
    op.drop_column("analysis_jobs", "failed_at")
    op.drop_column("analysis_jobs", "progress_pct")
    op.drop_column("analysis_jobs", "current_stage")
