"""phase4_extracted_evidence

Revision ID: 4ccb3daddc46
Revises: 001_initial_schema
Create Date: 2026-08-21 20:23:49.869376
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '4ccb3daddc46'
down_revision: Union[str, None] = '001_initial_schema'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        'extracted_evidence',
        sa.Column('id', sa.Uuid(), nullable=False),
        sa.Column('workspace_id', sa.Uuid(), nullable=False),
        sa.Column('source_id', sa.Uuid(), nullable=False),
        sa.Column('job_id', sa.Uuid(), nullable=True),
        sa.Column('evidence_type', sa.String(length=50), nullable=False),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('normalized_content', sa.Text(), nullable=True),
        sa.Column('metadata_json', sa.JSON(), nullable=False),
        sa.Column('confidence', sa.Float(), nullable=True),
        sa.Column('provider', sa.String(length=100), nullable=True),
        sa.Column('model_name', sa.String(length=100), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['job_id'], ['analysis_jobs.id'], ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['source_id'], ['sources.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['workspace_id'], ['workspaces.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_extracted_evidence_job_id'), 'extracted_evidence', ['job_id'], unique=False)
    op.create_index(op.f('ix_extracted_evidence_source_id'), 'extracted_evidence', ['source_id'], unique=False)
    op.create_index(op.f('ix_extracted_evidence_workspace_id'), 'extracted_evidence', ['workspace_id'], unique=False)


def downgrade() -> None:
    op.drop_index(op.f('ix_extracted_evidence_workspace_id'), table_name='extracted_evidence')
    op.drop_index(op.f('ix_extracted_evidence_source_id'), table_name='extracted_evidence')
    op.drop_index(op.f('ix_extracted_evidence_job_id'), table_name='extracted_evidence')
    op.drop_table('extracted_evidence')
