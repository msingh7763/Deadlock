"""SQLAlchemy ORM Data Models."""

from __future__ import annotations

import uuid
import enum
from datetime import datetime
from typing import Any, Optional

from pgvector.sqlalchemy import Vector
from sqlalchemy import (
    JSON,
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    """Base class for ORM models."""
    pass


class Workspace(Base):
    __tablename__ = "workspaces"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    settings_json: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    sources: Mapped[list[Source]] = relationship("Source", back_populates="workspace", cascade="all, delete-orphan")
    evidence_items: Mapped[list[Evidence]] = relationship("Evidence", back_populates="workspace", cascade="all, delete-orphan")
    jobs: Mapped[list[AnalysisJob]] = relationship("AnalysisJob", back_populates="workspace", cascade="all, delete-orphan")
    aliases: Mapped[list[EntityAlias]] = relationship("EntityAlias", back_populates="workspace", cascade="all, delete-orphan")
    mismatches: Mapped[list[Mismatch]] = relationship("Mismatch", back_populates="workspace", cascade="all, delete-orphan")
    extracted_evidence: Mapped[list["ExtractedEvidence"]] = relationship("ExtractedEvidence", back_populates="workspace", cascade="all, delete-orphan")
    claims: Mapped[list["Claim"]] = relationship("Claim", back_populates="workspace", cascade="all, delete-orphan")
    uploads: Mapped[list["Upload"]] = relationship("Upload", back_populates="workspace", cascade="all, delete-orphan")


class Upload(Base):
    __tablename__ = "uploads"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    workspace_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False)
    filename: Mapped[str] = mapped_column(String(255), nullable=False)
    content_type: Mapped[str] = mapped_column(String(100), nullable=False)
    size: Mapped[int] = mapped_column(Integer, nullable=False)
    path: Mapped[str] = mapped_column(String(500), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    workspace: Mapped[Workspace] = relationship("Workspace", back_populates="uploads")


class Source(Base):
    __tablename__ = "sources"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    workspace_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False)
    source_type: Mapped[str] = mapped_column(String(50), nullable=False)  # AUDIO, IMAGE, TEXT, DOCUMENT
    original_filename: Mapped[str] = mapped_column(String(512), nullable=False)
    storage_key: Mapped[str] = mapped_column(String(1024), nullable=False)
    mime_type: Mapped[str] = mapped_column(String(128), nullable=False)
    size_bytes: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    raw_text: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(50), default="UPLOADED")  # UPLOADING, UPLOADED, VALIDATION_FAILED, PROCESSING_PENDING, FAILED
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    workspace: Mapped[Workspace] = relationship("Workspace", back_populates="sources")
    evidence_items: Mapped[list[Evidence]] = relationship("Evidence", back_populates="source", cascade="all, delete-orphan")
    extracted_evidence: Mapped[list["ExtractedEvidence"]] = relationship("ExtractedEvidence", back_populates="source", cascade="all, delete-orphan")


class Evidence(Base):
    __tablename__ = "evidence"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    workspace_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False)
    source_id: Mapped[Optional[uuid.UUID]] = mapped_column(ForeignKey("sources.id", ondelete="SET NULL"), nullable=True)
    job_id: Mapped[Optional[uuid.UUID]] = mapped_column(ForeignKey("analysis_jobs.id", ondelete="SET NULL"), nullable=True)
    entity: Mapped[str] = mapped_column(String(255), nullable=False)
    normalized_entity: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    claim_type: Mapped[str] = mapped_column(String(50), nullable=False)  # FACT, BELIEF, DECISION, WAITING, COMMITMENT, CONTRADICTION, UNKNOWN
    person: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    state: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    action: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    verbatim_evidence: Mapped[str] = mapped_column(Text, nullable=False)
    confidence: Mapped[float] = mapped_column(Float, default=1.0)
    evidence_timestamp: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    embedding: Mapped[Optional[Any]] = mapped_column(Vector(1536), nullable=True)

    workspace: Mapped[Workspace] = relationship("Workspace", back_populates="evidence_items")
    source: Mapped[Optional[Source]] = relationship("Source", back_populates="evidence_items")
    job: Mapped[Optional[AnalysisJob]] = relationship("AnalysisJob", back_populates="evidence_items")


