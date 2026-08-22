import uuid
from typing import Sequence
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import crud
from app.deps import get_db
from app.schemas.claim import ClaimEvidenceRead, ClaimRead

router = APIRouter(tags=["claims"])


@router.get("/workspaces/{workspace_id}/claims", response_model=list[ClaimRead])
async def list_workspace_claims(
    workspace_id: uuid.UUID,
    job_id: uuid.UUID | None = None,
    db: AsyncSession = Depends(get_db),
) -> Sequence[ClaimRead]:
    return await crud.get_claims_by_workspace(db, workspace_id, job_id)


@router.get("/claims/{claim_id}", response_model=ClaimRead)
async def get_claim(claim_id: uuid.UUID, db: AsyncSession = Depends(get_db)) -> ClaimRead:
    claim = await crud.get_claim(db, claim_id)
    if not claim:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Claim not found")
    return claim


@router.get("/claims/{claim_id}/evidence", response_model=list[ClaimEvidenceRead])
async def get_claim_provenance(claim_id: uuid.UUID, db: AsyncSession = Depends(get_db)) -> Sequence[ClaimEvidenceRead]:
    if not await crud.get_claim(db, claim_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Claim not found")
    return await crud.get_claim_evidence(db, claim_id)