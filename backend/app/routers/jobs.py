"""Router for Analysis Job Management and Live SSE Progress Streaming (Phase 3)."""

import asyncio
import json
from uuid import UUID
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import crud
from app.deps import get_db
from app.engine.state_machine import JobStatus, PipelineStage, validate_status_transition
from app.jobs.queue import job_queue
from app.schemas.jobs import JobCancelResponse, JobCreateInput, JobRead

router = APIRouter(tags=["jobs"])


@router.post(
    "/workspaces/{workspace_id}/analysis",
    response_model=JobRead,
    status_code=status.HTTP_201_CREATED,
)
async def create_analysis_job(
    workspace_id: UUID,
    data: JobCreateInput,
    db: AsyncSession = Depends(get_db),
):
    """Create and enqueue a persistent AnalysisJob for selected workspace sources."""
    # 1. Validate workspace exists
    workspace = await crud.get_workspace(db, workspace_id)
    if not workspace:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workspace not found")

    # 2. Validate sources exist and belong to workspace
    workspace_sources = await crud.get_sources_by_workspace(db, workspace_id)
    workspace_source_ids = {str(s.id) for s in workspace_sources}

    req_source_ids = [str(sid) for sid in data.source_ids]
    invalid_ids = [sid for sid in req_source_ids if sid not in workspace_source_ids]

    if invalid_ids:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Selected source ID(s) do not belong to workspace '{workspace_id}': {invalid_ids}",
        )

    # 3. Create persistent AnalysisJob in DB
    job = await crud.create_job(
        session=db,
        workspace_id=workspace_id,
        source_ids=req_source_ids,
        config=data.config,
    )
    job.current_stage = PipelineStage.QUEUED.value
    await db.commit()
    await db.refresh(job)

    # 4. Enqueue to Redis queue
    await job_queue.enqueue_job(str(job.id))

    return job


@router.get(
    "/analysis/{job_id}",
    response_model=JobRead,
)
async def get_analysis_job(
    job_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    """Get status, current stage, and progress of an AnalysisJob."""
    job = await crud.get_job(db, job_id)
    if not job:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Analysis job not found")
    return job


@router.post(
    "/analysis/{job_id}/cancel",
    response_model=JobCancelResponse,
)
async def cancel_analysis_job(
    job_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    """Cancel an active or queued AnalysisJob."""
    job = await crud.get_job(db, job_id)
    if not job:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Analysis job not found")

    if job.status in (JobStatus.COMPLETED.value, JobStatus.FAILED.value, JobStatus.CANCELLED.value):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot cancel job in terminal status '{job.status}'",
        )

    now_iso = datetime.now(timezone.utc).isoformat()
    validate_status_transition(job.status, JobStatus.CANCELLED.value)
    job.status = JobStatus.CANCELLED.value
    await db.commit()

    # Broadcast cancellation event
    await job_queue.publish_event(
        str(job_id),
        {
            "job_id": str(job_id),
            "status": JobStatus.CANCELLED.value,
            "current_stage": job.current_stage,
            "progress_pct": job.progress_pct,
            "message": "Analysis job cancelled by user.",
            "timestamp": now_iso,
        },
    )

    return JobCancelResponse(
        job_id=job.id,
        status=JobStatus.CANCELLED,
        message="Analysis job cancelled successfully.",
    )


@router.get(
    "/analysis/{job_id}/events",
    response_class=StreamingResponse,
)
async def stream_job_events(job_id: UUID):
    """Server-Sent Events (SSE) stream yielding real-time progress events for a job."""

    async def event_generator():
        try:
            async for payload in job_queue.subscribe_events(str(job_id)):
                yield f"data: {payload}\n\n"
        except asyncio.CancelledError:
            pass

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )
