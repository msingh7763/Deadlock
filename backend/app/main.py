"""DEADLOCK FastAPI Application Entrypoint."""

import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.db.engine import engine
from app.routers import (
    evaluation_router,
    evidence_router,
    graphs_router,
    interventions_router,
    jobs_router,
    mismatches_router,
    observability_router,
    review_router,
    sources_router,
    uploads_router,
    workspaces_router,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup and shutdown lifecycle handler."""
    # Ensure upload directory exists
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    yield
    # Clean up engine connection pool on shutdown
    await engine.dispose()


app = FastAPI(
    title="DEADLOCK API",
    description="Multimodal Coordination-State Intelligence Backend",
    version="0.1.0",
    lifespan=lifespan,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers under /api prefix
api_prefix = "/api"
app.include_router(workspaces_router, prefix=api_prefix)
app.include_router(sources_router, prefix=api_prefix)
app.include_router(uploads_router, prefix=api_prefix)
app.include_router(jobs_router, prefix=api_prefix)
app.include_router(evidence_router, prefix=api_prefix)
app.include_router(graphs_router, prefix=api_prefix)
app.include_router(mismatches_router, prefix=api_prefix)
app.include_router(interventions_router, prefix=api_prefix)
app.include_router(review_router, prefix=api_prefix)
app.include_router(evaluation_router, prefix=api_prefix)
app.include_router(observability_router, prefix=api_prefix)


@app.get("/api/health", tags=["health"])
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "DEADLOCK API",
        "version": "0.1.0",
        "environment": settings.ENVIRONMENT,
    }
