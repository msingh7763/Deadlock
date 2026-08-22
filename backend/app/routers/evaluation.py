from fastapi import APIRouter

from app.evaluation.harness import run_evaluation
from app.schemas.evaluation import EvaluationRun

router = APIRouter(prefix="/evaluation", tags=["evaluation"])


@router.get("/status")
async def evaluation_status():
    return {"status": "Evaluation router initialized"}


@router.post("/run", response_model=EvaluationRun)
async def run_eval() -> EvaluationRun:
    return run_evaluation()


@router.get("/metrics")
async def evaluation_metrics():
    return run_evaluation().metrics
