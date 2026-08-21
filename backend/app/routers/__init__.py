from app.routers.workspaces import router as workspaces_router
from app.routers.uploads import router as uploads_router
from app.routers.sources import router as sources_router
from app.routers.jobs import router as jobs_router
from app.routers.stubs import (
    evidence_router,
    graphs_router,
    mismatches_router,
    interventions_router,
    review_router,
    evaluation_router,
    observability_router,
)

__all__ = [
    "workspaces_router",
    "uploads_router",
    "sources_router",
    "jobs_router",
    "evidence_router",
    "graphs_router",
    "mismatches_router",
    "interventions_router",
    "review_router",
    "evaluation_router",
    "observability_router",
]
