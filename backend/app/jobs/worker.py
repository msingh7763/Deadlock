"""Background Worker Process for Async Analysis Pipelines."""

import asyncio
import hashlib
import logging
import time
import uuid
from datetime import datetime, timezone

from sqlalchemy.ext.asyncio import AsyncSession

from app.db.engine import AsyncSessionLocal
from app.db import crud
from app.engine.state_machine import JobStatus, PipelineStage, validate_status_transition
from app.jobs.queue import QUEUE_KEY, job_queue, _inmemory_queue
from app.providers.storage.base import LocalStorageProvider
from app.providers.transcription import TranscriptionProvider
from app.providers.vision import VisionProvider
from app.providers.document import DocumentExtractionProvider
from app.providers.text import TextNormalizationProvider
from app.schemas.evidence import EvidenceType
from app.providers.claims import ClaimExtractionProvider
from app.pipeline.retrieval import RetrievalService
from app.engine.reasoning import (
    ClaimRecord,
    DetectionStatus,
    InterventionType,
    VerificationResult,
    detect_deadlocks,
    reconstruct_states,
    recommend_intervention,
    verify_candidate,
)

logger = logging.getLogger(__name__)


async def _finish_stage(
    db: AsyncSession,
    job,
    stage_name: str,
    *,
    provider: str,
    model: str,
    started: float,
    success: bool,
    error_message: str | None = None,
    output_summary: dict | None = None,
    retry_count: int = 0,
    estimated_tokens: int | None = None,
    estimated_cost_usd: float | None = None,
) -> None:
    latency_ms = (time.perf_counter() - started) * 1000
    now = datetime.now(timezone.utc)
    await crud.create_job_stage(
        db,
        job_id=job.id,
        stage_name=stage_name,
        status="COMPLETED" if success else "FAILED",
        provider_used=provider,
        model_used=model,
        retry_count=retry_count,
        fallback_used=False,
        latency_ms=latency_ms,
        estimated_tokens=estimated_tokens,
        estimated_cost_usd=estimated_cost_usd,
        output_summary=output_summary,
        error_message=error_message,
        started_at=now,
        completed_at=now,
    )
    await crud.create_trace_event(
        db,
        job_id=job.id,
        stage=stage_name,
        provider=provider,
        model=model,
        latency_ms=latency_ms,
        estimated_tokens=estimated_tokens,
        estimated_cost_usd=estimated_cost_usd,
        success=success,
        retry_count=retry_count,
        fallback_used=False,
    )

async def _process_audio_source(db, job, source, file_bytes):
    provider = TranscriptionProvider()
    result = await provider.transcribe(file_bytes, source.mime_type, source.id)
    
    for segment in result.segments:
        await crud.create_extracted_evidence(
            db,
            {
                "workspace_id": job.workspace_id,
                "source_id": source.id,
                "job_id": job.id,
                "evidence_type": EvidenceType.TRANSCRIPT_SEGMENT.value,
                "content": segment.text,
                "metadata_json": {
                    "start": segment.start,
                    "end": segment.end,
                    "speaker": segment.speaker,
                    "language": result.language
                },
                "confidence": segment.confidence,
                "provider": "gemini-1.5-pro",
                "model_name": provider.model_name
            }
        )

async def _process_image_source(db, job, source, file_bytes):
    provider = VisionProvider()
    result = await provider.analyze(file_bytes, source.mime_type, source.id)
    
    for entity in result.entities:
        await crud.create_extracted_evidence(
            db,
            {
                "workspace_id": job.workspace_id,
                "source_id": source.id,
                "job_id": job.id,
                "evidence_type": EvidenceType.VISUAL_OBSERVATION.value,
                "content": entity.entity,
                "metadata_json": {
                    "state": entity.state,
                    "person": entity.person,
                    "timestamp": entity.timestamp,
                    "verbatim_evidence": entity.verbatim_evidence
                },
                "confidence": entity.confidence,
                "provider": "gemini-1.5-pro",
                "model_name": provider.model_name
            }
        )
        
    if result.raw_text:
        await crud.create_extracted_evidence(
            db,
            {
                "workspace_id": job.workspace_id,
                "source_id": source.id,
                "job_id": job.id,
                "evidence_type": EvidenceType.TEXT_CONTENT.value,
                "content": result.raw_text,
                "provider": "gemini-1.5-pro",
                "model_name": provider.model_name
            }
        )

