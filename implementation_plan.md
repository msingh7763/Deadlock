# Phase 4 Implementation Plan: Real Multimodal Evidence Extraction

## Goal Description
Implement real multimodal extraction from user-uploaded sources (Audio, Image, Text, Document) into normalized, traceable `ExtractedEvidence` records. The system will process sources using concrete Provider abstractions (e.g. Gemini 1.5 Pro for audio and vision), persist the structured output, handle partial failures gracefully, and stream progress to the frontend UI without blocking the user.

## User Review Required
> [!IMPORTANT]  
> **Provider Selection**: I propose using `google-genai` (Gemini 1.5 Pro / Flash) for **both** Audio transcription and Vision extraction. Gemini 1.5 Pro has native multimodal capabilities and excels at transcribing Hinglish audio as well as extracting text/observations from images.
> Does this align with your preferred architecture, or would you strictly prefer OpenAI Whisper for audio?

> [!TIP]  
> **Idempotency Strategy**: To prevent duplicate evidence when jobs are retried, I propose adding a `job_id` column to `ExtractedEvidence`. When a job processes a source, it will first delete any existing `ExtractedEvidence` for that `source_id` associated with a previous failed attempt of the same job. This guarantees clean retry behavior.

## Proposed Changes

---

### Backend: Database & Models
#### [MODIFY] `backend/app/db/models.py`
- Create new `ExtractedEvidence` ORM model.
  - Fields: `id`, `workspace_id`, `source_id`, `job_id`, `evidence_type` (Enum), `content`, `normalized_content`, `metadata_json` (JSONB for timestamps, bounding boxes, etc), `confidence`, `provider`, `model`, `created_at`.
- Add relationships between `Source`, `AnalysisJob`, and `ExtractedEvidence`.

#### [NEW] `backend/alembic/versions/..._phase4_extracted_evidence.py`
- Alembic migration for the new table and enums (`TRANSCRIPT_SEGMENT`, `VISUAL_OBSERVATION`, `TEXT_CONTENT`, `DOCUMENT_TEXT`).

---

### Backend: Providers & Extraction Engine
#### [NEW] `backend/app/providers/transcription.py`
- `TranscriptionProvider` abstraction.
- Implementation using Gemini 1.5 (or configured provider) to accept audio bytes and return Pydantic-validated segments (`start`, `end`, `text`, `language`).

#### [NEW] `backend/app/providers/vision.py`
- `VisionProvider` abstraction.
- Implementation using Gemini 1.5 to accept image bytes and return Pydantic-validated `StructuredObservation`.

#### [NEW] `backend/app/providers/document.py`
- `DocumentExtractionProvider`.
- Implementation using `pypdf` to extract text page-by-page. Returns `ExtractedDocumentPage` schemas.

#### [NEW] `backend/app/providers/text.py`
- `TextNormalizationProvider` for basic whitespace and unicode cleanup without LLM invocation.

---

### Backend: Job Queue & Worker
#### [MODIFY] `backend/app/jobs/worker.py`
- Update `process_job` to iterate over sources.
- Route each source to the correct provider based on `source.source_type`.
- Handle provider timeouts/exceptions safely to allow `PARTIAL_FAILURE`.
- Persist `ExtractedEvidence` rows inside the worker transaction.
- Update `job.current_stage` correctly (e.g. `TRANSCRIBING`, `ANALYZING_IMAGES`).
- Mark job as `EXTRACTION_COMPLETE` when finished.

---

### Backend: API Endpoints
#### [MODIFY] `backend/app/schemas/evidence.py` (NEW)
- Define `ExtractedEvidenceRead` Pydantic schemas.

#### [MODIFY] `backend/app/routers/sources.py`
- Add `GET /sources/{source_id}/evidence` returning extracted evidence for a source.

#### [NEW] `backend/app/routers/evidence.py`
- Add `GET /workspaces/{workspace_id}/evidence` returning all extraction results.

---

### Frontend: Pipeline UI
#### [MODIFY] `frontend/src/app/workspace/[id]/pipeline/page.tsx`
- Add an "Extraction Results" view that appears when job status reaches `EXTRACTION_COMPLETE` or `PARTIAL_FAILURE`.
- For each source, fetch and display its `ExtractedEvidence` records (e.g., audio segments with timestamps, image observations).

## Verification Plan

### Automated Tests
- Run full pytest suite with mocks for Gemini API to verify idempotency, partial failure handling, schema validation, and unsupported file rejections.
- Ensure Phase 1-3 tests remain green.

### Manual Verification
- Deploy backend and frontend locally.
- Upload a test batch: 1 Hinglish audio file, 1 screenshot, 1 text paste, 1 PDF.
- Start pipeline job and monitor live progress UI.
- Verify the "Extraction Results" UI displays correct timestamped transcripts, visible text observations, and page-by-page PDF extractions without hallucinations or premature reality/belief classifications.
