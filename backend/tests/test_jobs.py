"""Unit and Integration Tests for Analysis Jobs, Pipeline State Machine, Worker, and SSE (Phase 3)."""

import uuid
import pytest
from httpx import AsyncClient

from app.engine.state_machine import JobStatus, PipelineStage, validate_status_transition
from app.jobs.worker import process_job
from app.db import crud


# ── State Machine Unit Tests ────────────────────────────────────────

def test_state_machine_valid_transitions():
    # Valid transitions should not raise
    validate_status_transition(JobStatus.QUEUED.value, JobStatus.RUNNING.value)
    validate_status_transition(JobStatus.QUEUED.value, JobStatus.CANCELLED.value)
    validate_status_transition(JobStatus.RUNNING.value, JobStatus.COMPLETED.value)
    validate_status_transition(JobStatus.RUNNING.value, JobStatus.FAILED.value)


def test_state_machine_invalid_transitions():
    # Terminal state transitions should raise ValueError
    with pytest.raises(ValueError, match="Invalid job status transition"):
        validate_status_transition(JobStatus.COMPLETED.value, JobStatus.RUNNING.value)

    with pytest.raises(ValueError, match="Invalid job status transition"):
        validate_status_transition(JobStatus.CANCELLED.value, JobStatus.COMPLETED.value)


# ── AnalysisJob API Integration Tests ───────────────────────────────

async def test_create_analysis_job_success(client: AsyncClient):
    # 1. Create workspace
    ws_res = await client.post("/api/workspaces/", json={"name": "Job WS"})
    ws_id = ws_res.json()["id"]

    # 2. Add source to workspace
    src_res = await client.post(f"/api/workspaces/{ws_id}/sources/text", json={"text": "Evidence text"})
    src_id = src_res.json()["id"]

    # 3. Create AnalysisJob
    job_res = await client.post(
        f"/api/workspaces/{ws_id}/analysis",
        json={"source_ids": [src_id]},
    )
    assert job_res.status_code == 201
    data = job_res.json()
    assert data["status"] == "QUEUED"
    assert data["current_stage"] == "QUEUED"
    assert data["source_ids"] == [src_id]
    assert data["progress_pct"] == 0.0


async def test_create_analysis_job_empty_sources_rejection(client: AsyncClient):
    ws_res = await client.post("/api/workspaces/", json={"name": "Empty Sources WS"})
    ws_id = ws_res.json()["id"]

    res = await client.post(
        f"/api/workspaces/{ws_id}/analysis",
        json={"source_ids": []},
    )
    assert res.status_code == 422 or res.status_code == 400


async def test_create_analysis_job_foreign_source_rejection(client: AsyncClient):
    # Workspace 1 & Source 1
    ws1_res = await client.post("/api/workspaces/", json={"name": "WS 1"})
    ws1_id = ws1_res.json()["id"]
    src1_res = await client.post(f"/api/workspaces/{ws1_id}/sources/text", json={"text": "WS1 text"})
    src1_id = src1_res.json()["id"]

    # Workspace 2
    ws2_res = await client.post("/api/workspaces/", json={"name": "WS 2"})
    ws2_id = ws2_res.json()["id"]

    # Try creating job in WS 2 using src1_id from WS 1
    res = await client.post(
        f"/api/workspaces/{ws2_id}/analysis",
        json={"source_ids": [src1_id]},
    )
    assert res.status_code == 400
    assert "do not belong to workspace" in res.json()["detail"]


async def test_get_and_cancel_analysis_job(client: AsyncClient):
    ws_res = await client.post("/api/workspaces/", json={"name": "Cancel WS"})
    ws_id = ws_res.json()["id"]
    src_res = await client.post(f"/api/workspaces/{ws_id}/sources/text", json={"text": "Text"})
    src_id = src_res.json()["id"]

    job_res = await client.post(f"/api/workspaces/{ws_id}/analysis", json={"source_ids": [src_id]})
    job_id = job_res.json()["id"]

    # Get job details
    get_res = await client.get(f"/api/analysis/{job_id}")
    assert get_res.status_code == 200
    assert get_res.json()["id"] == job_id

    # Cancel job
    cancel_res = await client.post(f"/api/analysis/{job_id}/cancel")
    assert cancel_res.status_code == 200
    assert cancel_res.json()["status"] == "CANCELLED"

    # Try cancelling again (terminal state rejection)
    re_cancel = await client.post(f"/api/analysis/{job_id}/cancel")
    assert re_cancel.status_code == 400


# ── Worker Processing Execution Test ────────────────────────────────

from conftest import TestingSessionLocal


async def test_worker_process_job_execution(client: AsyncClient):
    ws_res = await client.post("/api/workspaces/", json={"name": "Worker Execution WS"})
    ws_id = ws_res.json()["id"]
    src_res = await client.post(f"/api/workspaces/{ws_id}/sources/text", json={"text": "Worker text"})
    src_id = src_res.json()["id"]

    job_res = await client.post(f"/api/workspaces/{ws_id}/analysis", json={"source_ids": [src_id]})
    job_id = job_res.json()["id"]

    # Execute worker processing
    async with TestingSessionLocal() as db_session:
        await process_job(job_id, session=db_session)

    # Inspect job status after worker completion
    get_res = await client.get(f"/api/analysis/{job_id}")
    assert get_res.status_code == 200
    data = get_res.json()
    assert data["status"] == "COMPLETED"
    assert data["current_stage"] == "COMPLETED"
    assert data["progress_pct"] == 100.0