async def _process_text_source(db, job, source, file_bytes):
    provider = TextNormalizationProvider()
    result = provider.normalize(file_bytes, source.id)
    
    await crud.create_extracted_evidence(
        db,
        {
            "workspace_id": job.workspace_id,
            "source_id": source.id,
            "job_id": job.id,
            "evidence_type": EvidenceType.TEXT_CONTENT.value,
            "content": result.raw_text,
            "normalized_content": result.normalized_text,
            "provider": "local",
        }
    )

async def _process_document_source(db, job, source, file_bytes):
    provider = DocumentExtractionProvider()
    result = provider.extract_pdf(file_bytes, source.id)
    
    for page in result.pages:
        await crud.create_extracted_evidence(
            db,
            {
                "workspace_id": job.workspace_id,
                "source_id": source.id,
                "job_id": job.id,
                "evidence_type": EvidenceType.DOCUMENT_TEXT.value,
                "content": page.text,
                "metadata_json": {
                    "page_number": page.page_number
                },
                "provider": "pypdf",
            }
        )


async def _extract_claims(db, job) -> bool:
    """Extract and persist only claims whose quote belongs to workspace evidence."""
    provider = ClaimExtractionProvider()
    failed = False
    evidence_items = await crud.get_extracted_evidence_by_workspace(db, job.workspace_id)
    selected = {str(source_id) for source_id in job.source_ids}
    for evidence in evidence_items:
        if str(evidence.source_id) not in selected:
            continue
        try:
            for item in provider.extract(evidence):
                if item.evidence_quote not in (evidence.normalized_content or evidence.content):
                    continue
                key = hashlib.sha256(f"{evidence.id}:{provider.version}:{item.normalized_claim_text}".encode()).hexdigest()
                await crud.create_claim_with_provenance(
                    db,
                    {
                        "workspace_id": job.workspace_id,
                        "claim_text": item.claim_text,
                        "normalized_claim_text": item.normalized_claim_text,
                        "subject": item.subject,
                        "predicate": item.predicate,
                        "object": item.object,
                        "qualifiers_json": item.qualifiers_json,
                        "claim_type": item.claim_type.value,
                        "polarity": item.polarity.value,
                        "certainty": item.certainty.value,
                        "confidence": item.confidence,
                        "attribution": item.attribution,
                        "extraction_status": "ACCEPTED",
                        "extraction_version": provider.version,
                        "idempotency_key": key,
                    },
                    {
                        "evidence_id": evidence.id,
                        "support_type": "DIRECT",
                        "source_location": item.source_location,
                        "evidence_quote": item.evidence_quote,
                    },
                )
        except Exception:
            logger.exception("Claim extraction failed for evidence %s", evidence.id)
            failed = True
    await db.flush()
    return failed


async def _run_reasoning(db, job) -> None:
    """Run deterministic reasoning over this job's persisted claims and provenance."""
    claims = await crud.get_claims_by_workspace(db, job.workspace_id)
    selected = {str(source_id) for source_id in job.source_ids}
    records: list[ClaimRecord] = []
    for claim in claims:
        evidence_ids = tuple(str(link.evidence_id) for link in claim.provenance)
        if not evidence_ids:
            continue
        records.append(ClaimRecord(
            entity=claim.subject,
            value=claim.object,
            claim_type=claim.claim_type,
            person=(claim.attribution or {}).get("actor"),
            polarity=claim.polarity,
            certainty=claim.certainty,
            confidence=claim.confidence,
            evidence_ids=evidence_ids,
            evidence_quote=claim.claim_text,
            timestamp=(claim.qualifiers_json or {}).get("timestamp"),
            qualifiers=claim.qualifiers_json or {},
            action=claim.predicate if claim.claim_type in {"ACTION", "COMMITMENT", "COMMUNICATION"} else None,
            attribution=claim.attribution,
        ))
    await crud.delete_mismatches_for_job(db, job.id)
    states = reconstruct_states(records)
    for candidate in detect_deadlocks(states):
        verdict = verify_candidate(candidate, records)
        recommendation = recommend_intervention(candidate, verdict)
        if candidate.status == DetectionStatus.INSUFFICIENT_EVIDENCE:
            verification_status = "INSUFFICIENT_EVIDENCE"
        elif verdict.result == VerificationResult.CONFIRMED:
            verification_status = "SUPPORTED"
        elif verdict.result == VerificationResult.REJECTED:
            verification_status = "CONTRADICTED"
        else:
            verification_status = "INSUFFICIENT_EVIDENCE"
        reality = candidate.reality.state if candidate.reality else "UNKNOWN"
        belief = candidate.belief.state if candidate.belief else (candidate.action.state if candidate.action else "UNKNOWN")
        if candidate.mismatch == "REALITY_VS_BELIEF":
            mismatch_type = "STALE_BELIEF"
        elif candidate.mismatch == "BELIEF_VS_ACTION":
            mismatch_type = "FALSE_BLOCKER"
        else:
            mismatch_type = "CONTRADICTORY_EVIDENCE"
        mismatch = await crud.create_mismatch(
            db,
            workspace_id=job.workspace_id,
            job_id=job.id,
            entity=candidate.entity,
            person=candidate.person or "UNKNOWN",
            reality_state=reality,
            belief_state=belief,
            action=candidate.action.state if candidate.action else None,
            mismatch_type=mismatch_type,
            confidence=verdict.confidence,
            verification_status=verification_status,
            human_review_status="PENDING",
            reality_evidence_ids=list(candidate.reality.evidence_ids if candidate.reality else ()),
            belief_evidence_ids=list(candidate.belief.evidence_ids if candidate.belief else candidate.action.evidence_ids if candidate.action else ()),
            skeptic_result=verdict.result.value,
            skeptic_reasoning=verdict.reasoning,
        )
        rank = 3 if recommendation.intervention_type == InterventionType.NO_ACTION else (1 if verdict.result == VerificationResult.CONFIRMED else 2)
        await crud.create_intervention(
            db,
            mismatch_id=mismatch.id,
            workspace_id=job.workspace_id,
            target_person=recommendation.target_person or "NONE",
            intervention_type=recommendation.intervention_type.value,
            information_needed=recommendation.information_needed or recommendation.reasoning,
            reasoning=recommendation.reasoning,
            supporting_evidence_summary=verdict.reasoning,
            unblocked_work=None,
            impact_score=verdict.confidence,
            confidence=verdict.confidence,
            priority_rank=rank,
        )


