from fastapi import APIRouter
import uuid
from typing import Sequence
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import crud
from app.deps import get_db
from app.schemas.mismatch import MismatchRead, InterventionRead

jobs_router = APIRouter(prefix="/jobs", tags=["jobs"])
evidence_router = APIRouter(prefix="/evidence", tags=["evidence"])
graphs_router = APIRouter(prefix="/graphs", tags=["graphs"])
mismatches_router = APIRouter(prefix="/mismatches", tags=["mismatches"])
interventions_router = APIRouter(prefix="/interventions", tags=["interventions"])
review_router = APIRouter(prefix="/review", tags=["review"])
evaluation_router = APIRouter(prefix="/evaluation", tags=["evaluation"])
observability_router = APIRouter(prefix="/observability", tags=["observability"])

@jobs_router.get("/status")
async def jobs_status():
    return {"status": "Jobs router initialized"}

@evidence_router.get("/status")
async def evidence_status():
    return {"status": "Evidence router initialized"}

@graphs_router.get("/status")
async def graphs_status():
    return {"status": "Graphs router initialized"}

@mismatches_router.get("/status")
async def mismatches_status():
    return {"status": "Mismatches router initialized"}

@mismatches_router.get("/workspaces/{workspace_id}", response_model=list[MismatchRead])
async def list_workspace_mismatches(workspace_id: uuid.UUID, db: AsyncSession = Depends(get_db)) -> Sequence[MismatchRead]:
    return await crud.get_mismatches_by_workspace(db, workspace_id)

@interventions_router.get("/status")
async def interventions_status():
    return {"status": "Interventions router initialized"}

@interventions_router.get("/workspaces/{workspace_id}", response_model=list[InterventionRead])
async def list_workspace_interventions(workspace_id: uuid.UUID, db: AsyncSession = Depends(get_db)) -> Sequence[InterventionRead]:
    return await crud.get_interventions_by_workspace(db, workspace_id)

@review_router.get("/status")
async def review_status():
    return {"status": "Review router initialized"}

@evaluation_router.get("/status")
async def evaluation_status():
    return {"status": "Evaluation router initialized"}

@observability_router.get("/status")
async def observability_status():
    return {"status": "Observability router initialized"}
