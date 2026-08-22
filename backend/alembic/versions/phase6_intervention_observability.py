"""phase6 intervention types and skeptic fields"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "phase6_intervention_obs"
down_revision: Union[str, None] = "phase5_claims"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("interventions", sa.Column("intervention_type", sa.String(length=50), nullable=False, server_default="HUMAN_REVIEW"))
    op.add_column("interventions", sa.Column("reasoning", sa.Text(), nullable=True))
    op.add_column("mismatches", sa.Column("skeptic_result", sa.String(length=50), nullable=True))
    op.add_column("mismatches", sa.Column("skeptic_reasoning", sa.Text(), nullable=True))


def downgrade() -> None:
    op.drop_column("mismatches", "skeptic_reasoning")
    op.drop_column("mismatches", "skeptic_result")
    op.drop_column("interventions", "reasoning")
    op.drop_column("interventions", "intervention_type")
