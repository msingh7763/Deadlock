from app.routers.workspaces import router as workspaces_router
from app.routers.uploads import router as uploads_router
from app.routers.sources import router as sources_router
from app.routers.jobs import router as jobs_router
from app.routers.evidence import router as evidence_router
from app.routers.claims import router as claims_router
from app.routers.pipeline import (
    router_graphs as graphs_router,
    router_mismatches as mismatches_router,
    router_interventions as interventions_router,
    router_review as review_router,
    router_pipeline as pipeline_router,
)
from app.routers.evaluation import router as evaluation_router
from app.routers.observability import router as observability_router

__all__ = [
    "workspaces_router",
    "uploads_router",
    "sources_router",
    "jobs_router",
    "evidence_router",
    "claims_router",
    "graphs_router",
    "mismatches_router",
    "interventions_router",
    "review_router",
    "pipeline_router",
    "evaluation_router",
    "observability_router",
]
