"""Pipeline State Machine & Enum definitions."""

from enum import Enum


class JobStatus(str, Enum):
    QUEUED = "QUEUED"
    RUNNING = "RUNNING"
    PARTIAL_FAILURE = "PARTIAL_FAILURE"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"


class PipelineStage(str, Enum):
    QUEUED = "QUEUED"
    PREPARING = "PREPARING"
    VALIDATING_SOURCES = "VALIDATING_SOURCES"
    TRANSCRIBING = "TRANSCRIBING"
    ANALYZING_IMAGES = "ANALYZING_IMAGES"
    PROCESSING_DOCUMENTS = "PROCESSING_DOCUMENTS"
    EXTRACTING_CLAIMS = "EXTRACTING_CLAIMS"
    STORING_EVIDENCE = "STORING_EVIDENCE"
    RETRIEVING_CONTEXT = "RETRIEVING_CONTEXT"
    RECONSTRUCTING_STATES = "RECONSTRUCTING_STATES"
    DETECTING_MISMATCHES = "DETECTING_MISMATCHES"
    VERIFYING = "VERIFYING"
    COMPUTING_INTERVENTIONS = "COMPUTING_INTERVENTIONS"
    COMPLETED = "COMPLETED"


# Allowed state transitions graph
VALID_TRANSITIONS = {
    JobStatus.QUEUED: {JobStatus.RUNNING, JobStatus.CANCELLED, JobStatus.FAILED},
    JobStatus.RUNNING: {
        JobStatus.COMPLETED,
        JobStatus.PARTIAL_FAILURE,
        JobStatus.FAILED,
        JobStatus.CANCELLED,
    },
    JobStatus.PARTIAL_FAILURE: {JobStatus.COMPLETED, JobStatus.FAILED},
    # Terminal states
    JobStatus.COMPLETED: set(),
    JobStatus.FAILED: set(),
    JobStatus.CANCELLED: set(),
}


def validate_status_transition(current_status: str, new_status: str) -> None:
    """Validate if transitioning from current_status to new_status is allowed."""
    try:
        curr_enum = JobStatus(current_status)
        new_enum = JobStatus(new_status)
    except ValueError as err:
        raise ValueError(f"Invalid status value in state transition: {err}")

    if curr_enum == new_enum:
        return

    allowed = VALID_TRANSITIONS.get(curr_enum, set())
    if new_enum not in allowed:
        raise ValueError(
            f"Invalid job status transition from '{current_status}' to '{new_status}'. Allowed target states: {[s.value for s in allowed]}"
        )
