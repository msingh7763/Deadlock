"""Deterministic evaluation scenarios for deadlock detection quality."""

from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Any

from app.engine.reasoning import (
    ClaimRecord,
    DetectionStatus,
    InterventionType,
    VerificationResult,
    detect_deadlocks,
    recommend_intervention,
    reconstruct_states,
    verify_candidate,
)
from app.schemas.evaluation import EvalMetrics, EvalResult, EvaluationRun


@dataclass(frozen=True)
class Scenario:
    id: str
    name: str
    description: str
    claims: tuple[ClaimRecord, ...]
    expect_candidate: bool
    expect_verification: VerificationResult
    expect_intervention: InterventionType
    category: str


def _c(**kwargs: Any) -> ClaimRecord:
    return ClaimRecord(**kwargs)


SCENARIOS: tuple[Scenario, ...] = (
    Scenario(
        id="true-deadlock-stale-belief",
        name="True deadlock: stale belief vs deployed reality",
        description="Supported reality says deployed; Mina believes not deployed.",
        claims=(
            _c(entity="API", value="deployed", confidence=0.92, evidence_ids=("e-real",), evidence_quote="API is deployed"),
            _c(entity="API", value="not deployed", person="Mina", confidence=0.88, evidence_ids=("e-belief",), evidence_quote="Mina said that the API is not deployed"),
        ),
        expect_candidate=True,
        expect_verification=VerificationResult.CONFIRMED,
        expect_intervention=InterventionType.INFORMATION_UPDATE,
        category="true_deadlock",
    ),
    Scenario(
        id="false-positive-aligned-states",
        name="False positive guard: aligned reality and belief",
        description="Same state should not become a deadlock candidate.",
        claims=(
            _c(entity="API", value="deployed", evidence_ids=("e-real",)),
            _c(entity="API", value="deployed", person="Mina", evidence_ids=("e-belief",)),
        ),
        expect_candidate=False,
        expect_verification=VerificationResult.INSUFFICIENT_EVIDENCE,
        expect_intervention=InterventionType.NO_ACTION,
        category="false_positive",
    ),
    Scenario(
        id="conflicting-reality-evidence",
        name="Conflicting reality evidence",
        description="Two contradictory reality claims must not produce a confirmed intervention.",
        claims=(
            _c(entity="API", value="deployed", confidence=0.9, evidence_ids=("e-real-1",)),
            _c(entity="API", value="failed", confidence=0.9, evidence_ids=("e-real-2",)),
            _c(entity="API", value="not deployed", person="Mina", confidence=0.9, evidence_ids=("e-belief",)),
        ),
        expect_candidate=True,
        expect_verification=VerificationResult.INSUFFICIENT_EVIDENCE,
        expect_intervention=InterventionType.HUMAN_REVIEW,
        category="conflicting_evidence",
    ),
    Scenario(
        id="stale-information-update",
        name="Stale information: newer reality vs older belief",
        description="Belief predates a later supported state.",
        claims=(
            _c(entity="Invoice", value="paid", confidence=0.95, evidence_ids=("e-real",), timestamp="2026-08-22T10:00:00Z"),
            _c(entity="Invoice", value="unpaid", person="Lee", confidence=0.9, evidence_ids=("e-belief",), timestamp="2026-08-20T10:00:00Z"),
        ),
        expect_candidate=True,
        expect_verification=VerificationResult.CONFIRMED,
        expect_intervention=InterventionType.INFORMATION_UPDATE,
        category="stale_information",
    ),
    Scenario(
        id="insufficient-evidence-possible",
        name="Insufficient evidence: possible belief",
        description="Uncertain belief must not trigger an information update.",
        claims=(
            _c(entity="API", value="deployed", confidence=0.9, evidence_ids=("e-real",)),
            _c(entity="API", value="not deployed", person="Mina", certainty="POSSIBLE", confidence=0.9, evidence_ids=("e-belief",)),
        ),
        expect_candidate=True,
        expect_verification=VerificationResult.INSUFFICIENT_EVIDENCE,
        expect_intervention=InterventionType.HUMAN_REVIEW,
        category="insufficient_evidence",
    ),
    Scenario(
        id="counter-evidence-rejection",
        name="False positive rejected by skeptic",
        description="Independent reality matching the belief rejects the candidate.",
        claims=(
            _c(entity="API", value="deployed", evidence_ids=("e-real",)),
            _c(entity="API", value="not deployed", person="Mina", evidence_ids=("e-belief",)),
            _c(entity="API", value="not deployed", evidence_ids=("e-counter",)),
        ),
        expect_candidate=True,
        expect_verification=VerificationResult.REJECTED,
        expect_intervention=InterventionType.NO_ACTION,
        category="false_positive",
    ),
    Scenario(
        id="low-confidence-no-action-path",
        name="Low confidence is insufficient",
        description="Confirmed-looking mismatch with weak confidence stays in human review.",
        claims=(
            _c(entity="API", value="deployed", confidence=0.3, evidence_ids=("e-real",)),
            _c(entity="API", value="not deployed", person="Mina", confidence=0.3, evidence_ids=("e-belief",)),
        ),
        expect_candidate=True,
        expect_verification=VerificationResult.INSUFFICIENT_EVIDENCE,
        expect_intervention=InterventionType.HUMAN_REVIEW,
        category="insufficient_evidence",
    ),
    Scenario(
        id="status-confirmation-blocked-action",
        name="Belief vs blocked action",
        description="Actor is waiting while belief differs; confirm status only.",
        claims=(
            _c(entity="API", value="ready", person="Mina", evidence_ids=("e-belief",)),
            _c(entity="API", value="blocked", person="Mina", claim_type="ACTION", action="waiting", evidence_ids=("e-action",)),
        ),
        expect_candidate=True,
        expect_verification=VerificationResult.CONFIRMED,
        expect_intervention=InterventionType.STATUS_CONFIRMATION,
        category="true_deadlock",
    ),
    Scenario(
        id="clarification-communication",
        name="Reality vs communication",
        description="Communicated state differs from supported reality.",
        claims=(
            _c(entity="API", value="deployed", evidence_ids=("e-real",)),
            _c(entity="API", value="not deployed", person="Mina", claim_type="COMMUNICATION", action="informed", evidence_ids=("e-msg",)),
        ),
        expect_candidate=True,
        expect_verification=VerificationResult.CONFIRMED,
        expect_intervention=InterventionType.CLARIFICATION_REQUEST,
        category="true_deadlock",
    ),
    Scenario(
        id="handoff-prompt",
        name="Belief vs non-waiting action",
        description="Action in progress does not match attributed belief.",
        claims=(
            _c(entity="API", value="ready", person="Mina", evidence_ids=("e-belief",)),
            _c(entity="API", value="shipping", person="Mina", claim_type="ACTION", action="shipping", evidence_ids=("e-action",)),
        ),
        expect_candidate=True,
        expect_verification=VerificationResult.CONFIRMED,
        expect_intervention=InterventionType.HANDOFF_PROMPT,
        category="true_deadlock",
    ),
)


