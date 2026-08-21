from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Any, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class JobStatus(str, Enum):
    QUEUED = "QUEUED"
    TRANSCRIBING = "TRANSCRIBING"
    ANALYZING_IMAGE = "ANALYZING_IMAGE"
    EXTRACTING = "EXTRACTING"
    STORING = "STORING"
    RETRIEVING = "RETRIEVING"
    REASONING = "REASONING"
    DETECTING = "DETECTING"
    VERIFYING = "VERIFYING"
    COMPUTING_INTERVENTION = "COMPLETED"
    COMPLETED = "COMPLETED"
    PARTIAL_FAILURE = "PARTIAL_FAILURE"
    FAILED = "FAILED"


class StageStatus(str, Enum):
    PENDING = "PENDING"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    SKIPPED = "SKIPPED"


class JobCreate(BaseModel):
    workspace_id: UUID
    source_ids: list[str]
    config: Optional[dict[str, Any]] = None


class JobStageRead(BaseModel):
    id: UUID
    job_id: UUID
    stage_name: str
    status: StageStatus
    provider_used: Optional[str] = None
    model_used: Optional[str] = None
    retry_count: int = 0
    fallback_used: bool = False
    latency_ms: Optional[float] = None
    estimated_tokens: Optional[int] = None
    estimated_cost_usd: Optional[float] = None
    confidence: Optional[float] = None
    output_summary: Optional[dict[str, Any]] = None
    error_message: Optional[str] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class JobRead(BaseModel):
    id: UUID
    workspace_id: UUID
    status: JobStatus
    source_ids: list[Any] = []
    config: Optional[dict[str, Any]] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    error_message: Optional[str] = None
    stages: list[JobStageRead] = []

    model_config = ConfigDict(from_attributes=True)


class PipelineProgress(BaseModel):
    job_id: UUID
    status: JobStatus
    current_stage: str
    stages: list[JobStageRead] = []
    progress_pct: float = 0.0
