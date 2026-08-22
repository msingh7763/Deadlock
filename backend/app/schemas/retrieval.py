from __future__ import annotations

from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.claim import ClaimRead


class RetrievalFilters(BaseModel):
    claim_type: str | None = None
    source_id: UUID | None = None
    entity: str | None = None
    valid_after: datetime | None = None
    valid_before: datetime | None = None


class RetrievalResult(BaseModel):
    claim: ClaimRead
    score: float = Field(ge=0, le=1)
    component_scores: dict[str, float]
    matched_entities: list[str] = []
    model_config = ConfigDict(from_attributes=True)


class RetrievalResponse(BaseModel):
    workspace_id: UUID
    query: str
    results: list[RetrievalResult]


class ContextAssembly(BaseModel):
    current_claim: ClaimRead | None = None
    semantically_related_claims: list[RetrievalResult] = []
    lexically_related_claims: list[RetrievalResult] = []
    temporally_relevant_claims: list[RetrievalResult] = []
    entity_related_claims: list[RetrievalResult] = []
    supporting_evidence_references: list[dict[str, Any]] = []