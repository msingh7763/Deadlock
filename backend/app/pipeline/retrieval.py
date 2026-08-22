"""Focused, workspace-scoped hybrid retrieval for Phase 6."""

from __future__ import annotations

import math
import re
from collections.abc import Sequence
from datetime import datetime
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.db.models import Claim, ClaimEvidence, ExtractedEvidence
from app.schemas.retrieval import ContextAssembly, RetrievalFilters, RetrievalResult

_TOKEN_RE = re.compile(r"[a-z0-9]+")


def _tokens(value: str) -> set[str]:
    return set(_TOKEN_RE.findall(value.lower()))


def _cosine(left: Sequence[float], right: Sequence[float]) -> float:
    if not left or not right or len(left) != len(right):
        return 0.0
    left_norm = math.sqrt(sum(value * value for value in left))
    right_norm = math.sqrt(sum(value * value for value in right))
    if not left_norm or not right_norm:
        return 0.0
    return max(0.0, min(1.0, sum(a * b for a, b in zip(left, right)) / (left_norm * right_norm)))


class RetrievalService:
    """Rank claims with semantic, lexical, entity, and temporal signals."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def retrieve_relevant_claims(
        self,
        workspace_id: UUID,
        query_claim: str | Claim,
        filters: RetrievalFilters | None = None,
        top_k: int = 10,
        query_embedding: Sequence[float] | None = None,
    ) -> list[RetrievalResult]:
        filters = filters or RetrievalFilters()
        top_k = max(1, min(top_k, 100))
        query_text = query_claim.claim_text if isinstance(query_claim, Claim) else query_claim
        query_tokens = _tokens(query_text)
        query_entities = _tokens(query_claim.subject) if isinstance(query_claim, Claim) else set()
        stmt = select(Claim).options(selectinload(Claim.provenance)).where(Claim.workspace_id == workspace_id)
        if filters.claim_type:
            stmt = stmt.where(Claim.claim_type == filters.claim_type)
        if filters.source_id or filters.valid_after or filters.valid_before:
            stmt = stmt.join(ClaimEvidence, ClaimEvidence.claim_id == Claim.id).join(
                ExtractedEvidence, ExtractedEvidence.id == ClaimEvidence.evidence_id
            )
            if filters.source_id:
                stmt = stmt.where(ExtractedEvidence.source_id == filters.source_id)
            if filters.valid_after:
                stmt = stmt.where(ExtractedEvidence.created_at >= filters.valid_after)
            if filters.valid_before:
                stmt = stmt.where(ExtractedEvidence.created_at <= filters.valid_before)
        claims = list((await self.session.execute(stmt)).scalars().unique().all())
        results: list[RetrievalResult] = []
        for claim in claims:
            claim_tokens = _tokens(f"{claim.claim_text} {claim.subject} {claim.predicate} {claim.object}")
            lexical = len(query_tokens & claim_tokens) / max(1, len(query_tokens | claim_tokens))
            entities = _tokens(claim.subject) & query_entities
            entity_score = min(1.0, len(entities) / max(1, len(query_entities))) if query_entities else 0.0
            temporal = 1.0 if filters.valid_after or filters.valid_before else (0.5 if claim.created_at else 0.0)
            semantic = _cosine(query_embedding or [], claim.embedding or [])
            score = 0.55 * semantic + 0.25 * lexical + 0.12 * entity_score + 0.08 * temporal
            if score > 0 or lexical > 0 or entity_score > 0 or semantic > 0:
                results.append(RetrievalResult(
                    claim=claim,
                    score=round(score, 6),
                    component_scores={"semantic": round(semantic, 6), "lexical": round(lexical, 6), "entity": round(entity_score, 6), "temporal": round(temporal, 6)},
                    matched_entities=sorted(entities),
                ))
        results.sort(key=lambda result: (-result.score, str(result.claim.id)))
        return results[:top_k]

    async def assemble_context(
        self,
        workspace_id: UUID,
        current_claim: Claim,
        top_k: int = 10,
        query_embedding: Sequence[float] | None = None,
    ) -> ContextAssembly:
        results = await self.retrieve_relevant_claims(workspace_id, current_claim, top_k=top_k + 1, query_embedding=query_embedding)
        results = [result for result in results if result.claim.id != current_claim.id]
        return ContextAssembly(
            current_claim=current_claim,
            semantically_related_claims=[result for result in results if result.component_scores["semantic"] > 0],
            lexically_related_claims=[result for result in results if result.component_scores["lexical"] > 0],
            temporally_relevant_claims=[result for result in results if result.component_scores["temporal"] > 0],
            entity_related_claims=[result for result in results if result.matched_entities],
            supporting_evidence_references=[
                {"claim_id": str(result.claim.id), "evidence_id": str(provenance.evidence_id), "source_location": provenance.source_location}
                for result in results for provenance in result.claim.provenance
            ],
        )