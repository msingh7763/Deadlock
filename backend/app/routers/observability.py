from __future__ import annotations

from datetime import datetime
from typing import Any, Optional
from uuid import UUID

from fastapi import APIRouter, Depends
from pydantic import BaseModel, ConfigDict
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import crud
from app.deps import get_db
from app.schemas.jobs import JobStageRead

router = APIRouter(prefix="/observability", tags=["observability"])


class TraceEventRead(BaseModel):
    id: UUID
    job_id: UUID
    stage: str
    provider: str
    model: str
    latency_ms: float
    estimated_tokens: Optional[int] = None
    estimated_cost_usd: Optional[float] = None
    success: bool
    retry_count: int
    fallback_used: bool
    confidence: Optional[float] = None
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)


class ObservabilitySummary(BaseModel):
    job_count: int
    stage_count: int
    trace_count: int
    provider_failures: int
    avg_latency_ms: float
    total_estimated_tokens: int
    total_estimated_cost_usd: float
    stages: list[JobStageRead]
    traces: list[TraceEventRead]


@router.get("/status")
async def observability_status():
    return {"status": "Observability router initialized"}


@router.get("/workspaces/{workspace_id}", response_model=ObservabilitySummary)
async def workspace_observability(workspace_id: UUID, db: AsyncSession = Depends(get_db)) -> ObservabilitySummary:
    jobs = await crud.get_jobs_by_workspace(db, workspace_id)
    stages: list[Any] = []
    traces: list[Any] = []
    for job in jobs:
        stages.extend(await crud.get_job_stages(db, job.id))
        traces.extend(await crud.get_trace_events(db, job.id))
    failures = sum(1 for trace in traces if not trace.success)
    latencies = [trace.latency_ms for trace in traces if trace.latency_ms is not None]
    tokens = [trace.estimated_tokens or 0 for trace in traces]
    costs = [trace.estimated_cost_usd or 0.0 for trace in traces]
    return ObservabilitySummary(
        job_count=len(jobs),
        stage_count=len(stages),
        trace_count=len(traces),
        provider_failures=failures,
        avg_latency_ms=(sum(latencies) / len(latencies)) if latencies else 0.0,
        total_estimated_tokens=sum(tokens),
        total_estimated_cost_usd=sum(costs),
        stages=list(stages),
        traces=list(traces),
    )
