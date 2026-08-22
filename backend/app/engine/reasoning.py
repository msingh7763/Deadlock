"""Deterministic, provenance-preserving reasoning over extracted claims."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Iterable


class StateKind(str, Enum):
    REALITY = "REALITY"
    BELIEF = "BELIEF"
    ACTION = "ACTION"
    COMMUNICATION = "COMMUNICATION"


class DetectionStatus(str, Enum):
    DEADLOCK_CANDIDATE = "DEADLOCK_CANDIDATE"
    NOT_CONFIRMED = "NOT_CONFIRMED"
    INSUFFICIENT_EVIDENCE = "INSUFFICIENT_EVIDENCE"


class VerificationResult(str, Enum):
    CONFIRMED = "CONFIRMED"
    REJECTED = "REJECTED"
    INSUFFICIENT_EVIDENCE = "INSUFFICIENT_EVIDENCE"


class InterventionType(str, Enum):
    INFORMATION_UPDATE = "INFORMATION_UPDATE"
    STATUS_CONFIRMATION = "STATUS_CONFIRMATION"
    CLARIFICATION_REQUEST = "CLARIFICATION_REQUEST"
    HANDOFF_PROMPT = "HANDOFF_PROMPT"
    HUMAN_REVIEW = "HUMAN_REVIEW"
    NO_ACTION = "NO_ACTION"


@dataclass(frozen=True)
class ClaimRecord:
    """The small claim surface needed by the reasoning pass.

    This deliberately mirrors persisted claims without requiring a database model.
    """

    entity: str
    value: str
    claim_type: str = "STATUS"
    person: str | None = None
    polarity: str = "POSITIVE"
    certainty: str = "ASSERTED"
    confidence: float = 1.0
    evidence_ids: tuple[str, ...] = ()
    evidence_quote: str = ""
    timestamp: Any = None
    qualifiers: dict[str, Any] = field(default_factory=dict)
    action: str | None = None
    attribution: dict[str, Any] | None = None

    @property
    def normalized_value(self) -> tuple[str, str]:
        return (self.value.strip().lower(), self.polarity.upper())

    @property
    def state_kind(self) -> StateKind:
        if self.claim_type.upper() == "COMMUNICATION":
            return StateKind.COMMUNICATION
        if self.action or self.claim_type.upper() in {"ACTION", "COMMITMENT"}:
            return StateKind.ACTION
        if self.person or self.attribution or self.qualifiers.get("attributed_actor"):
            return StateKind.BELIEF
        return StateKind.REALITY


@dataclass(frozen=True)
class StateAssertion:
    entity: str
    state: str
    kind: StateKind
    person: str | None
    confidence: float
    evidence_ids: tuple[str, ...]
    evidence_quotes: tuple[str, ...]
    timestamp: Any = None


@dataclass(frozen=True)
class StateReconstruction:
    reality: tuple[StateAssertion, ...]
    beliefs: tuple[StateAssertion, ...]
    actions: tuple[StateAssertion, ...]
    communications: tuple[StateAssertion, ...]
    conflicts: tuple[str, ...] = ()
    uncertainties: tuple[str, ...] = ()


@dataclass(frozen=True)
class DeadlockCandidate:
    entity: str
    person: str | None
    mismatch: str
    status: DetectionStatus
    reality: StateAssertion | None
    belief: StateAssertion | None
    action: StateAssertion | None
    evidence_ids: tuple[str, ...]
    reasoning: str


@dataclass(frozen=True)
class SkepticVerdict:
    result: VerificationResult
    confidence: float
    reasoning: str
    evidence_reviewed: tuple[str, ...]


@dataclass(frozen=True)
class InterventionRecommendation:
    intervention_type: InterventionType
    target_person: str | None
    information_needed: str | None
    confidence: float
    reasoning: str


def _assertion(claim: ClaimRecord) -> StateAssertion:
    state = claim.value if claim.polarity.upper() == "POSITIVE" else f"not {claim.value}"
    return StateAssertion(
        entity=claim.entity,
        state=state,
        kind=claim.state_kind,
        person=claim.person,
        confidence=max(0.0, min(1.0, claim.confidence)),
        evidence_ids=claim.evidence_ids,
        evidence_quotes=(claim.evidence_quote,) if claim.evidence_quote else (),
        timestamp=claim.timestamp or claim.qualifiers.get("timestamp"),
    )


def reconstruct_states(claims: Iterable[ClaimRecord]) -> StateReconstruction:
    """Partition claims before comparing them; attribution never becomes reality."""
    grouped: dict[tuple[StateKind, str, str | None], list[ClaimRecord]] = {}
    for claim in claims:
        grouped.setdefault((claim.state_kind, claim.entity.strip().lower(), claim.person), []).append(claim)

    snapshots: dict[StateKind, list[StateAssertion]] = {kind: [] for kind in StateKind}
    conflicts: list[str] = []
    uncertainties: list[str] = []
    for (kind, _, _), group in grouped.items():
        values = {claim.normalized_value for claim in group}
        best = max(group, key=lambda claim: (claim.confidence, claim.certainty == "ASSERTED"))
        if len(values) > 1:
            conflicts.append(f"Conflicting {kind.value.lower()} claims for {best.entity}")
        if best.certainty.upper() in {"POSSIBLE", "LIKELY", "UNCERTAIN"}:
            uncertainties.append(f"Uncertain {kind.value.lower()} claim for {best.entity}")
        evidence_ids = tuple(dict.fromkeys(evidence_id for claim in group for evidence_id in claim.evidence_ids))
        quotes = tuple(dict.fromkeys(claim.evidence_quote for claim in group if claim.evidence_quote))
        snapshots[kind].append(StateAssertion(
            entity=best.entity,
            state=best.value if best.polarity.upper() == "POSITIVE" else f"not {best.value}",
            kind=kind,
            person=best.person,
            confidence=best.confidence,
            evidence_ids=evidence_ids,
            evidence_quotes=quotes,
            timestamp=best.timestamp or best.qualifiers.get("timestamp"),
        ))

    return StateReconstruction(
        reality=tuple(snapshots[StateKind.REALITY]),
        beliefs=tuple(snapshots[StateKind.BELIEF]),
        actions=tuple(snapshots[StateKind.ACTION]),
        communications=tuple(snapshots[StateKind.COMMUNICATION]),
        conflicts=tuple(conflicts),
        uncertainties=tuple(uncertainties),
    )


def detect_deadlocks(states: StateReconstruction) -> tuple[DeadlockCandidate, ...]:
    """Apply deterministic mismatch rules without claiming causality or blame."""
    candidates: list[DeadlockCandidate] = []
    reality_by_entity = {item.entity.lower(): item for item in states.reality}
    for belief in states.beliefs:
        reality = reality_by_entity.get(belief.entity.lower())
        if reality is None:
            continue
        if reality.state.lower() == belief.state.lower():
            continue
        evidence_ids = tuple(dict.fromkeys(reality.evidence_ids + belief.evidence_ids))
        status = DetectionStatus.INSUFFICIENT_EVIDENCE if states.conflicts or states.uncertainties else DetectionStatus.DEADLOCK_CANDIDATE
        candidates.append(DeadlockCandidate(
            entity=reality.entity,
            person=belief.person,
            mismatch="REALITY_VS_BELIEF",
            status=status,
            reality=reality,
            belief=belief,
            action=None,
            evidence_ids=evidence_ids,
            reasoning="Supported reality and attributed belief describe different states; intent and causality are unknown.",
        ))
    for communication in states.communications:
        reality = reality_by_entity.get(communication.entity.lower())
        if reality is None or reality.state.lower() == communication.state.lower():
            continue
        evidence_ids = tuple(dict.fromkeys(reality.evidence_ids + communication.evidence_ids))
        status = DetectionStatus.INSUFFICIENT_EVIDENCE if states.conflicts or states.uncertainties else DetectionStatus.DEADLOCK_CANDIDATE
        candidates.append(DeadlockCandidate(
            entity=reality.entity,
            person=communication.person,
            mismatch="REALITY_VS_COMMUNICATION",
            status=status,
            reality=reality,
            belief=None,
            action=communication,
            evidence_ids=evidence_ids,
            reasoning="Supported reality and communication describe different states; intent and causality are unknown.",
        ))
    actions_by_person = {(item.entity.lower(), item.person): item for item in states.actions}
    for belief in states.beliefs:
        action = actions_by_person.get((belief.entity.lower(), belief.person))
        if action is None or action.state.lower() == belief.state.lower():
            continue
        evidence_ids = tuple(dict.fromkeys(belief.evidence_ids + action.evidence_ids))
        status = DetectionStatus.INSUFFICIENT_EVIDENCE if states.conflicts or states.uncertainties else DetectionStatus.DEADLOCK_CANDIDATE
        candidates.append(DeadlockCandidate(
            entity=belief.entity,
            person=belief.person,
            mismatch="BELIEF_VS_ACTION",
            status=status,
            reality=None,
            belief=belief,
            action=action,
            evidence_ids=evidence_ids,
            reasoning="Attributed belief and observed action differ; intent and causality are unknown.",
        ))
    return tuple(candidates)


def verify_candidate(candidate: DeadlockCandidate, claims: Iterable[ClaimRecord]) -> SkepticVerdict:
    """Independently look for counter-evidence rather than reusing detector output."""
    relevant = [claim for claim in claims if claim.entity.lower() == candidate.entity.lower()]
    reviewed = tuple(dict.fromkeys(evidence_id for claim in relevant for evidence_id in claim.evidence_ids))
    if not relevant or (candidate.reality is None and candidate.belief is None):
        return SkepticVerdict(VerificationResult.INSUFFICIENT_EVIDENCE, 0.0, "No independently reviewable evidence.", reviewed)
    compared_state = candidate.belief.state if candidate.belief else candidate.action.state if candidate.action else None
    contradictory = [
        claim for claim in relevant
        if compared_state
        and claim.state_kind == StateKind.REALITY
        and (claim.value if claim.polarity.upper() == "POSITIVE" else f"not {claim.value}").lower()
        == compared_state.lower()
    ]
    if contradictory:
        return SkepticVerdict(VerificationResult.REJECTED, max(claim.confidence for claim in contradictory), "Counter-evidence supports the attributed state as reality.", reviewed)
    assertions = [assertion for assertion in (candidate.reality, candidate.belief, candidate.action) if assertion is not None]
    confidence = min(assertion.confidence for assertion in assertions)
    if confidence < 0.5 or candidate.status == DetectionStatus.INSUFFICIENT_EVIDENCE:
        return SkepticVerdict(VerificationResult.INSUFFICIENT_EVIDENCE, confidence, "Evidence is too weak or conflicted to verify the candidate.", reviewed)
    return SkepticVerdict(VerificationResult.CONFIRMED, confidence, "Independent review found no counter-evidence to the state mismatch.", reviewed)


def recommend_intervention(candidate: DeadlockCandidate, verdict: SkepticVerdict) -> InterventionRecommendation:
    """Recommend the smallest evidence-grounded action. Weak evidence never yields advice."""
    if verdict.result == VerificationResult.REJECTED:
        return InterventionRecommendation(
            InterventionType.NO_ACTION,
            None,
            None,
            verdict.confidence,
            "Counter-evidence rejected the candidate; take no coordination action.",
        )
    weak = (
        verdict.result == VerificationResult.INSUFFICIENT_EVIDENCE
        or candidate.status == DetectionStatus.INSUFFICIENT_EVIDENCE
        or verdict.confidence < 0.5
    )
    if weak:
        return InterventionRecommendation(
            InterventionType.HUMAN_REVIEW,
            candidate.person,
            None,
            verdict.confidence,
            "Evidence is weak, conflicted, or unverified; human review is required before any action.",
        )
    if candidate.mismatch == "REALITY_VS_BELIEF" and candidate.reality is not None:
        return InterventionRecommendation(
            InterventionType.INFORMATION_UPDATE,
            candidate.person,
            f"Tell {candidate.person or 'the attributed actor'} only this supported fact: {candidate.entity} is {candidate.reality.state}.",
            verdict.confidence,
            "Smallest action: share the current evidence-backed state. Do not assign blame or infer intent.",
        )
    if candidate.mismatch == "REALITY_VS_COMMUNICATION" and candidate.reality is not None and candidate.action is not None:
        return InterventionRecommendation(
            InterventionType.CLARIFICATION_REQUEST,
            candidate.person,
            f"Ask {candidate.person or 'the communicator'} to confirm whether the message about {candidate.entity} should state {candidate.reality.state} rather than {candidate.action.state}.",
            verdict.confidence,
            "Smallest action: request confirmation of the communicated state against supported reality.",
        )
    if candidate.mismatch == "BELIEF_VS_ACTION" and candidate.belief is not None and candidate.action is not None:
        action_text = candidate.action.state.lower()
        if any(token in action_text for token in ("wait", "blocked", "pending", "hold", "stuck")):
            return InterventionRecommendation(
                InterventionType.STATUS_CONFIRMATION,
                candidate.person,
                f"Ask {candidate.person or 'the actor'} to confirm the status of {candidate.entity}: action is {candidate.action.state} while attributed belief is {candidate.belief.state}.",
                verdict.confidence,
                "Smallest action: confirm current status; do not prescribe a process change.",
            )
        return InterventionRecommendation(
            InterventionType.HANDOFF_PROMPT,
            candidate.person,
            f"Prompt a handoff of the current status of {candidate.entity} ({candidate.belief.state}) to whoever owns the action '{candidate.action.state}'.",
            verdict.confidence,
            "Smallest action: hand off the supported status only; do not infer ownership disputes.",
        )
    return InterventionRecommendation(
        InterventionType.HUMAN_REVIEW,
        candidate.person,
        None,
        verdict.confidence,
        "No smallest grounded action could be formed from the verified mismatch.",
    )