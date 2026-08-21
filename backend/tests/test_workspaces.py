"""Unit and API integration tests for Workspaces CRUD and schema validations."""

import uuid
import pytest
from httpx import AsyncClient
from pydantic import ValidationError

from app.schemas.workspace import WorkspaceCreate, WorkspaceRead, WorkspaceUpdate
from app.schemas.evidence import ClaimType
from app.schemas.claims import StructuredClaim
from app.schemas.mismatch import MismatchType, VerificationStatus


# ── Database-Independent Schema Validation Tests ───────────────────

def test_workspace_schema_validation():
    create = WorkspaceCreate(name="Test Workspace", description="Desc", settings_json={"key": "val"})
    assert create.name == "Test Workspace"
    assert create.settings_json == {"key": "val"}

    with pytest.raises(ValidationError):
        # Name is required
        WorkspaceCreate(description="Missing name")


def test_claim_and_mismatch_schemas():
    claim = StructuredClaim(
        entity="API Contract",
        normalized_entity="api_contract",
        claim_type=ClaimType.FACT,
        person="Priya",
        state="COMPLETED",
        verbatim_evidence="The API contract is finished",
        confidence=0.95,
    )
    assert claim.claim_type == ClaimType.FACT
    assert MismatchType.FALSE_BLOCKER == "FALSE_BLOCKER"
    assert VerificationStatus.SUPPORTED == "SUPPORTED"


# ── Workspace API Endpoints Integration Tests ───────────────────────

async def test_create_workspace(client: AsyncClient):
    payload = {"name": "Sprint 7 Team", "description": "Backend & Frontend sync"}
    res = await client.post("/api/workspaces/", json=payload)
    assert res.status_code == 201
    data = res.json()
    assert data["name"] == "Sprint 7 Team"
    assert data["description"] == "Backend & Frontend sync"
    assert "id" in data


async def test_create_workspace_invalid_input(client: AsyncClient):
    # Missing required 'name' field
    res = await client.post("/api/workspaces/", json={})
    assert res.status_code == 422


async def test_get_workspace(client: AsyncClient):
    create_res = await client.post("/api/workspaces/", json={"name": "Fetch Test"})
    ws_id = create_res.json()["id"]

    res = await client.get(f"/api/workspaces/{ws_id}")
    assert res.status_code == 200
    assert res.json()["name"] == "Fetch Test"


async def test_get_workspace_not_found(client: AsyncClient):
    fake_id = str(uuid.uuid4())
    res = await client.get(f"/api/workspaces/{fake_id}")
    assert res.status_code == 404
    assert res.json()["detail"] == "Workspace not found"


async def test_update_workspace(client: AsyncClient):
    create_res = await client.post("/api/workspaces/", json={"name": "Old Name"})
    ws_id = create_res.json()["id"]

    update_res = await client.put(f"/api/workspaces/{ws_id}", json={"name": "New Updated Name"})
    assert update_res.status_code == 200
    assert update_res.json()["name"] == "New Updated Name"


async def test_delete_workspace(client: AsyncClient):
    create_res = await client.post("/api/workspaces/", json={"name": "To Delete"})
    ws_id = create_res.json()["id"]

    del_res = await client.delete(f"/api/workspaces/{ws_id}")
    assert del_res.status_code == 204

    get_res = await client.get(f"/api/workspaces/{ws_id}")
    assert get_res.status_code == 404
