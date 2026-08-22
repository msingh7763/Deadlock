"""Align sources table with the current ORM model.

Revision ID: phase7_align_sources_schema
Revises: phase6_intervention_obs
Create Date: 2026-08-22
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "phase7_align_sources_schema"
down_revision: Union[str, None] = "phase6_intervention_obs"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.alter_column("sources", "filename", new_column_name="original_filename")
    op.alter_column("sources", "storage_path", new_column_name="storage_key")
    op.alter_column("sources", "file_size_bytes", new_column_name="size_bytes")
    op.alter_column("sources", "upload_status", new_column_name="status")
    op.add_column("sources", sa.Column("raw_text", sa.Text(), nullable=True))
    op.add_column(
        "sources",
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("sources", "updated_at")
    op.drop_column("sources", "raw_text")
    op.alter_column("sources", "status", new_column_name="upload_status")
    op.alter_column("sources", "size_bytes", new_column_name="file_size_bytes")
    op.alter_column("sources", "storage_key", new_column_name="storage_path")
    op.alter_column("sources", "original_filename", new_column_name="filename")