async def _execute_job_pipeline(job_uuid: uuid.UUID, job_id_str: str, db: AsyncSession) -> None:
        job = await crud.get_job(db, job_uuid)
        if not job:
            logger.error(f"Worker: Job {job_id_str} not found in database.")
            return

        if job.status == JobStatus.CANCELLED.value:
            logger.info(f"Worker: Job {job_id_str} was cancelled before execution.")
            return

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
        await asyncio.sleep(0.5)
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

        # STAGE 2: VALIDATING SOURCES
        sources = await crud.get_sources_by_workspace(db, job.workspace_id)
        source_map = {str(s.id): s for s in sources}
        missing_sources = [sid for sid in job.source_ids if sid not in source_map]

        if missing_sources:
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
            
        storage = LocalStorageProvider()
        
        # STAGE 3: EXTRACTING EVIDENCE (Phase 4)
        has_failure = False
        
        for idx, sid in enumerate(job.source_ids):
            source = source_map[sid]
            progress = 25.0 + (70.0 * (idx / len(job.source_ids)))
            
            job.progress_pct = progress
            stage_name = ""
            if source.source_type == "AUDIO":
                stage_name = PipelineStage.TRANSCRIBING.value
            elif source.source_type == "IMAGE":
                stage_name = PipelineStage.ANALYZING_IMAGES.value
            elif source.source_type == "TEXT":
                stage_name = PipelineStage.EXTRACTING_CLAIMS.value
            else:
                stage_name = PipelineStage.EXTRACTING_CLAIMS.value
                
            job.current_stage = stage_name
            await db.commit()
            
            await job_queue.publish_event(
                job_id_str,
                {
                    "job_id": job_id_str,
                    "status": job.status,
                    "current_stage": job.current_stage,
                    "progress_pct": job.progress_pct,
                    "message": f"Extracting evidence from {source.original_filename} ({source.source_type})...",
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                },
            )
            
            started = time.perf_counter()
            provider_name = "local"
            model_name = "deterministic"
            try:
                await crud.delete_extracted_evidence_for_job_source(db, job.id, source.id)
                file_bytes = await storage.get_bytes(source.storage_key)
                if source.source_type == "AUDIO":
                    provider_name, model_name = "gemini", "gemini-1.5-pro"
                    await _process_audio_source(db, job, source, file_bytes)
                elif source.source_type == "IMAGE":
                    provider_name, model_name = "gemini", "gemini-1.5-pro"
                    await _process_image_source(db, job, source, file_bytes)
                elif source.source_type == "TEXT":
                    provider_name, model_name = "local", "text-normalizer"
                    await _process_text_source(db, job, source, file_bytes)
                elif source.source_type == "DOCUMENT":
                    provider_name, model_name = "pypdf", "pypdf"
                    await _process_document_source(db, job, source, file_bytes)
                await _finish_stage(db, job, stage_name, provider=provider_name, model=model_name, started=started, success=True, output_summary={"source_id": str(source.id)})
            except Exception as e:
                logger.error(f"Failed to extract evidence for source {source.id}: {e}")
                has_failure = True
                await _finish_stage(db, job, stage_name, provider=provider_name, model=model_name, started=started, success=False, error_message=str(e))

        job.current_stage = PipelineStage.EXTRACTING_CLAIMS.value
        await db.commit()
        started = time.perf_counter()
        claim_failure = await _extract_claims(db, job)
        has_failure = has_failure or claim_failure
        await _finish_stage(db, job, PipelineStage.EXTRACTING_CLAIMS.value, provider="local", model="deterministic-evidence-parser", started=started, success=not claim_failure)

        job.current_stage = PipelineStage.RETRIEVING_CONTEXT.value
        await db.commit()
        started = time.perf_counter()
        try:
            claims = await crud.get_claims_by_workspace(db, job.workspace_id)
            retrieval = RetrievalService(db)
            assembled = []
            for claim in claims[:8]:
                context = await retrieval.assemble_context(job.workspace_id, claim, top_k=5)
                assembled.append({
                    "claim_id": str(claim.id),
                    "related": [str(item.claim.id) for item in context.lexically_related_claims[:5]],
                    "evidence": context.supporting_evidence_references[:8],
                })
            config = dict(job.config or {})
            config["retrieved_context"] = assembled
            job.config = config
            await _finish_stage(db, job, PipelineStage.RETRIEVING_CONTEXT.value, provider="local", model="hybrid-retrieval", started=started, success=True, output_summary={"context_items": len(assembled)})
        except Exception as e:
            logger.exception("Retrieval failed")
            has_failure = True
            await _finish_stage(db, job, PipelineStage.RETRIEVING_CONTEXT.value, provider="local", model="hybrid-retrieval", started=started, success=False, error_message=str(e))

        job.current_stage = PipelineStage.RECONSTRUCTING_STATES.value
        await db.commit()
        started = time.perf_counter()
        await _run_reasoning(db, job)
        await _finish_stage(db, job, PipelineStage.DETECTING_MISMATCHES.value, provider="local", model="deterministic-reasoner", started=started, success=True)
        await _finish_stage(db, job, PipelineStage.VERIFYING.value, provider="local", model="independent-skeptic", started=started, success=True)
        job.current_stage = PipelineStage.COMPUTING_INTERVENTIONS.value
        await db.commit()
        await _finish_stage(db, job, PipelineStage.COMPUTING_INTERVENTIONS.value, provider="local", model="minimum-intervention", started=time.perf_counter(), success=True)

        job.progress_pct = 95.0
        job.current_stage = PipelineStage.STORING_EVIDENCE.value
        await db.commit()
        job.current_stage = PipelineStage.COMPLETED.value
        
        if has_failure:
            validate_status_transition(job.status, JobStatus.PARTIAL_FAILURE.value)
            job.status = JobStatus.PARTIAL_FAILURE.value
            job.completed_at = datetime.now(timezone.utc)
        else:
            validate_status_transition(job.status, JobStatus.COMPLETED.value)
            job.status = JobStatus.COMPLETED.value
            job.completed_at = datetime.now(timezone.utc)
            
        job.progress_pct = 100.0
        await db.commit()

        await job_queue.publish_event(
            job_id_str,
            {
                "job_id": job_id_str,
                "status": job.status,
                "current_stage": job.current_stage,
                "progress_pct": 100.0,
                "message": "Extraction complete. " + ("Some sources failed." if has_failure else "All sources processed."),
                "timestamp": datetime.now(timezone.utc).isoformat(),
            },
        )
        logger.info(f"Worker: Job {job_id_str} completed with status {job.status}.")


async def process_job(job_id_str: str, session: AsyncSession | None = None) -> None:
    job_uuid = uuid.UUID(job_id_str)
    if session is not None:
        await _execute_job_pipeline(job_uuid, job_id_str, session)
    else:
        async with AsyncSessionLocal() as db:
            await _execute_job_pipeline(job_uuid, job_id_str, db)


async def run_worker() -> None:
    logger.info("DEADLOCK Background Worker Process Started.")
    r = await job_queue.get_redis()
    while True:
        try:
            job_id: str | None = None
            if r:
                res = await r.blpop(QUEUE_KEY, timeout=2)
                if res:
                    _, raw_val = res
                    job_id = raw_val.decode("utf-8") if isinstance(raw_val, bytes) else raw_val
            else:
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