class EntityAlias(Base):
    __tablename__ = "entity_aliases"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    workspace_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False)
    canonical_entity: Mapped[str] = mapped_column(String(255), nullable=False)
    alias: Mapped[str] = mapped_column(String(255), nullable=False)
    merge_status: Mapped[str] = mapped_column(String(50), default="AUTO")  # AUTO, HUMAN_CONFIRMED, HUMAN_REJECTED
    similarity_score: Mapped[float] = mapped_column(Float, default=1.0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    workspace: Mapped[Workspace] = relationship("Workspace", back_populates="aliases")


class AnalysisJob(Base):
    __tablename__ = "analysis_jobs"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    workspace_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False)
    status: Mapped[str] = mapped_column(String(50), default="QUEUED")  # QUEUED, RUNNING, PARTIAL_FAILURE, COMPLETED, FAILED, CANCELLED
    current_stage: Mapped[str] = mapped_column(String(100), default="QUEUED")
    progress_pct: Mapped[float] = mapped_column(Float, default=0.0)
    source_ids: Mapped[list[Any]] = mapped_column(JSON, default=list)
    config: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, nullable=True)
    started_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    failed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    error_code: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    error_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    retry_count: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    workspace: Mapped[Workspace] = relationship("Workspace", back_populates="jobs")
    stages: Mapped[list[JobStage]] = relationship("JobStage", back_populates="job", cascade="all, delete-orphan")
    evidence_items: Mapped[list[Evidence]] = relationship("Evidence", back_populates="job")
    mismatches: Mapped[list[Mismatch]] = relationship("Mismatch", back_populates="job")
    traces: Mapped[list[TraceEvent]] = relationship("TraceEvent", back_populates="job")
    extracted_evidence: Mapped[list["ExtractedEvidence"]] = relationship("ExtractedEvidence", back_populates="job")


class JobStage(Base):
    __tablename__ = "job_stages"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    job_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("analysis_jobs.id", ondelete="CASCADE"), nullable=False)
    stage_name: Mapped[str] = mapped_column(String(100), nullable=False)
    status: Mapped[str] = mapped_column(String(50), default="PENDING")
    provider_used: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    model_used: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    retry_count: Mapped[int] = mapped_column(Integer, default=0)
    fallback_used: Mapped[bool] = mapped_column(Boolean, default=False)
    latency_ms: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    estimated_tokens: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    estimated_cost_usd: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    confidence: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    output_summary: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, nullable=True)
    error_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    started_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    job: Mapped[AnalysisJob] = relationship("AnalysisJob", back_populates="stages")


class Mismatch(Base):
    __tablename__ = "mismatches"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    workspace_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False)
    job_id: Mapped[Optional[uuid.UUID]] = mapped_column(ForeignKey("analysis_jobs.id", ondelete="SET NULL"), nullable=True)
    entity: Mapped[str] = mapped_column(String(255), nullable=False)
    person: Mapped[str] = mapped_column(String(255), nullable=False)
    reality_state: Mapped[str] = mapped_column(String(255), nullable=False)
    belief_state: Mapped[str] = mapped_column(String(255), nullable=False)
    action: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    mismatch_type: Mapped[str] = mapped_column(String(50), nullable=False)
    confidence: Mapped[float] = mapped_column(Float, default=1.0)
    verification_status: Mapped[str] = mapped_column(String(50), default="PENDING")
    human_review_status: Mapped[str] = mapped_column(String(50), default="PENDING")
    reality_evidence_ids: Mapped[list[Any]] = mapped_column(JSON, default=list)
    belief_evidence_ids: Mapped[list[Any]] = mapped_column(JSON, default=list)
    skeptic_result: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    skeptic_reasoning: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    workspace: Mapped[Workspace] = relationship("Workspace", back_populates="mismatches")
    job: Mapped[Optional[AnalysisJob]] = relationship("AnalysisJob", back_populates="mismatches")
    interventions: Mapped[list[Intervention]] = relationship("Intervention", back_populates="mismatch", cascade="all, delete-orphan")
    reviews: Mapped[list[HumanReview]] = relationship("HumanReview", back_populates="mismatch", cascade="all, delete-orphan")


class Intervention(Base):
    __tablename__ = "interventions"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    mismatch_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("mismatches.id", ondelete="CASCADE"), nullable=False)
    workspace_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False)
    target_person: Mapped[str] = mapped_column(String(255), nullable=False)
    intervention_type: Mapped[str] = mapped_column(String(50), nullable=False, default="HUMAN_REVIEW")
    information_needed: Mapped[str] = mapped_column(Text, nullable=False)
    reasoning: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    supporting_evidence_summary: Mapped[str] = mapped_column(Text, nullable=False)
    unblocked_work: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    impact_score: Mapped[float] = mapped_column(Float, default=0.0)
    confidence: Mapped[float] = mapped_column(Float, default=1.0)
    priority_rank: Mapped[int] = mapped_column(Integer, default=1)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    mismatch: Mapped[Mismatch] = relationship("Mismatch", back_populates="interventions")


class HumanReview(Base):
    __tablename__ = "human_reviews"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    mismatch_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("mismatches.id", ondelete="CASCADE"), nullable=False)
    workspace_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False)
    reviewer: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    action: Mapped[str] = mapped_column(String(50), nullable=False)  # CONFIRM, REJECT, EDIT
    corrections: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, nullable=True)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    mismatch: Mapped[Mismatch] = relationship("Mismatch", back_populates="reviews")


