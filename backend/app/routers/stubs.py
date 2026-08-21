from fastapi import APIRouter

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

@interventions_router.get("/status")
async def interventions_status():
    return {"status": "Interventions router initialized"}

@review_router.get("/status")
async def review_status():
    return {"status": "Review router initialized"}

@evaluation_router.get("/status")
async def evaluation_status():
    return {"status": "Evaluation router initialized"}

@observability_router.get("/status")
async def observability_status():
    return {"status": "Observability router initialized"}
