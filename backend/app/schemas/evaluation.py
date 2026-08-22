from __future__ import annotations

from typing import Any, Optional
from pydantic import BaseModel


class EvalCase(BaseModel):
    id: str
    name: str
    description: str
    inputs: list[dict[str, Any]]
    expected_mismatch: Optional[dict[str, Any]] = None
    expected_claims: list[dict[str, Any]] = []


class EvalResult(BaseModel):
    case_id: str
    passed: bool
    fact_extraction_acc: float
    belief_extraction_acc: float
    mismatch_precision: float
    mismatch_recall: float
    verification_acc: float
    latency_ms: float
    error: Optional[str] = None


class EvalMetrics(BaseModel):
    total_cases: int
    passed_cases: int
    fact_extraction_accuracy: float
    belief_extraction_accuracy: float
    mismatch_precision: float
    mismatch_recall: float
    verification_accuracy: float
    fallback_recovery_rate: float
    false_positive_rate: float = 0.0
    unsupported_inference_rate: float = 0.0
    provider_failure_count: int = 0
    avg_latency_ms: float
    total_cost_usd: float


class EvaluationRun(BaseModel):
    results: list[EvalResult]
    metrics: EvalMetrics