class TraceEvent(Base):
    __tablename__ = "trace_events"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    job_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("analysis_jobs.id", ondelete="CASCADE"), nullable=False)
    stage: Mapped[str] = mapped_column(String(100), nullable=False)
    provider: Mapped[str] = mapped_column(String(100), nullable=False)
    model: Mapped[str] = mapped_column(String(100), nullable=False)
    prompt_version: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    latency_ms: Mapped[float] = mapped_column(Float, default=0.0)
    estimated_tokens: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    estimated_cost_usd: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    success: Mapped[bool] = mapped_column(Boolean, default=True)
    retry_count: Mapped[int] = mapped_column(Integer, default=0)
    fallback_used: Mapped[bool] = mapped_column(Boolean, default=False)
    confidence: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    job: Mapped[AnalysisJob] = relationship("AnalysisJob", back_populates="traces")


class EvidenceType(str, enum.Enum):
    TRANSCRIPT_SEGMENT = "TRANSCRIPT_SEGMENT"
    VISUAL_OBSERVATION = "VISUAL_OBSERVATION"
    TEXT_CONTENT = "TEXT_CONTENT"
    DOCUMENT_TEXT = "DOCUMENT_TEXT"


class ExtractedEvidence(Base):
    __tablename__ = "extracted_evidence"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    workspace_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("workspaces.id", ondelete="CASCADE"), index=True)
    source_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("sources.id", ondelete="CASCADE"), index=True)
    job_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("analysis_jobs.id", ondelete="SET NULL"), nullable=True, index=True)
    
    evidence_type: Mapped[str] = mapped_column(String(50), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    normalized_content: Mapped[str | None] = mapped_column(Text, nullable=True)
    
    metadata_json: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    confidence: Mapped[float | None] = mapped_column(nullable=True)
    
    provider: Mapped[str | None] = mapped_column(String(100), nullable=True)
    model_name: Mapped[str | None] = mapped_column(String(100), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    workspace: Mapped[Workspace] = relationship("Workspace", back_populates="extracted_evidence")
    source: Mapped["Source"] = relationship("Source", back_populates="extracted_evidence")
    job: Mapped[AnalysisJob] = relationship("AnalysisJob", back_populates="extracted_evidence")


class Claim(Base):
    __tablename__ = "claims"
    __table_args__ = (UniqueConstraint("idempotency_key", name="uq_claim_idempotency_key"),)

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    workspace_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("workspaces.id", ondelete="CASCADE"), index=True)
    claim_text: Mapped[str] = mapped_column(Text, nullable=False)
    normalized_claim_text: Mapped[str] = mapped_column(Text, nullable=False)
    subject: Mapped[str] = mapped_column(String(255), nullable=False)
    predicate: Mapped[str] = mapped_column(String(100), nullable=False)
    object: Mapped[str] = mapped_column(Text, nullable=False)
    qualifiers_json: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    claim_type: Mapped[str] = mapped_column(String(50), nullable=False)
    polarity: Mapped[str] = mapped_column(String(20), nullable=False, default="POSITIVE")
    certainty: Mapped[str] = mapped_column(String(20), nullable=False, default="ASSERTED")
    confidence: Mapped[float] = mapped_column(Float, nullable=False, default=1.0)
    attribution: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    embedding: Mapped[Optional[Any]] = mapped_column(Vector(1536), nullable=True)
    extraction_status: Mapped[str] = mapped_column(String(30), nullable=False, default="ACCEPTED")
    extraction_version: Mapped[str] = mapped_column(String(30), nullable=False, default="phase5-v1")
    idempotency_key: Mapped[str] = mapped_column(String(128), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    workspace: Mapped[Workspace] = relationship("Workspace", back_populates="claims")
    provenance: Mapped[list["ClaimEvidence"]] = relationship("ClaimEvidence", back_populates="claim", cascade="all, delete-orphan")


class ClaimEvidence(Base):
    __tablename__ = "claim_evidence"
    __table_args__ = (UniqueConstraint("claim_id", "evidence_id", "source_location", name="uq_claim_evidence_link"),)

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    claim_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("claims.id", ondelete="CASCADE"), index=True)
    evidence_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("extracted_evidence.id", ondelete="CASCADE"), index=True)
    support_type: Mapped[str] = mapped_column(String(20), nullable=False, default="DIRECT")
    source_location: Mapped[str] = mapped_column(String(255), nullable=False)
    evidence_quote: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    claim: Mapped[Claim] = relationship("Claim", back_populates="provenance")
    evidence: Mapped[ExtractedEvidence] = relationship("ExtractedEvidence")
