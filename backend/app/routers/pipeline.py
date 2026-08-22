import uuid
from typing import Sequence

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import crud
from app.deps import get_db
from app.schemas.graphs import BeliefGraph, GraphNode, RealityGraph, StateGraphs
from app.schemas.mismatch import InterventionRead, MismatchRead
from app.schemas.pipeline import PipelineTrace, StateSlice
from app.engine.reasoning import ClaimRecord, reconstruct_states

router_graphs = APIRouter(prefix="/graphs", tags=["graphs"])
router_mismatches = APIRouter(prefix="/mismatches", tags=["mismatches"])
router_interventions = APIRouter(prefix="/interventions", tags=["interventions"])
router_review = APIRouter(prefix="/review", tags=["review"])
router_pipeline = APIRouter(tags=["pipeline"])


def _claims_to_records(claims) -> list[ClaimRecord]:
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
    return records


def _slice(item) -> StateSlice:
    return StateSlice(
        entity=item.entity,
        state=item.state,
        kind=item.kind.value,
        person=item.person,
        confidence=item.confidence,
        evidence_ids=list(item.evidence_ids),
        evidence_quotes=list(item.evidence_quotes),
    )


@router_graphs.get("/status")
async def graphs_status():
    return {"status": "Graphs router initialized"}


@router_graphs.get("/workspaces/{workspace_id}", response_model=StateGraphs)
async def get_workspace_graphs(workspace_id: uuid.UUID, db: AsyncSession = Depends(get_db)) -> StateGraphs:
    claims = await crud.get_claims_by_workspace(db, workspace_id)
    states = reconstruct_states(_claims_to_records(claims))
    reality = RealityGraph(
        nodes=[GraphNode(id=f"reality-{item.entity}", entity=item.entity, state=item.state, confidence=item.confidence, evidence_ids=list(item.evidence_ids)) for item in states.reality],
        uncertainties=list(states.uncertainties),
    )
    beliefs = {}
    for item in states.beliefs:
        person = item.person or "UNKNOWN"
        beliefs.setdefault(person, []).append(GraphNode(id=f"belief-{person}-{item.entity}", entity=item.entity, state=item.state, confidence=item.confidence, person=person, evidence_ids=list(item.evidence_ids)))
    return StateGraphs(
        reality=reality,
        beliefs=[BeliefGraph(person=person, nodes=nodes) for person, nodes in beliefs.items()],
        conflicts=list(states.conflicts),
        uncertainties=list(states.uncertainties),
    )


@router_mismatches.get("/status")
async def mismatches_status():
    return {"status": "Mismatches router initialized"}


@router_mismatches.get("/workspaces/{workspace_id}", response_model=list[MismatchRead])
async def list_workspace_mismatches(workspace_id: uuid.UUID, db: AsyncSession = Depends(get_db)) -> Sequence[MismatchRead]:
    return await crud.get_mismatches_by_workspace(db, workspace_id)


@router_interventions.get("/status")
async def interventions_status():
    return {"status": "Interventions router initialized"}


@router_interventions.get("/workspaces/{workspace_id}", response_model=list[InterventionRead])
async def list_workspace_interventions(workspace_id: uuid.UUID, db: AsyncSession = Depends(get_db)) -> Sequence[InterventionRead]:
    return await crud.get_interventions_by_workspace(db, workspace_id)


class ReviewInput(BaseModel):
    action: str
    reviewer: str | None = None
    notes: str | None = None


@router_review.get("/status")
async def review_status():
    """Return basic status of review router."""
    return {"status": "Review router initialized"}

@router_review.get("/queue", response_model=list[MismatchRead])
async def review_queue(workspace_id: uuid.UUID, db: AsyncSession = Depends(get_db)) -> Sequence[MismatchRead]:
    """Return mismatches pending human review for the given workspace."""
    mismatches = await crud.get_mismatches_by_workspace(db, workspace_id)
    pending = [m for m in mismatches if getattr(m, "human_review_status", None) == "PENDING"]
    return pending


@router_review.post("/mismatches/{mismatch_id}")
async def review_mismatch(mismatch_id: uuid.UUID, data: ReviewInput, db: AsyncSession = Depends(get_db)):
    mismatch = await crud.get_mismatch(db, mismatch_id)
    if not mismatch:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Mismatch not found")
    action = data.action.upper()
    if action not in {"CONFIRM", "REJECT", "EDIT"}:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="action must be CONFIRM, REJECT, or EDIT")
    mapping = {"CONFIRM": "CONFIRMED", "REJECT": "REJECTED", "EDIT": "EDITED"}
    mismatch.human_review_status = mapping[action]
    await crud.create_human_review(
        db,
        mismatch_id=mismatch.id,
        workspace_id=mismatch.workspace_id,
        reviewer=data.reviewer,
        action=action,
        notes=data.notes,
    )
    await db.commit()
    return {"mismatch_id": str(mismatch.id), "human_review_status": mismatch.human_review_status}


@router_pipeline.get("/workspaces/{workspace_id}/pipeline-trace", response_model=PipelineTrace)
async def get_pipeline_trace(workspace_id: uuid.UUID, db: AsyncSession = Depends(get_db)) -> PipelineTrace:
    workspace = await crud.get_workspace(db, workspace_id)
    if not workspace:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workspace not found")
    sources = await crud.get_sources_by_workspace(db, workspace_id)
    evidence = await crud.get_extracted_evidence_by_workspace(db, workspace_id)
    claims = await crud.get_claims_by_workspace(db, workspace_id)
    jobs = await crud.get_jobs_by_workspace(db, workspace_id)
    retrieved = []
    for job in jobs:
        retrieved.extend((job.config or {}).get("retrieved_context") or [])
    states = reconstruct_states(_claims_to_records(claims))
    return PipelineTrace(
        workspace_id=workspace_id,
        sources=list(sources),
        evidence=list(evidence),
        claims=list(claims),
        retrieved_context=retrieved,
        reality=[_slice(item) for item in states.reality],
        beliefs=[_slice(item) for item in states.beliefs],
        actions=[_slice(item) for item in states.actions],
        communications=[_slice(item) for item in states.communications],
        conflicts=list(states.conflicts),
        uncertainties=list(states.uncertainties),
        deadlock_candidates=list(await crud.get_mismatches_by_workspace(db, workspace_id)),
        interventions=list(await crud.get_interventions_by_workspace(db, workspace_id)),
    )
