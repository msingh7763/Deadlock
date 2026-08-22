from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
import uuid
from pathlib import Path

from sqlalchemy.ext.asyncio import AsyncSession

from app.db import crud
from app.deps import get_db

router = APIRouter(prefix="/uploads", tags=["uploads"])

# Base directory for uploaded files (ensure it exists at startup)
BASE_UPLOAD_DIR = Path(__file__).resolve().parents[2] / "uploads"
BASE_UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

@router.get("/status")
async def uploads_status():
    return {"status": "Uploads router initialized"}

@router.post("/", response_model=dict, status_code=status.HTTP_201_CREATED)
async def upload_file(
    workspace_id: uuid.UUID,
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
):
    """Upload a multimodal file (audio, image, document, etc.) for a workspace.
    The file is stored on disk under the server's uploads directory and a record
    is created in the `uploads` table.
    """
    if not file.content_type:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Missing content_type")

    workspace_dir = BASE_UPLOAD_DIR / str(workspace_id)
    workspace_dir.mkdir(parents=True, exist_ok=True)

    destination_path = workspace_dir / file.filename
    try:
        with destination_path.open("wb") as out_file:
            while content := await file.read(1024 * 1024):
                out_file.write(content)
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))

    upload_record = await crud.create_upload(
        db,
        workspace_id=workspace_id,
        filename=file.filename,
        content_type=file.content_type,
        size=destination_path.stat().st_size,
        path=str(destination_path),
    )
    await db.commit()

    return {
        "upload_id": str(upload_record.id),
        "filename": upload_record.filename,
        "content_type": upload_record.content_type,
        "size": upload_record.size,
        "path": upload_record.path,
    }

@router.get("/workspace/{workspace_id}", response_model=list[dict])
async def list_uploads(workspace_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    """Return metadata for all uploads belonging to a workspace."""
    uploads = await crud.get_uploads_by_workspace(db, workspace_id)
    return [
        {
            "id": str(u.id),
            "filename": u.filename,
            "content_type": u.content_type,
            "size": u.size,
            "path": u.path,
            "created_at": u.created_at.isoformat(),
        }
        for u in uploads
    ]
