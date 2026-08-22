from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Any, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class MismatchType(str, Enum):
    FALSE_BLOCKER = "FALSE_BLOCKER"
    FALSE_COMPLETION = "FALSE_COMPLETION"
    STALE_BELIEF = "STALE_BELIEF"
    CONTRADICTORY_EVIDENCE = "CONTRADICTORY_EVIDENCE"


class VerificationStatus(str, Enum):
    PENDING = "PENDING"
    SUPPORTED = "SUPPORTED"
    CONTRADICTED = "CONTRADICTED"
    UNCERTAIN = "UNCERTAIN"
    INSUFFICIENT_EVIDENCE = "INSUFFICIENT_EVIDENCE"


class HumanReviewStatus(str, Enum):
    PENDING = "PENDING"
    CONFIRMED = "CONFIRMED"
    REJECTED = "REJECTED"
    EDITED = "EDITED"


class MismatchRead(BaseModel):
    id: UUID
    workspace_id: UUID
    job_id: Optional[UUID] = None
    entity: str
    person: str
    reality_state: str
    belief_state: str
    action: Optional[str] = None
    mismatch_type: MismatchType
    confidence: float
    verification_status: VerificationStatus
    human_review_status: HumanReviewStatus
    reality_evidence_ids: list[Any] = []
    belief_evidence_ids: list[Any] = []
    skeptic_result: Optional[str] = None
    skeptic_reasoning: Optional[str] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class VerificationVerdict(BaseModel):
    mismatch_id: UUID
    status: VerificationStatus
    confidence: float
    reasoning: str
    evidence_reviewed: list[str] = []


class InterventionRead(BaseModel):
    id: UUID
    mismatch_id: UUID
    workspace_id: UUID
    target_person: str
    intervention_type: str = "HUMAN_REVIEW"
    information_needed: str
    reasoning: Optional[str] = None
    supporting_evidence_summary: str
    unblocked_work: Optional[str] = None
    impact_score: float
    confidence: float
    priority_rank: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
