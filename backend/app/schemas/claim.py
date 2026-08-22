from datetime import datetime
from enum import Enum
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class ClaimType(str, Enum):
    STATE = "STATE"
    EVENT = "EVENT"
    STATUS = "STATUS"
    ACTION = "ACTION"
    COMMUNICATION = "COMMUNICATION"
    COMMITMENT = "COMMITMENT"
    CONSTRAINT = "CONSTRAINT"
    RELATIONSHIP = "RELATIONSHIP"
    UNKNOWN = "UNKNOWN"


class Certainty(str, Enum):
    ASSERTED = "ASSERTED"
    LIKELY = "LIKELY"
    POSSIBLE = "POSSIBLE"
    UNCERTAIN = "UNCERTAIN"


class Polarity(str, Enum):
    POSITIVE = "POSITIVE"
    NEGATIVE = "NEGATIVE"


class ClaimExtractionItem(BaseModel):
    claim_text: str = Field(min_length=1)
    normalized_claim_text: str = Field(min_length=1)
    subject: str = Field(min_length=1)
    predicate: str = Field(min_length=1)
    object: str = Field(min_length=1)
    qualifiers_json: dict[str, Any] = {}
    claim_type: ClaimType
    polarity: Polarity = Polarity.POSITIVE
    certainty: Certainty = Certainty.ASSERTED
    confidence: float = Field(default=1.0, ge=0, le=1)
    attribution: dict[str, Any] | None = None
    evidence_quote: str = Field(min_length=1)
    source_location: str = "content"


class ClaimEvidenceRead(BaseModel):
    id: UUID
    evidence_id: UUID
    support_type: str
    source_location: str
    evidence_quote: str
    model_config = ConfigDict(from_attributes=True)


class ClaimRead(BaseModel):
    id: UUID
    workspace_id: UUID
    claim_text: str
    normalized_claim_text: str
    subject: str
    predicate: str
    object: str
    qualifiers_json: dict[str, Any]
    claim_type: ClaimType
    polarity: Polarity
    certainty: Certainty
    confidence: float
    attribution: dict[str, Any] | None
    extraction_status: str
    extraction_version: str
    created_at: datetime
    updated_at: datetime
    provenance: list[ClaimEvidenceRead] = []
    model_config = ConfigDict(from_attributes=True)