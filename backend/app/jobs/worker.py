"""Background Worker Process for Async Analysis Pipelines."""

import asyncio
import logging
from datetime import datetime, timezone
import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.db.engine import AsyncSessionLocal
from app.db import crud
from app.engine.state_machine import JobStatus, PipelineStage, validate_status_transition
from app.jobs.queue import job_queue, _inmemory_queue

logger = logging.getLogger(__name__)


async def process_job(job_id_str: str, session: AsyncSession | None = None) -> None:
    """Process a single AnalysisJob through the Phase 3 pipeline execution state machine."""
    job_uuid = uuid.UUID(job_id_str)

    if session is not None:
        await _execute_job_pipeline(job_uuid, job_id_str, session)
    else:
        async with AsyncSessionLocal() as db:
            await _execute_job_pipeline(job_uuid, job_id_str, db)


async def _execute_job_pipeline(job_uuid: uuid.UUID, job_id_str: str, db: AsyncSession) -> None:
        job = await crud.get_job(db, job_uuid)
        if not job:
            logger.error(f"Worker: Job {job_id_str} not found in database.")
            return

        # Check if job was cancelled while in queue
        if job.status == JobStatus.CANCELLED.value:
            logger.info(f"Worker: Job {job_id_str} was cancelled before execution.")
            return

        # Transition to RUNNING
        try:
            validate_status_transition(job.status, JobStatus.RUNNING.value)
            job.status = JobStatus.RUNNING.value
            job.current_stage = PipelineStage.PREPARING.value
            job.progress_pct = 10.0
            job.started_at = datetime.now(timezone.utc)
            await db.commit()

            await job_queue.publish_event(
                job_id_str,
                {
                    "job_id": job_id_str,
                    "status": job.status,
                    "current_stage": job.current_stage,
                    "progress_pct": job.progress_pct,
                    "message": "Analysis job started. Preparing workspace environment...",
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                },
            )
        except Exception as err:
            logger.error(f"Worker: Failed to start job {job_id_str}: {err}")
            return

        # STAGE 1: PREPARING -> 20%
        await asyncio.sleep(0.5)  # Simulate workspace setup
        job.progress_pct = 25.0
        job.current_stage = PipelineStage.VALIDATING_SOURCES.value
        await db.commit()

        await job_queue.publish_event(
            job_id_str,
            {
                "job_id": job_id_str,
                "status": job.status,
                "current_stage": job.current_stage,
                "progress_pct": job.progress_pct,
                "message": f"Validating {len(job.source_ids)} uploaded evidence sources...",
                "timestamp": datetime.now(timezone.utc).isoformat(),
            },
        )

        # STAGE 2: VALIDATING SOURCES -> 60%
        # Check that sources still exist and are accessible
        sources = await crud.get_sources_by_workspace(db, job.workspace_id)
        valid_source_ids = {str(s.id) for s in sources}
        missing_sources = [sid for sid in job.source_ids if sid not in valid_source_ids]

        if missing_sources:
            # Handle failure due to missing/deleted source
            job.status = JobStatus.FAILED.value
            job.failed_at = datetime.now(timezone.utc)
            job.error_code = "SOURCE_NOT_FOUND"
            job.error_message = f"Selected evidence source(s) no longer exist: {missing_sources}"
            await db.commit()

            await job_queue.publish_event(
                job_id_str,
                {
                    "job_id": job_id_str,
                    "status": job.status,
                    "current_stage": job.current_stage,
                    "progress_pct": job.progress_pct,
                    "message": f"Job failed: {job.error_message}",
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                },
            )
            return

        await asyncio.sleep(0.5)  # Validation complete

        # STAGE 3: INFRASTRUCTURE READY -> COMPLETED (100%)
        job.current_stage = PipelineStage.COMPLETED.value
        validate_status_transition(job.status, JobStatus.COMPLETED.value)
        job.status = JobStatus.COMPLETED.value
        job.progress_pct = 100.0
        job.completed_at = datetime.now(timezone.utc)
        await db.commit()

        await job_queue.publish_event(
            job_id_str,
            {
                "job_id": job_id_str,
                "status": job.status,
                "current_stage": job.current_stage,
                "progress_pct": 100.0,
                "message": "Pipeline infrastructure verification complete. Sources validated and prepared for Phase 4+ AI analysis.",
                "timestamp": datetime.now(timezone.utc).isoformat(),
            },
        )
        logger.info(f"Worker: Job {job_id_str} completed successfully.")


async def run_worker() -> None:
    """Worker loop polling Redis/in-memory queue for jobs."""
    logger.info("DEADLOCK Background Worker Process Started.")
    r = await job_queue.get_redis()

    while True:
        try:
            job_id: str | None = None
            if r:
                # Redis BLPOP with 2 second timeout
                res = await r.blpop(job_queue.QUEUE_KEY, timeout=2)
                if res:
                    _, raw_val = res
                    job_id = raw_val.decode("utf-8") if isinstance(raw_val, bytes) else raw_val
            else:
                # In-memory queue fallback
                if _inmemory_queue:
                    job_id = _inmemory_queue.pop(0)

            if job_id:
                logger.info(f"Worker dequeued job: {job_id}")
                await process_job(job_id)
            else:
                await asyncio.sleep(0.5)

        except asyncio.CancelledError:
            logger.info("Worker process stopping...")
            break
        except Exception as err:
            logger.error(f"Worker loop error: {err}")
            await asyncio.sleep(1.0)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(run_worker())
