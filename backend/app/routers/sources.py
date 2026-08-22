"""Router for Evidence Source Ingestion (Phase 2)."""

import pathlib
import uuid
from uuid import UUID
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.db import crud
from app.deps import get_db
from app.providers.storage import StorageProvider, get_storage_provider
from app.schemas.source import SourceList, SourceRead, SourceStatus, SourceType, TextInput

router = APIRouter(tags=["sources"])

# Allowed extensions per source type
ALLOWED_EXTENSIONS = {
    ".mp3": (SourceType.AUDIO, "audio/mpeg"),
    ".wav": (SourceType.AUDIO, "audio/wav"),
    ".m4a": (SourceType.AUDIO, "audio/mp4"),
    ".webm": (SourceType.AUDIO, "audio/webm"),
    ".png": (SourceType.IMAGE, "image/png"),
    ".jpg": (SourceType.IMAGE, "image/jpeg"),
    ".jpeg": (SourceType.IMAGE, "image/jpeg"),
    ".webp": (SourceType.IMAGE, "image/webp"),
    ".pdf": (SourceType.DOCUMENT, "application/pdf"),
    ".txt": (SourceType.DOCUMENT, "text/plain"),
    ".docx": (SourceType.DOCUMENT, "application/vnd.openxmlformats-officedocument.wordprocessingml.document"),
}


def detect_file_type(filename: str, content: bytes) -> tuple[SourceType, str]:
    """Validate file extension and basic content signature."""
    ext = pathlib.Path(filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported file format '{ext}'. Allowed formats: mp3, wav, m4a, webm, png, jpg, jpeg, webp, pdf, txt, docx.",
        )

    source_type, mime = ALLOWED_EXTENSIONS[ext]

    # Inspect magic bytes for extra security verification
    if ext == ".png" and not content.startswith(b"\x89PNG\r\n\x1a\n"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Corrupted or invalid PNG file.")
    elif ext in (".jpg", ".jpeg") and not content.startswith(b"\xff\xd8\xff"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Corrupted or invalid JPEG file.")
    elif ext == ".pdf" and not content.startswith(b"%PDF"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Corrupted or invalid PDF file.")

    return source_type, mime


@router.post(
    "/workspaces/{workspace_id}/sources/upload",
    response_model=SourceRead,
    status_code=status.HTTP_201_CREATED,
)
async def upload_source_file(
    workspace_id: UUID,
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    storage: StorageProvider = Depends(get_storage_provider),
):
    """Upload audio, image, document evidence file to a workspace."""
    # Verify workspace exists
    workspace = await crud.get_workspace(db, workspace_id)
    if not workspace:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workspace not found")

    if not file.filename:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Filename required")

    content = await file.read()
    if len(content) == 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Empty file uploaded")

    if len(content) > settings.max_file_size_bytes:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File exceeds maximum allowed size of {settings.MAX_FILE_SIZE_MB}MB",
        )

    # Validate type and signature
    source_type, mime_type = detect_file_type(file.filename, content)

    # Save to storage provider
    storage_key = await storage.save(content, file.filename)

    # Create Source DB record
    source = await crud.create_source(
        session=db,
        workspace_id=workspace_id,
        source_type=source_type.value,
        original_filename=file.filename,
        storage_key=storage_key,
        mime_type=mime_type,
        size_bytes=len(content),
        status=SourceStatus.UPLOADED.value,
    )
    return source


@router.post(
    "/workspaces/{workspace_id}/sources/text",
    response_model=SourceRead,
    status_code=status.HTTP_201_CREATED,
)
async def submit_pasted_text(
    workspace_id: UUID,
    data: TextInput,
    db: AsyncSession = Depends(get_db),
    storage: StorageProvider = Depends(get_storage_provider),
):
    """Submit pasted text or note as evidence to a workspace."""
    workspace = await crud.get_workspace(db, workspace_id)
    if not workspace:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workspace not found")

    text_bytes = data.text.strip().encode("utf-8")
    if len(text_bytes) == 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Pasted text cannot be empty")

    filename = f"{data.title or 'Pasted Note'}.txt"
    storage_key = await storage.save(text_bytes, filename)

    source = await crud.create_source(
        session=db,
        workspace_id=workspace_id,
        source_type=SourceType.TEXT.value,
        original_filename=filename,
        storage_key=storage_key,
        mime_type="text/plain",
        size_bytes=len(text_bytes),
        raw_text=data.text,
        status=SourceStatus.UPLOADED.value,
    )
    return source


@router.get(
    "/workspaces/{workspace_id}/sources",
    response_model=SourceList,
)
async def list_workspace_sources(
    workspace_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    """List all ingested evidence sources for a workspace."""
    workspace = await crud.get_workspace(db, workspace_id)
    if not workspace:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workspace not found")

    sources = await crud.get_sources_by_workspace(db, workspace_id)
    return SourceList(sources=list(sources))


@router.get(
    "/sources/{source_id}",
    response_model=SourceRead,
)
async def get_source_details(
    source_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    """Get metadata for a single evidence source."""
    source = await crud.get_source(db, source_id)
    if not source:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Source not found")
    return source


@router.delete(
    "/sources/{source_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_source_endpoint(
    source_id: UUID,
    db: AsyncSession = Depends(get_db),
    storage: StorageProvider = Depends(get_storage_provider),
):
    """Delete an evidence source and its stored file."""
    source = await crud.get_source(db, source_id)
    if not source:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Source not found")

    # Delete underlying file from storage
    if source.storage_key:
        await storage.delete(source.storage_key)

    # Delete record from database
    await crud.delete_source(db, source_id)
    return None

from app.schemas.evidence import ExtractedEvidenceRead

@router.get("/{source_id}/evidence", response_model=list[ExtractedEvidenceRead])
async def get_source_evidence(
    source_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
):
    """Get all extracted evidence for a specific source."""
    source = await crud.get_source(db, source_id)
    if not source:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Source not found")
        
    return await crud.get_extracted_evidence_by_source(db, source_id)
