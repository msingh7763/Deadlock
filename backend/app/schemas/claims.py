from __future__ import annotations

from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel
from app.schemas.evidence import ClaimType


class StructuredClaim(BaseModel):
    entity: str
    normalized_entity: str
    claim_type: ClaimType
    person: Optional[str] = None
    state: Optional[str] = None
    action: Optional[str] = None
    source_id: Optional[str] = None
    verbatim_evidence: str
    timestamp: Optional[datetime] = None
    confidence: float = 1.0


class ClaimBatch(BaseModel):
    claims: list[StructuredClaim]
    job_id: Optional[UUID] = None
    stage: str = "EXTRACTING"
