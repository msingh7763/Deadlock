from __future__ import annotations

from datetime import datetime
from typing import Any, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field
from app.engine.state_machine import JobStatus, PipelineStage


class JobCreateInput(BaseModel):
    source_ids: list[UUID] = Field(..., min_length=1, description="List of uploaded source IDs to analyze")
    config: Optional[dict[str, Any]] = None


class JobStageRead(BaseModel):
    id: UUID
    job_id: UUID
    stage_name: str
    status: str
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
    current_stage: PipelineStage
    progress_pct: float = 0.0
    source_ids: list[Any] = []
    config: Optional[dict[str, Any]] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    failed_at: Optional[datetime] = None
    error_code: Optional[str] = None
    error_message: Optional[str] = None
    retry_count: int = 0
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class JobCancelResponse(BaseModel):
    job_id: UUID
    status: JobStatus
    message: str


JobCreate = JobCreateInput


class PipelineProgress(BaseModel):
    job_id: UUID
    status: JobStatus
    current_stage: PipelineStage
    progress_pct: float
    message: str
    timestamp: datetime
