"""Unit and integration tests for Evidence Source Ingestion (Phase 2)."""

import io
import uuid
import pytest
from httpx import AsyncClient

from app.config import settings
from app.providers.storage import LocalStorageProvider


# ── Storage Provider Unit Tests ─────────────────────────────────────

async def test_local_storage_provider_save_and_delete(tmp_path):
    storage = LocalStorageProvider(base_dir=str(tmp_path))
    content = b"Hello DEADLOCK multimodal storage"
    
    storage_key = await storage.save(content, "sample.txt")
    assert await storage.exists(storage_key)
    
    url = await storage.get_url(storage_key)
    assert storage_key in url

    deleted = await storage.delete(storage_key)
    assert deleted is True
    assert not await storage.exists(storage_key)


async def test_local_storage_path_traversal_prevention(tmp_path):
    storage = LocalStorageProvider(base_dir=str(tmp_path))
    with pytest.raises(ValueError, match="Path traversal detected"):
        storage._get_path("../../../etc/passwd")


# ── API Source Ingestion Integration Tests ─────────────────────────

async def test_submit_pasted_text_valid(client: AsyncClient):
    # 1. Create workspace
    ws_res = await client.post("/api/workspaces/", json={"name": "Source Ingestion WS"})
    ws_id = ws_res.json()["id"]

    # 2. Submit text
    res = await client.post(
        f"/api/workspaces/{ws_id}/sources/text",
        json={"text": "Rahul believes API contract is pending", "title": "Slack Msg"},
    )
    assert res.status_code == 201
    data = res.json()
    assert data["source_type"] == "TEXT"
    assert data["original_filename"] == "Slack Msg.txt"
    assert data["raw_text"] == "Rahul believes API contract is pending"
    assert data["status"] == "UPLOADED"
    assert "storage_key" in data


async def test_submit_pasted_text_empty_rejection(client: AsyncClient):
    ws_res = await client.post("/api/workspaces/", json={"name": "Text Reject WS"})
    ws_id = ws_res.json()["id"]

    res = await client.post(
        f"/api/workspaces/{ws_id}/sources/text",
        json={"text": "   "},
    )
    assert res.status_code == 422 or res.status_code == 400


async def test_upload_valid_image(client: AsyncClient):
    ws_res = await client.post("/api/workspaces/", json={"name": "Image Upload WS"})
    ws_id = ws_res.json()["id"]

    # Valid PNG header magic bytes
    png_bytes = b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR"
    files = {"file": ("screenshot.png", io.BytesIO(png_bytes), "image/png")}

    res = await client.post(f"/api/workspaces/{ws_id}/sources/upload", files=files)
    assert res.status_code == 201
    data = res.json()
    assert data["source_type"] == "IMAGE"
    assert data["original_filename"] == "screenshot.png"
    assert data["status"] == "UPLOADED"


async def test_upload_unsupported_file_extension(client: AsyncClient):
    ws_res = await client.post("/api/workspaces/", json={"name": "Unsupported WS"})
    ws_id = ws_res.json()["id"]

    files = {"file": ("malicious.exe", io.BytesIO(b"MZ123"), "application/octet-stream")}
    res = await client.post(f"/api/workspaces/{ws_id}/sources/upload", files=files)
    assert res.status_code == 400
    assert "Unsupported file format" in res.json()["detail"]


async def test_upload_oversized_file_rejection(client: AsyncClient, monkeypatch):
    ws_res = await client.post("/api/workspaces/", json={"name": "Oversized WS"})
    ws_id = ws_res.json()["id"]

    # Temporarily set max size to 10 bytes for test
    monkeypatch.setattr(settings, "MAX_FILE_SIZE_MB", 0.00001)

    big_content = b"A" * 1000
    files = {"file": ("big.txt", io.BytesIO(big_content), "text/plain")}
    res = await client.post(f"/api/workspaces/{ws_id}/sources/upload", files=files)
    assert res.status_code == 400
    assert "exceeds maximum allowed size" in res.json()["detail"]


async def test_upload_missing_workspace(client: AsyncClient):
    fake_id = str(uuid.uuid4())
    txt_bytes = b"Hello world"
    files = {"file": ("note.txt", io.BytesIO(txt_bytes), "text/plain")}

    res = await client.post(f"/api/workspaces/{fake_id}/sources/upload", files=files)
    assert res.status_code == 404
    assert res.json()["detail"] == "Workspace not found"


async def test_list_and_delete_sources(client: AsyncClient):
    ws_res = await client.post("/api/workspaces/", json={"name": "List WS"})
    ws_id = ws_res.json()["id"]

    # Submit 2 text notes
    t1 = await client.post(f"/api/workspaces/{ws_id}/sources/text", json={"text": "Note 1"})
    t2 = await client.post(f"/api/workspaces/{ws_id}/sources/text", json={"text": "Note 2"})

    # List sources
    list_res = await client.get(f"/api/workspaces/{ws_id}/sources")
    assert list_res.status_code == 200
    sources = list_res.json()["sources"]
    assert len(sources) == 2

    # Get single source details
    source_id = t1.json()["id"]
    get_res = await client.get(f"/api/sources/{source_id}")
    assert get_res.status_code == 200
    assert get_res.json()["id"] == source_id

    # Delete source
    del_res = await client.delete(f"/api/sources/{source_id}")
    assert del_res.status_code == 204

    # Verify deleted from list
    list_res_after = await client.get(f"/api/workspaces/{ws_id}/sources")
    sources_after = list_res_after.json()["sources"]
    assert len(sources_after) == 1
    assert sources_after[0]["id"] == t2.json()["id"]