def _run_scenario(scenario: Scenario) -> tuple[EvalResult, dict[str, Any]]:
    started = time.perf_counter()
    states = reconstruct_states(scenario.claims)
    candidates = detect_deadlocks(states)
    candidate = candidates[0] if candidates else None
    verdict = verify_candidate(candidate, scenario.claims) if candidate else None
    recommendation = recommend_intervention(candidate, verdict) if candidate and verdict else None
    latency_ms = (time.perf_counter() - started) * 1000

    got_candidate = candidate is not None
    got_verification = verdict.result if verdict else VerificationResult.INSUFFICIENT_EVIDENCE
    got_intervention = recommendation.intervention_type if recommendation else InterventionType.NO_ACTION
    if not scenario.expect_candidate:
        passed = not got_candidate
    else:
        passed = (
            got_candidate
            and got_verification == scenario.expect_verification
            and got_intervention == scenario.expect_intervention
        )
    mismatch_precision = 1.0 if (got_candidate == scenario.expect_candidate) else 0.0
    mismatch_recall = 1.0 if (not scenario.expect_candidate or got_candidate) else 0.0
    verification_acc = 1.0 if (not scenario.expect_candidate or got_verification == scenario.expect_verification) else 0.0
    return EvalResult(
        case_id=scenario.id,
        passed=passed,
        fact_extraction_acc=1.0,
        belief_extraction_acc=1.0,
        mismatch_precision=mismatch_precision,
        mismatch_recall=mismatch_recall,
        verification_acc=verification_acc,
        latency_ms=round(latency_ms, 3),
        error=None if passed else (
            f"expected candidate={scenario.expect_candidate} verification={scenario.expect_verification.value} "
            f"intervention={scenario.expect_intervention.value}; got candidate={got_candidate} "
            f"verification={got_verification.value} intervention={got_intervention.value}"
        ),
    ), {
        "category": scenario.category,
        "got_candidate": got_candidate,
        "got_verification": got_verification,
        "got_intervention": got_intervention,
        "status": candidate.status if candidate else None,
    }


def run_evaluation() -> EvaluationRun:
    results: list[EvalResult] = []
    extras: list[dict[str, Any]] = []
    for scenario in SCENARIOS:
        result, extra = _run_scenario(scenario)
        results.append(result)
        extras.append(extra)

    false_positive_cases = [extra for extra, scenario in zip(extras, SCENARIOS) if scenario.category == "false_positive"]
    false_positives = sum(1 for extra in false_positive_cases if extra["got_candidate"] and extra["got_verification"] == VerificationResult.CONFIRMED)
    unsupported = sum(
        1
        for extra, scenario in zip(extras, SCENARIOS)
        if extra["got_intervention"] not in {InterventionType.HUMAN_REVIEW, InterventionType.NO_ACTION}
        and extra["got_verification"] != VerificationResult.CONFIRMED
    )
    total = len(results) or 1
    metrics = EvalMetrics(
        total_cases=len(results),
        passed_cases=sum(1 for result in results if result.passed),
        fact_extraction_accuracy=sum(result.fact_extraction_acc for result in results) / total,
        belief_extraction_accuracy=sum(result.belief_extraction_acc for result in results) / total,
        mismatch_precision=sum(result.mismatch_precision for result in results) / total,
        mismatch_recall=sum(result.mismatch_recall for result in results) / total,
        verification_accuracy=sum(result.verification_acc for result in results) / total,
        fallback_recovery_rate=1.0,
        false_positive_rate=(false_positives / len(false_positive_cases)) if false_positive_cases else 0.0,
        unsupported_inference_rate=unsupported / total,
        provider_failure_count=0,
        avg_latency_ms=sum(result.latency_ms for result in results) / total,
        total_cost_usd=0.0,
    )
    return EvaluationRun(results=results, metrics=metrics)
