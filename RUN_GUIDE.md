# DEADLOCK Run Guide

This guide explains how to start the project, where to upload evidence, and what results to expect.

## 1. Requirements

Install or start these tools:

- Docker Desktop with Docker Compose
- Python 3.11 or newer
- Node.js 18 or newer
- npm

## 2. Start the Project

Open four PowerShell terminals from the project folder:

```powershell
cd C:\Users\hp\Desktop\vocalLab
```

### Terminal 1: Start PostgreSQL and Redis

```powershell
docker compose up -d
docker compose ps
```

Both services should show `healthy`.

PostgreSQL is exposed on port `5433` because port `5432` may be used by another local PostgreSQL installation.

### Terminal 2: Prepare and start the API

Run this setup once if the backend environment does not exist:

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
```

Apply the database schema:

```powershell
alembic upgrade head
```

Start the API:

```powershell
python -m uvicorn app.main:app --reload --port 8000
```

API URL: <http://localhost:8000>

API documentation: <http://localhost:8000/docs>

### Terminal 3: Start the background worker

```powershell
cd backend
.\.venv\Scripts\Activate.ps1
python -m app.jobs.worker
```

Keep this terminal running. The worker processes analysis jobs after they are started from the website.

### Terminal 4: Start the frontend

```powershell
cd frontend
npm install
npm run dev
```

Website URL: <http://localhost:3000>

## 3. Check That Everything Is Running

Open this URL:

<http://localhost:8000/api/health>

A working setup returns:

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

If `database` is not `ok`, make sure Docker is running and that the root `.env` contains:

```env
DATABASE_URL=postgresql+asyncpg://deadlock:deadlock_dev@localhost:5433/deadlock
REDIS_URL=redis://localhost:6379/0
```

## 4. Website Workflow

### Step 1: Create a workspace

1. Open <http://localhost:3000>.
2. Create a workspace, for example `Project Alpha`.
3. Open the workspace.

A workspace keeps its uploaded evidence, jobs, claims, mismatches, and recommendations together.

### Step 2: Upload evidence

Open the workspace's **Upload** page.

You can either choose **Upload Files** or **Paste Text**.

Supported files:

| Type        | Extensions                       | Useful examples                                       |
| ----------- | -------------------------------- | ----------------------------------------------------- |
| Audio       | `.mp3`, `.wav`, `.m4a`, `.webm`  | Voice notes, meeting recordings, calls                |
| Images      | `.png`, `.jpg`, `.jpeg`, `.webp` | Screenshots, task boards, diagrams                    |
| Documents   | `.pdf`, `.txt`, `.docx`          | Reports, notes, requirements, exported messages       |
| Pasted text | Text box                         | Slack messages, emails, meeting notes, status updates |

File limit: `50 MB` per file.

For pasted text, add an optional title such as `Rahul Slack Message` and paste the complete message or note into the text area.

After upload, the evidence appears in the workspace evidence list with its type, size, status, and text preview when available.

### Step 3: Start analysis

1. Open the workspace's **Pipeline** page.
2. Select one or more uploaded sources.
3. Click **Start Asynchronous Pipeline Job**.
4. Keep the API, Redis, and worker terminals running.
5. Watch the live progress and event log.

The worker processes the selected evidence asynchronously. Do not close the worker terminal while a job is running.

## 5. Results You Can Expect

Depending on the uploaded evidence and how much information it contains, the system can produce:

### Evidence

Extracted, traceable pieces of information linked back to their source. Quotes, source IDs, confidence, and timestamps are preserved when available.

### Claims

Atomic statements extracted from the evidence, with provenance and confidence. For example:

- A person committed to completing a task.
- A decision was recorded.
- A dependency is waiting on another team.
- Two sources describe conflicting states.

### State graph

The system separates information into:

- Reality: the strongest supported state of the world
- Belief: what a specific actor believes
- Action: work that was done or committed to
- Communication: what was said or shared

### Mismatches

The system may identify evidence-supported differences between reality and an actor's belief. Possible outcomes include:

- `DEADLOCK_CANDIDATE`: a possible mismatch was detected
- `NOT_CONFIRMED`: the available evidence does not confirm it
- `INSUFFICIENT_EVIDENCE`: more evidence is needed
- `CONFIRMED`: independent verification supports the mismatch
- `REJECTED`: verification did not support the mismatch

### Interventions

For a confirmed mismatch, the system can recommend a narrowly scoped information update, such as clarifying a dependency, decision, owner, or current state.

Possible intervention outcomes include:

- A recommended minimum-information update
- `HUMAN_REVIEW` when evidence is weak or ambiguous
- `NO_ACTION` when a mismatch is rejected

## 6. Result Pages

Inside a workspace, use these pages:

- **Upload**: manage files and pasted text
- **Pipeline**: start jobs and watch progress
- **Graph**: view reconstructed state relationships
- **Mismatches**: inspect detected and verified mismatches
- **Interventions**: view recommended actions
- **Review**: review uncertain mismatch decisions
- **Workspace**: see the overall workspace information

## 7. Provider Configuration

Without a `GEMINI_API_KEY`, local development uses deterministic provider stubs. This is enough to test the application flow, database persistence, queue, and frontend.

For live audio and image extraction, add a valid key to the root `.env`:

```env
GEMINI_API_KEY=your_key_here
```

Restart the API and worker after changing `.env`.

## 8. Common Problems

### Source list returns HTTP 500

Run the latest migrations:

```powershell
cd backend
.\.venv\Scripts\Activate.ps1
alembic upgrade head
```

### Database authentication fails

Make sure Docker is running and the connection uses port `5433`, not `5432`:

```env
DATABASE_URL=postgresql+asyncpg://deadlock:deadlock_dev@localhost:5433/deadlock
```

Restart the API after changing the value.

### Analysis stays queued

Make sure the worker is running in its own terminal:

```powershell
cd backend
.\.venv\Scripts\Activate.ps1
python -m app.jobs.worker
```

### Upload is rejected

Check that the file uses one of the supported extensions and is no larger than `50 MB`. PDFs must contain an embedded text layer; scanned image-only PDFs need OCR support.

## 9. Stop the Project

Stop the API, worker, and frontend with `Ctrl+C` in their terminals.

Stop Docker services:

```powershell
docker compose down
```

To also delete the local database and Redis data:

```powershell
docker compose down -v
```
