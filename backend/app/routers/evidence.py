"""Evidence API Router."""

import uuid
from typing import Sequence

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.deps import get_db
from app.db import crud
from app.schemas.evidence import ExtractedEvidenceRead

router = APIRouter(prefix="/workspaces/{workspace_id}/evidence", tags=["evidence"])


@router.get("", response_model=list[ExtractedEvidenceRead])
async def list_workspace_evidence(
    workspace_id: uuid.UUID,
    job_id: uuid.UUID | None = None,
    db: AsyncSession = Depends(get_db),
) -> Sequence[ExtractedEvidenceRead]:
    """Get extracted evidence for a workspace, optionally limited to one job."""
    return await crud.get_extracted_evidence_by_workspace(db, workspace_id, job_id)
