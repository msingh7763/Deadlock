"""Typed Async CRUD operations for DEADLOCK."""

from __future__ import annotations

import uuid
from typing import Any, Sequence

from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import (
    AnalysisJob,
    EntityAlias,
    Evidence,
    HumanReview,
    Intervention,
    JobStage,
    Mismatch,
    Source,
    TraceEvent,
    Workspace,
)


# ── Workspace CRUD ──────────────────────────────────────────────────

async def create_workspace(session: AsyncSession, name: str, description: str | None = None, settings_json: dict[str, Any] | None = None) -> Workspace:
    ws = Workspace(name=name, description=description, settings_json=settings_json)
    session.add(ws)
    await session.commit()
    await session.refresh(ws)
    return ws


async def get_workspace(session: AsyncSession, workspace_id: uuid.UUID) -> Workspace | None:
    res = await session.execute(select(Workspace).where(Workspace.id == workspace_id))
    return res.scalar_one_or_none()


async def list_workspaces(session: AsyncSession) -> Sequence[Workspace]:
    res = await session.execute(select(Workspace).order_by(Workspace.created_at.desc()))
    return res.scalars().all()


async def update_workspace(
    session: AsyncSession,
    workspace_id: uuid.UUID,
    name: str | None = None,
    description: str | None = None,
    settings_json: dict[str, Any] | None = None,
) -> Workspace | None:
    ws = await get_workspace(session, workspace_id)
    if not ws:
        return None
    if name is not None:
        ws.name = name
    if description is not None:
        ws.description = description
    if settings_json is not None:
        ws.settings_json = settings_json
    await session.commit()
    await session.refresh(ws)
    return ws


async def delete_workspace(session: AsyncSession, workspace_id: uuid.UUID) -> bool:
    ws = await get_workspace(session, workspace_id)
    if not ws:
        return False
    await session.delete(ws)
    await session.commit()
    return True


# ── Source CRUD ──────────────────────────────────────────────────────

async def create_source(
    session: AsyncSession,
    workspace_id: uuid.UUID,
    source_type: str,
    original_filename: str,
    storage_key: str,
    mime_type: str,
    size_bytes: int,
    raw_text: str | None = None,
    status: str = "UPLOADED",
) -> Source:
    source = Source(
        workspace_id=workspace_id,
        source_type=source_type,
        original_filename=original_filename,
        storage_key=storage_key,
        mime_type=mime_type,
        size_bytes=size_bytes,
        raw_text=raw_text,
        status=status,
    )
    session.add(source)
    await session.commit()
    await session.refresh(source)
    return source


async def get_source(session: AsyncSession, source_id: uuid.UUID) -> Source | None:
    res = await session.execute(select(Source).where(Source.id == source_id))
    return res.scalar_one_or_none()


async def get_sources_by_workspace(session: AsyncSession, workspace_id: uuid.UUID) -> Sequence[Source]:
    res = await session.execute(
        select(Source).where(Source.workspace_id == workspace_id).order_by(Source.created_at.desc())
    )
    return res.scalars().all()


async def delete_source(session: AsyncSession, source_id: uuid.UUID) -> Source | None:
    source = await get_source(session, source_id)
    if not source:
        return None
    await session.delete(source)
    await session.commit()
    return source


# ── Evidence CRUD ─────────────────────────────────────────────────────

async def create_evidence(session: AsyncSession, **kwargs: Any) -> Evidence:
    ev = Evidence(**kwargs)
    session.add(ev)
    await session.commit()
    await session.refresh(ev)
    return ev


async def get_evidence_by_workspace(session: AsyncSession, workspace_id: uuid.UUID) -> Sequence[Evidence]:
    res = await session.execute(select(Evidence).where(Evidence.workspace_id == workspace_id).order_by(Evidence.created_at.desc()))
    return res.scalars().all()


# ── AnalysisJob CRUD ─────────────────────────────────────────────────

async def create_job(session: AsyncSession, workspace_id: uuid.UUID, source_ids: list[str], config: dict[str, Any] | None = None) -> AnalysisJob:
    job = AnalysisJob(workspace_id=workspace_id, source_ids=source_ids, config=config, status="QUEUED")
    session.add(job)
    await session.commit()
    fetched = await get_job(session, job.id)
    assert fetched is not None
    return fetched


async def get_job(session: AsyncSession, job_id: uuid.UUID) -> AnalysisJob | None:
    res = await session.execute(
        select(AnalysisJob).options(selectinload(AnalysisJob.stages)).where(AnalysisJob.id == job_id)
    )
    return res.scalar_one_or_none()


async def update_job_status(session: AsyncSession, job_id: uuid.UUID, status: str, error_message: str | None = None) -> AnalysisJob | None:
    job = await get_job(session, job_id)
    if job:
        job.status = status
        if error_message:
            job.error_message = error_message
        await session.commit()
        await session.refresh(job)
    return job


# ── Mismatch & Intervention CRUD ─────────────────────────────────────

async def create_mismatch(session: AsyncSession, **kwargs: Any) -> Mismatch:
    mm = Mismatch(**kwargs)
    session.add(mm)
    await session.commit()
    await session.refresh(mm)
    return mm


async def get_mismatches_by_workspace(session: AsyncSession, workspace_id: uuid.UUID) -> Sequence[Mismatch]:
    res = await session.execute(select(Mismatch).where(Mismatch.workspace_id == workspace_id).order_by(Mismatch.created_at.desc()))
    return res.scalars().all()


async def create_intervention(session: AsyncSession, **kwargs: Any) -> Intervention:
    it = Intervention(**kwargs)
    session.add(it)
    await session.commit()
    await session.refresh(it)
    return it


async def create_trace_event(session: AsyncSession, **kwargs: Any) -> TraceEvent:
    te = TraceEvent(**kwargs)
    session.add(te)
    await session.commit()
    return te
