from app.engine.reasoning import (
    ClaimRecord,
    DetectionStatus,
    InterventionType,
    StateKind,
    VerificationResult,
    detect_deadlocks,
    reconstruct_states,
    recommend_intervention,
    verify_candidate,
)


def test_reconstruction_keeps_attributed_belief_separate_from_reality():
    states = reconstruct_states([
        ClaimRecord("API", "deployed", evidence_ids=("reality-1",)),
        ClaimRecord("API", "not deployed", person="Mina", evidence_ids=("belief-1",)),
        ClaimRecord("API", "deployed", claim_type="COMMUNICATION", action="informed", evidence_ids=("message-1",)),
    ])

    assert states.reality[0].kind is StateKind.REALITY
    assert states.beliefs[0].kind is StateKind.BELIEF
    assert states.communications[0].kind is StateKind.COMMUNICATION
    assert states.reality[0].state == "deployed"
    assert states.beliefs[0].state == "not deployed"


def test_uncertain_mismatch_cannot_be_confirmed_or_trigger_update():
    claims = [
        ClaimRecord("API", "deployed", confidence=0.9, evidence_ids=("r1",)),
        ClaimRecord("API", "not deployed", person="Mina", certainty="POSSIBLE", confidence=0.9, evidence_ids=("b1",)),
    ]
    states = reconstruct_states(claims)
    candidate = detect_deadlocks(states)[0]

    assert candidate.status is DetectionStatus.INSUFFICIENT_EVIDENCE
    verdict = verify_candidate(candidate, claims)
    recommendation = recommend_intervention(candidate, verdict)
    assert verdict.result is VerificationResult.INSUFFICIENT_EVIDENCE
    assert recommendation.intervention_type is InterventionType.HUMAN_REVIEW


def test_skeptic_counter_evidence_rejects_candidate_without_action():
    claims = [
        ClaimRecord("API", "deployed", evidence_ids=("r1",)),
        ClaimRecord("API", "not deployed", person="Mina", evidence_ids=("b1",)),
        ClaimRecord("API", "not deployed", evidence_ids=("counter-1",)),
    ]
    states = reconstruct_states(claims)
    candidate = detect_deadlocks(states)[0]
    verdict = verify_candidate(candidate, claims)

    assert verdict.result is VerificationResult.REJECTED
    assert recommend_intervention(candidate, verdict).intervention_type is InterventionType.NO_ACTION


def test_belief_action_candidate_can_be_verified_without_reality():
    claims = [
        ClaimRecord("API", "ready", person="Mina", evidence_ids=("belief-1",)),
        ClaimRecord("API", "blocked", person="Mina", claim_type="ACTION", action="waiting", evidence_ids=("action-1",)),
    ]
    states = reconstruct_states(claims)
    candidate = detect_deadlocks(states)[0]

    verdict = verify_candidate(candidate, claims)

    assert candidate.mismatch == "BELIEF_VS_ACTION"
    assert verdict.result is VerificationResult.CONFIRMED
    assert recommend_intervention(candidate, verdict).intervention_type is InterventionType.STATUS_CONFIRMATION


def test_information_update_for_verified_stale_belief():
    claims = [
        ClaimRecord("API", "deployed", confidence=0.9, evidence_ids=("r1",)),
        ClaimRecord("API", "not deployed", person="Mina", confidence=0.9, evidence_ids=("b1",)),
    ]
    candidate = detect_deadlocks(reconstruct_states(claims))[0]
    rec = recommend_intervention(candidate, verify_candidate(candidate, claims))
    assert rec.intervention_type is InterventionType.INFORMATION_UPDATE
    assert "deployed" in (rec.information_needed or "")


def test_clarification_and_handoff_are_specific():
    comm = [
        ClaimRecord("API", "deployed", evidence_ids=("r1",)),
        ClaimRecord("API", "not deployed", person="Mina", claim_type="COMMUNICATION", action="informed", evidence_ids=("c1",)),
    ]
    candidate = detect_deadlocks(reconstruct_states(comm))[0]
    assert recommend_intervention(candidate, verify_candidate(candidate, comm)).intervention_type is InterventionType.CLARIFICATION_REQUEST
    act = [
        ClaimRecord("API", "ready", person="Mina", evidence_ids=("b1",)),
        ClaimRecord("API", "shipping", person="Mina", claim_type="ACTION", action="shipping", evidence_ids=("a1",)),
    ]
    candidate = detect_deadlocks(reconstruct_states(act))[0]
    assert recommend_intervention(candidate, verify_candidate(candidate, act)).intervention_type is InterventionType.HANDOFF_PROMPT