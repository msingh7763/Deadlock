from __future__ import annotations

from typing import Any, Optional
from uuid import UUID

from pydantic import BaseModel

from app.schemas.claim import ClaimRead
from app.schemas.evidence import ExtractedEvidenceRead
from app.schemas.mismatch import InterventionRead, MismatchRead
from app.schemas.source import SourceRead


class StateSlice(BaseModel):
    entity: str
    state: str
    kind: str
    person: Optional[str] = None
    confidence: float
    evidence_ids: list[str] = []
    evidence_quotes: list[str] = []


class PipelineTrace(BaseModel):
    workspace_id: UUID
    sources: list[SourceRead]
    evidence: list[ExtractedEvidenceRead]
    claims: list[ClaimRead]
    retrieved_context: list[dict[str, Any]] = []
    reality: list[StateSlice] = []
    beliefs: list[StateSlice] = []
    actions: list[StateSlice] = []
    communications: list[StateSlice] = []
    conflicts: list[str] = []
    uncertainties: list[str] = []
    deadlock_candidates: list[MismatchRead] = []
    interventions: list[InterventionRead] = []
