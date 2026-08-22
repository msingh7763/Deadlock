# DEADLOCK

Multimodal coordination-state intelligence for reconstructing supported reality, actor beliefs, actions, and communications from uploaded evidence.

## What It Does

DEADLOCK processes audio, images, text, and PDF sources through an asynchronous pipeline:

1. Upload evidence into a workspace.
2. Start an analysis job for selected sources.
3. Extract traceable evidence and atomic claims.
4. Reconstruct separate Reality, Belief, Action, and Communication states.
5. Detect evidence-supported mismatch candidates.
6. Independently verify candidates with counter-evidence checks.
7. Recommend the smallest suitable intervention, or require human review when evidence is weak.

The system does not treat a statement as a fact, infer intent or blame, or confirm a deadlock from a single unchallenged detector result.

## Architecture

```text
Next.js frontend (localhost:3000)
					|
					v
FastAPI API (localhost:8000) ---- Redis queue/pub-sub
					|
					v
Background worker ---- PostgreSQL + pgvector
					|
					v
Audio / Vision: Google Gen AI SDK
Text: local normalization
PDF: pypdf extraction
Reasoning: deterministic, provenance-preserving engine
```

### Main Components

- `backend/app/main.py`: FastAPI application and health endpoint.
- `backend/app/jobs/worker.py`: source extraction, claim extraction, reasoning, verification, and persistence.
- `backend/app/engine/reasoning.py`: state reconstruction, mismatch detection, skeptic verification, and intervention selection.
- `backend/app/providers/`: audio, vision, document, text, and Google Gen AI adapters.
- `backend/app/db/models.py`: SQLAlchemy persistence models.
- `backend/alembic/`: database migrations.
- `frontend/src/app/`: workspace, upload, pipeline, mismatch, intervention, graph, and review views.

## Requirements

- Windows, macOS, or Linux
- Docker Desktop with Compose
- Python 3.11+
- Node.js 18+
- npm

Optional:

- `GEMINI_API_KEY` for live audio and image extraction. Without it, local development uses provider stubs.
- OpenAI or Deepgram keys if additional provider implementations are enabled later.

## Configuration

Create `backend/.env` when overriding defaults:

```env
DATABASE_URL=postgresql+asyncpg://deadlock:deadlock_dev@localhost:5432/deadlock
REDIS_URL=redis://localhost:6379/0
GEMINI_API_KEY=
OPENAI_API_KEY=
DEEPGRAM_API_KEY=
UPLOAD_DIR=./uploads
CORS_ORIGINS=["http://localhost:3000"]
ENVIRONMENT=development
```

The default database and Redis values match `docker-compose.yml`.

## Run Locally

Open four terminals from the repository root.

### 1. Start infrastructure

```powershell
docker compose up -d
```

Check service status:

```powershell
docker compose ps
```

### 2. Install backend and migrate the database

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
alembic upgrade head
```

### 3. Start the API

From `backend`:

```powershell
python -m uvicorn app.main:app --reload --port 8000
```

API documentation is available at [http://localhost:8000/docs](http://localhost:8000/docs).

### 4. Start the worker

From another terminal in `backend`:

```powershell
.\.venv\Scripts\Activate.ps1
python -m app.jobs.worker
```

The worker consumes queued jobs from Redis. If Redis is unavailable, the application has an in-memory queue fallback for local testing, but a separate worker process is still required.

### 5. Start the frontend

From the repository root:

```powershell
cd frontend
npm install
npm run dev
```

Open [http://localhost:3000](http://localhost:3000).

## Verify the Installation

With PostgreSQL and Redis running and the API started:

```powershell
Invoke-RestMethod http://localhost:8000/api/health | ConvertTo-Json
```

Expected health fields include:

```json
{
  "status": "healthy",
  "checks": {
    "api": "ok",
    "database": "ok",
    "redis": "ok"
  }
}
```

Run backend tests:

```powershell
.\backend\.venv\Scripts\python.exe -m pytest -q backend/tests
```

Build the frontend:

```powershell
Push-Location frontend
npm run build
Pop-Location
```

## Core API Routes

All routes are prefixed with `/api`.

- `GET /health`: API, database, and Redis health.
- `POST /workspaces/`: create a workspace.
- `GET /workspaces/`: list workspaces.
- `POST /workspaces/{workspace_id}/sources/upload`: upload a file.
- `POST /workspaces/{workspace_id}/sources/text`: submit text evidence.
- `GET /workspaces/{workspace_id}/sources`: list workspace sources.
- `POST /workspaces/{workspace_id}/analysis`: create and queue an analysis job.
- `GET /analysis/{job_id}`: read job status and progress.
- `POST /analysis/{job_id}/cancel`: cancel a queued or running job.
- `GET /analysis/{job_id}/events`: stream job progress with Server-Sent Events.
- `GET /workspaces/{workspace_id}/evidence`: list extracted evidence.
- `GET /sources/{source_id}/evidence`: list evidence for one source.
- `GET /workspaces/{workspace_id}/claims`: list atomic claims and provenance.
- `GET /graphs/workspaces/{workspace_id}`: read reconstructed state graphs.
- `GET /mismatches/workspaces/{workspace_id}`: list mismatch candidates.
- `GET /interventions/workspaces/{workspace_id}`: list recommended interventions.
- `POST /review/mismatches/{mismatch_id}`: submit human review.
- `GET /workspaces/{workspace_id}/pipeline-trace`: inspect pipeline trace data.

## Evidence and Reasoning Rules

- Reality is the strongest supported world state, not merely what an actor said.
- Belief is attributed to an identifiable actor whenever attribution is available.
- Action and Communication remain separate from both Reality and Belief.
- Quotes, evidence IDs, confidence, certainty, and temporal qualifiers are preserved.
- Conflicts and uncertain claims produce `INSUFFICIENT_EVIDENCE` rather than guesses.
- Detection returns `DEADLOCK_CANDIDATE`, `NOT_CONFIRMED`, or `INSUFFICIENT_EVIDENCE`.
- Independent verification returns `CONFIRMED`, `REJECTED`, or `INSUFFICIENT_EVIDENCE`.
- Weak evidence recommends `HUMAN_REVIEW`; rejected candidates produce `NO_ACTION`.
- Confirmed mismatches receive a narrowly scoped information update rather than generic communication advice.

## Project Status

Implemented:

- Workspace and source ingestion
- Audio, image, text, and PDF evidence extraction
- Claim extraction with provenance and idempotency
- Redis-backed asynchronous jobs with SSE progress
- Reality/Belief/Action/Communication reconstruction
- Deterministic mismatch detection and independent skeptic verification
- Minimum-information interventions
- Mismatch and intervention frontend views
- Human review and pipeline trace endpoints

Validation currently includes the backend test suite and a successful Next.js production build.

## Known Limitations

- Scanned PDFs without an embedded text layer need OCR support.
- Live Gemini extraction requires `GEMINI_API_KEY`; no-key development uses deterministic stubs.
- The worker is a separate process and must be running for queued jobs to complete.
- The default Compose file provisions PostgreSQL and Redis, not the API, worker, or frontend containers.

## Useful Commands

```powershell
# Stop infrastructure
docker compose down

# Stop infrastructure and delete local database/Redis volumes
docker compose down -v

# Show migration state
cd backend
alembic current

# Create a new migration after model changes
alembic revision --autogenerate -m "describe change"
```
