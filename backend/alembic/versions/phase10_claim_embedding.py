"""Add optional claim embeddings used by retrieval.

Revision ID: phase10_claim_embedding
Revises: phase9_jobs_created_at
Create Date: 2026-08-22
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from pgvector.sqlalchemy import Vector


revision: str = "phase10_claim_embedding"
down_revision: Union[str, None] = "phase9_jobs_created_at"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("claims", sa.Column("embedding", Vector(1536), nullable=True))


def downgrade() -> None:
    op.drop_column("claims", "embedding")
