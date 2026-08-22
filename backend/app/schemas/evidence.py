from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Any, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class ClaimType(str, Enum):
    FACT = "FACT"
    BELIEF = "BELIEF"
    DECISION = "DECISION"
    WAITING = "WAITING"
    COMMITMENT = "COMMITMENT"
    CONTRADICTION = "CONTRADICTION"
    UNKNOWN = "UNKNOWN"


class SourceType(str, Enum):
    AUDIO = "AUDIO"
    IMAGE = "IMAGE"
    TEXT = "TEXT"
    DOCUMENT = "DOCUMENT"


class EvidenceBase(BaseModel):
    entity: str
    normalized_entity: str
    claim_type: ClaimType
    person: Optional[str] = None
    state: Optional[str] = None
    action: Optional[str] = None
    verbatim_evidence: str
    confidence: float = 1.0
    evidence_timestamp: Optional[datetime] = None


class EvidenceCreate(EvidenceBase):
    workspace_id: UUID
    source_id: Optional[UUID] = None
    job_id: Optional[UUID] = None


class EvidenceRead(EvidenceBase):
    id: UUID
    workspace_id: UUID
    source_id: Optional[UUID] = None
    job_id: Optional[UUID] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TranscriptSegment(BaseModel):
    start: float
    end: float
    text: str
    speaker: Optional[str] = None
    confidence: float = 1.0


class TranscriptOutput(BaseModel):
    transcript: str
    language: str = "en"
    segments: list[TranscriptSegment] = []
    source_id: Optional[str] = None
    confidence: float = 1.0


class VisionEntity(BaseModel):
    entity: str
    state: str
    person: Optional[str] = None
    timestamp: Optional[str] = None
    verbatim_evidence: str
    confidence: float = 1.0


class VisionOutput(BaseModel):
    entities: list[VisionEntity] = []
    source_id: Optional[str] = None
    raw_text: Optional[str] = None


class EvidenceType(str, Enum):
    TRANSCRIPT_SEGMENT = "TRANSCRIPT_SEGMENT"
    VISUAL_OBSERVATION = "VISUAL_OBSERVATION"
    TEXT_CONTENT = "TEXT_CONTENT"
    DOCUMENT_TEXT = "DOCUMENT_TEXT"


class ExtractedEvidenceBase(BaseModel):
    evidence_type: EvidenceType
    content: str
    normalized_content: Optional[str] = None
    metadata_json: dict[str, Any] = {}
    confidence: Optional[float] = None
    provider: Optional[str] = None
    model_name: Optional[str] = None


class ExtractedEvidenceCreate(ExtractedEvidenceBase):
    workspace_id: UUID
    source_id: UUID
    job_id: Optional[UUID] = None


class ExtractedEvidenceRead(ExtractedEvidenceBase):
    id: UUID
    workspace_id: UUID
    source_id: UUID
    job_id: Optional[UUID] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
