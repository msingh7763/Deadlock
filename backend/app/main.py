"""DEADLOCK FastAPI Application Entrypoint."""

import os
import asyncio
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.db.engine import engine
from app.deps import get_db
from app.jobs.queue import job_queue
from app.jobs.worker import run_worker
from app.routers import (
    evaluation_router,
    evidence_router,
    claims_router,
    graphs_router,
    interventions_router,
    jobs_router,
    mismatches_router,
    observability_router,
    pipeline_router,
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
    worker_task = asyncio.create_task(run_worker())
    yield
    worker_task.cancel()
    await asyncio.gather(worker_task, return_exceptions=True)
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
app.include_router(claims_router, prefix=api_prefix)
app.include_router(graphs_router, prefix=api_prefix)
app.include_router(mismatches_router, prefix=api_prefix)
app.include_router(interventions_router, prefix=api_prefix)
app.include_router(review_router, prefix=api_prefix)
app.include_router(pipeline_router, prefix=api_prefix)
app.include_router(evaluation_router, prefix=api_prefix)
app.include_router(observability_router, prefix=api_prefix)


@app.get("/api/health", tags=["health"])
async def health_check(db: AsyncSession = Depends(get_db)):
    """Health check covering API, database, and Redis."""
    checks: dict[str, str] = {"api": "ok", "database": "error", "redis": "error"}
    try:
        await db.execute(text("SELECT 1"))
        checks["database"] = "ok"
    except Exception as err:
        checks["database"] = type(err).__name__
    try:
        redis = await job_queue.get_redis()
        checks["redis"] = "ok" if redis is not None else "unavailable"
    except Exception as err:
        checks["redis"] = type(err).__name__
    healthy = checks["api"] == "ok" and checks["database"] == "ok"
    return {
        "status": "healthy" if healthy and checks["redis"] == "ok" else ("degraded" if healthy else "unhealthy"),
        "service": "DEADLOCK API",
        "version": "0.1.0",
        "environment": settings.ENVIRONMENT,
        "cors_origins": settings.cors_origin_list,
        "checks": checks,
    }
