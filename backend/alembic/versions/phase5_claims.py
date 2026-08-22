"""phase5 atomic claims and provenance"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = "phase5_claims"
down_revision: Union[str, None] = "4ccb3daddc46"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table("claims", sa.Column("id", sa.Uuid(), nullable=False), sa.Column("workspace_id", sa.Uuid(), nullable=False), sa.Column("claim_text", sa.Text(), nullable=False), sa.Column("normalized_claim_text", sa.Text(), nullable=False), sa.Column("subject", sa.String(255), nullable=False), sa.Column("predicate", sa.String(100), nullable=False), sa.Column("object", sa.Text(), nullable=False), sa.Column("qualifiers_json", sa.JSON(), nullable=False), sa.Column("claim_type", sa.String(50), nullable=False), sa.Column("polarity", sa.String(20), nullable=False), sa.Column("certainty", sa.String(20), nullable=False), sa.Column("confidence", sa.Float(), nullable=False), sa.Column("attribution", sa.JSON(), nullable=True), sa.Column("extraction_status", sa.String(30), nullable=False), sa.Column("extraction_version", sa.String(30), nullable=False), sa.Column("idempotency_key", sa.String(128), nullable=False), sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False), sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False), sa.ForeignKeyConstraint(["workspace_id"], ["workspaces.id"], ondelete="CASCADE"), sa.PrimaryKeyConstraint("id"), sa.UniqueConstraint("idempotency_key", name="uq_claim_idempotency_key"))
    op.create_index("ix_claims_workspace_id", "claims", ["workspace_id"])
    op.create_table("claim_evidence", sa.Column("id", sa.Uuid(), nullable=False), sa.Column("claim_id", sa.Uuid(), nullable=False), sa.Column("evidence_id", sa.Uuid(), nullable=False), sa.Column("support_type", sa.String(20), nullable=False), sa.Column("source_location", sa.String(255), nullable=False), sa.Column("evidence_quote", sa.Text(), nullable=False), sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False), sa.ForeignKeyConstraint(["claim_id"], ["claims.id"], ondelete="CASCADE"), sa.ForeignKeyConstraint(["evidence_id"], ["extracted_evidence.id"], ondelete="CASCADE"), sa.PrimaryKeyConstraint("id"), sa.UniqueConstraint("claim_id", "evidence_id", "source_location", name="uq_claim_evidence_link"))


def downgrade() -> None:
    op.drop_table("claim_evidence")
    op.drop_index("ix_claims_workspace_id", table_name="claims")
    op.drop_table("claims")