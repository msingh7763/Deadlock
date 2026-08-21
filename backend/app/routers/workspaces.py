from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import crud
from app.deps import get_db
from app.schemas.workspace import WorkspaceCreate, WorkspaceList, WorkspaceRead, WorkspaceUpdate

router = APIRouter(prefix="/workspaces", tags=["workspaces"])


@router.post("/", response_model=WorkspaceRead, status_code=status.HTTP_201_CREATED)
async def create_workspace(
    data: WorkspaceCreate, db: AsyncSession = Depends(get_db)
):
    """Create a new workspace."""
    ws = await crud.create_workspace(
        db, name=data.name, description=data.description, settings_json=data.settings_json
    )
    return ws


@router.get("/", response_model=WorkspaceList)
async def list_workspaces(db: AsyncSession = Depends(get_db)):
    """List all workspaces."""
    workspaces = await crud.list_workspaces(db)
    return WorkspaceList(workspaces=list(workspaces))


@router.get("/{workspace_id}", response_model=WorkspaceRead)
async def get_workspace(
    workspace_id: UUID, db: AsyncSession = Depends(get_db)
):
    """Get workspace details by ID."""
    ws = await crud.get_workspace(db, workspace_id)
    if not ws:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Workspace not found"
        )
    return ws


@router.put("/{workspace_id}", response_model=WorkspaceRead)
async def update_workspace(
    workspace_id: UUID, data: WorkspaceUpdate, db: AsyncSession = Depends(get_db)
):
    """Update workspace details."""
    ws = await crud.update_workspace(
        db,
        workspace_id=workspace_id,
        name=data.name,
        description=data.description,
        settings_json=data.settings_json,
    )
    if not ws:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Workspace not found"
        )
    return ws


@router.delete("/{workspace_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_workspace(
    workspace_id: UUID, db: AsyncSession = Depends(get_db)
):
    """Delete a workspace."""
    success = await crud.delete_workspace(db, workspace_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Workspace not found"
        )
    return None
