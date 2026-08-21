# DEADLOCK — Multimodal Coordination-State Intelligence

## 1. Proposed Repository Structure

```
deadlock/
├── README.md
├── docker-compose.yml
├── .env.example
├── .gitignore
│
├── backend/
│   ├── pyproject.toml
│   ├── alembic.ini
│   ├── alembic/
│   │   └── versions/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                          # FastAPI entrypoint
│   │   ├── config.py                        # Pydantic Settings from env
│   │   ├── deps.py                          # Dependency injection
│   │   │
│   │   ├── db/
│   │   │   ├── __init__.py
│   │   │   ├── engine.py                    # AsyncEngine + session factory
│   │   │   ├── models.py                    # SQLAlchemy ORM models
│   │   │   └── crud.py                      # Typed CRUD helpers
│   │   │
│   │   ├── schemas/
│   │   │   ├── __init__.py
│   │   │   ├── workspace.py
│   │   │   ├── evidence.py                  # Core evidence Pydantic models
│   │   │   ├── claims.py                    # FACT / BELIEF / DECISION / …
│   │   │   ├── graphs.py                    # Reality / Belief / Action graphs
│   │   │   ├── mismatch.py                  # Mismatch + intervention schemas
│   │   │   ├── jobs.py                      # Job status & progress
│   │   │   └── evaluation.py               # Eval case + metric schemas
│   │   │
│   │   ├── providers/
│   │   │   ├── __init__.py
│   │   │   ├── base.py                      # Abstract provider interfaces
│   │   │   ├── transcription/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── whisper.py               # OpenAI Whisper
│   │   │   │   └── deepgram.py              # Fallback
│   │   │   ├── vision/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── gemini.py                # Primary
│   │   │   │   └── openai_vision.py         # Fallback
│   │   │   ├── extraction/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── gemini.py                # Primary interpreter
│   │   │   │   └── openai.py                # Fallback
│   │   │   ├── reasoning/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── gemini.py                # Primary reasoner
│   │   │   │   └── openai.py                # Fallback
│   │   │   └── verification/
│   │   │       ├── __init__.py
│   │   │       ├── openai.py                # Primary skeptic (independent)
│   │   │       └── gemini.py                # Fallback
│   │   │
│   │   ├── pipeline/
│   │   │   ├── __init__.py
│   │   │   ├── orchestrator.py              # Stage sequencing + SSE events
│   │   │   ├── stage_listener.py            # Stage 1 — Audio → Transcript
│   │   │   ├── stage_observer.py            # Stage 2 — Image → Evidence
│   │   │   ├── stage_interpreter.py         # Stage 3 — Raw → Claims
│   │   │   ├── stage_reasoner.py            # Stage 4 — Claims → Graphs
│   │   │   └── stage_skeptic.py             # Stage 5 — Verification
│   │   │
│   │   ├── engine/
│   │   │   ├── __init__.py
│   │   │   ├── entity_normalizer.py         # Deterministic alias resolution
│   │   │   ├── mismatch_detector.py         # Reality ≠ Belief detection
│   │   │   ├── confidence_aggregator.py     # Multi-source confidence
│   │   │   ├── impact_calculator.py         # Downstream impact scoring
│   │   │   └── intervention_engine.py       # Minimum-info intervention
│   │   │
│   │   ├── retrieval/
│   │   │   ├── __init__.py
│   │   │   ├── hybrid.py                    # Lexical + dense + metadata
│   │   │   ├── embedder.py                  # Embedding provider wrapper
│   │   │   └── reranker.py                  # Evidence reranking
│   │   │
│   │   ├── jobs/
│   │   │   ├── __init__.py
│   │   │   ├── queue.py                     # Redis queue abstractions
│   │   │   ├── worker.py                    # Worker process entrypoint
│   │   │   └── progress.py                  # SSE / WS progress publisher
│   │   │
│   │   ├── tracing/
│   │   │   ├── __init__.py
│   │   │   └── tracer.py                    # Langfuse-compatible tracing
│   │   │
│   │   ├── routers/
│   │   │   ├── __init__.py
│   │   │   ├── workspaces.py
│   │   │   ├── uploads.py
│   │   │   ├── jobs.py
│   │   │   ├── evidence.py
│   │   │   ├── graphs.py
│   │   │   ├── mismatches.py
│   │   │   ├── interventions.py
│   │   │   ├── review.py
│   │   │   ├── evaluation.py
│   │   │   └── observability.py
│   │   │
│   │   └── evaluation/
│   │       ├── __init__.py
│   │       ├── runner.py                    # Independent eval harness
│   │       ├── cases/                       # 20+ JSON test scenarios
│   │       └── metrics.py                   # Precision / recall / latency
│   │
│   └── tests/
│       ├── conftest.py
│       ├── test_schemas.py
│       ├── test_entity_normalizer.py
│       ├── test_mismatch_detector.py
│       ├── test_confidence_aggregator.py
│       ├── test_retrieval.py
│       └── test_pipeline.py
│
├── frontend/
│   ├── package.json
│   ├── tsconfig.json
│   ├── next.config.ts
│   ├── tailwind.config.ts
│   ├── postcss.config.mjs
│   ├── public/
│   ├── src/
│   │   ├── app/
│   │   │   ├── layout.tsx
│   │   │   ├── page.tsx                     # Landing page
│   │   │   ├── globals.css
│   │   │   ├── workspace/
│   │   │   │   ├── page.tsx                 # Dashboard
│   │   │   │   └── [id]/
│   │   │   │       ├── page.tsx             # Workspace detail
│   │   │   │       ├── upload/
│   │   │   │       │   └── page.tsx         # Multimodal upload
│   │   │   │       ├── pipeline/
│   │   │   │       │   └── page.tsx         # Live pipeline progress
│   │   │   │       ├── graph/
│   │   │   │       │   └── page.tsx         # React Flow graphs
│   │   │   │       ├── mismatches/
│   │   │   │       │   └── page.tsx         # Mismatch investigation
│   │   │   │       ├── interventions/
│   │   │   │       │   └── page.tsx         # Recommendations
│   │   │   │       └── review/
│   │   │   │           └── page.tsx         # Human review queue
│   │   │   ├── evaluation/
│   │   │   │   └── page.tsx                 # Eval dashboard
│   │   │   └── observability/
│   │   │       └── page.tsx                 # Trace viewer
│   │   │
│   │   ├── components/
│   │   │   ├── ui/                          # Shared primitives (shadcn)
│   │   │   ├── layout/
│   │   │   │   ├── Navbar.tsx
│   │   │   │   └── Sidebar.tsx
│   │   │   ├── upload/
│   │   │   │   └── MultimodalUploader.tsx
│   │   │   ├── pipeline/
│   │   │   │   └── StageProgress.tsx
│   │   │   ├── graph/
│   │   │   │   ├── RealityGraph.tsx
│   │   │   │   ├── BeliefGraph.tsx
│   │   │   │   ├── ActionGraph.tsx
│   │   │   │   └── MismatchNode.tsx
│   │   │   ├── mismatch/
│   │   │   │   └── MismatchCard.tsx
│   │   │   ├── intervention/
│   │   │   │   └── InterventionCard.tsx
│   │   │   └── review/
│   │   │       └── ReviewPanel.tsx
│   │   │
│   │   ├── hooks/
│   │   │   ├── useSSE.ts
│   │   │   ├── useWorkspace.ts
│   │   │   └── useApi.ts
│   │   │
│   │   ├── lib/
│   │   │   ├── api.ts                       # Typed fetch wrapper
│   │   │   └── types.ts                     # Shared TS types (mirror Pydantic)
│   │   │
│   │   └── stores/
│   │       └── pipelineStore.ts             # Zustand for pipeline state
│   │
│   └── tests/
│
└── eval/
    └── scenarios/                           # Standalone eval data
```

---

## 2. System Architecture

```mermaid
graph TD
    subgraph Frontend ["Frontend — Next.js"]
        UI[User Interface]
        SSEClient[SSE Client]
    end

    subgraph Backend ["Backend — FastAPI"]
        API[REST API]
        SSEPub[SSE Publisher]
        
        subgraph Pipeline ["Analysis Pipeline"]
            S1[Stage 1: Listener]
            S2[Stage 2: Observer]
            S3[Stage 3: Interpreter]
            S4[Stage 4: Reasoner]
            S5[Stage 5: Skeptic]
        end

        subgraph DetEngine ["Deterministic Engine"]
            EN[Entity Normalizer]
            MD[Mismatch Detector]
            CA[Confidence Aggregator]
            IC[Impact Calculator]
            IE[Intervention Engine]
        end

        subgraph Providers ["Provider Abstraction Layer"]
            TP[Transcription Provider]
            VP[Vision Provider]
            EP[Extraction Provider]
            RP[Reasoning Provider]
            VRP[Verification Provider]
            EMB[Embedding Provider]
        end

        subgraph Retrieval
            HR[Hybrid Retrieval]
            LEX[Lexical Search]
            VEC[Vector Search — pgvector]
            RR[Reranker]
        end
    end

    subgraph Workers ["Background Workers"]
        RQ[Redis Queue]
        W1[Worker Process]
    end

    subgraph Data ["Data Layer"]
        PG[(PostgreSQL / Supabase)]
        PGVEC[(pgvector)]
        RS[(Redis)]
    end

    subgraph Observability
        TR[Tracer — Langfuse-compatible]
    end

    UI -->|REST| API
    SSEClient -->|SSE| SSEPub
    API -->|enqueue| RQ
    RQ --> W1
    W1 --> S1 --> S2 --> S3
    S3 --> EN
    EN --> HR
    HR --> LEX & VEC
    LEX & VEC --> RR
    RR --> S4
    S4 --> MD & CA
    MD --> IC
    IC --> S5
    S5 --> IE
    IE --> SSEPub

    S1 --> TP
    S2 --> VP
    S3 --> EP
    S4 --> RP
    S5 --> VRP

    S1 & S2 & S3 & S4 & S5 -->|persist| PG
    HR --> PGVEC
    W1 --> RS
    Pipeline --> TR
```

### Key architectural decisions

| Decision | Rationale |
|---|---|
| **Provider abstraction with interface + fallback** | Any AI vendor can go down or change pricing. Every provider is swappable without changing pipeline code. |
| **Deterministic engine separate from AI stages** | Mismatch detection, entity normalization, confidence aggregation, and impact scoring are algorithmic — using LLMs for them would be wasteful, non-deterministic, and unreliable. |
| **Background workers via Redis** | Long multimodal analysis (transcription, vision, multi-step reasoning) cannot run in a synchronous HTTP request. Workers provide retry, progress tracking, and partial failure handling. |
| **SSE for live progress** | Simpler than WebSockets for unidirectional progress streams. No handshake overhead. Native browser support via `EventSource`. |
| **pgvector inside PostgreSQL** | Avoids a separate vector database. Evidence and embeddings live in the same transactional database. |
| **Two separate graphs (Reality vs. Belief)** | This is the core insight. Collapsing them loses the ability to detect false blockers. They must be independently queryable. |

---

## 3. Database Schema

```mermaid
erDiagram
    WORKSPACE ||--o{ SOURCE : contains
    WORKSPACE ||--o{ EVIDENCE : contains
    WORKSPACE ||--o{ ANALYSIS_JOB : triggers
    WORKSPACE ||--o{ ENTITY_ALIAS : defines
    SOURCE ||--o{ EVIDENCE : produces
    ANALYSIS_JOB ||--o{ JOB_STAGE : has
    ANALYSIS_JOB ||--o{ EVIDENCE : generates
    EVIDENCE ||--o{ MISMATCH : involves
    MISMATCH ||--o{ INTERVENTION : suggests
    MISMATCH ||--o{ HUMAN_REVIEW : reviewed_in
    ANALYSIS_JOB ||--o{ TRACE_EVENT : traced_by

    WORKSPACE {
        uuid id PK
        text name
        text description
        jsonb settings
        timestamp created_at
        timestamp updated_at
    }

    SOURCE {
        uuid id PK
        uuid workspace_id FK
        text source_type "AUDIO | IMAGE | TEXT | DOCUMENT"
        text filename
        text storage_path
        text mime_type
        int file_size_bytes
        text upload_status "UPLOADED | PROCESSING | PROCESSED | FAILED"
        timestamp created_at
    }

    EVIDENCE {
        uuid id PK
        uuid workspace_id FK
        uuid source_id FK
        uuid job_id FK
        text entity
        text normalized_entity
        text claim_type "FACT | BELIEF | DECISION | WAITING | COMMITMENT | CONTRADICTION | UNKNOWN"
        text person
        text state
        text action
        text verbatim_evidence
        float confidence
        timestamp evidence_timestamp
        timestamp created_at
        vector embedding "pgvector(1536)"
    }

    ENTITY_ALIAS {
        uuid id PK
        uuid workspace_id FK
        text canonical_entity
        text alias
        text merge_status "AUTO | HUMAN_CONFIRMED | HUMAN_REJECTED"
        float similarity_score
        timestamp created_at
    }

    ANALYSIS_JOB {
        uuid id PK
        uuid workspace_id FK
        text status "QUEUED | TRANSCRIBING | ANALYZING_IMAGE | EXTRACTING | STORING | RETRIEVING | REASONING | DETECTING | VERIFYING | COMPUTING_INTERVENTION | COMPLETED | PARTIAL_FAILURE | FAILED"
        jsonb source_ids
        jsonb config
        timestamp started_at
        timestamp completed_at
        text error_message
    }

    JOB_STAGE {
        uuid id PK
        uuid job_id FK
        text stage_name
        text status "PENDING | RUNNING | COMPLETED | FAILED | SKIPPED"
        text provider_used
        text model_used
        int retry_count
        bool fallback_used
        float latency_ms
        int estimated_tokens
        float estimated_cost_usd
        float confidence
        jsonb output_summary
        text error_message
        timestamp started_at
        timestamp completed_at
    }

    MISMATCH {
        uuid id PK
        uuid workspace_id FK
        uuid job_id FK
        text entity
        text person
        text reality_state
        text belief_state
        text action
        text mismatch_type "FALSE_BLOCKER | FALSE_COMPLETION | STALE_BELIEF | CONTRADICTORY_EVIDENCE"
        float confidence
        text verification_status "SUPPORTED | CONTRADICTED | UNCERTAIN | INSUFFICIENT_EVIDENCE"
        text human_review_status "PENDING | CONFIRMED | REJECTED | EDITED"
        jsonb reality_evidence_ids
        jsonb belief_evidence_ids
        timestamp created_at
    }

    INTERVENTION {
        uuid id PK
        uuid mismatch_id FK
        uuid workspace_id FK
        text target_person
        text information_needed
        text supporting_evidence_summary
        text unblocked_work
        float impact_score
        float confidence
        int priority_rank
        timestamp created_at
    }

    HUMAN_REVIEW {
        uuid id PK
        uuid mismatch_id FK
        uuid workspace_id FK
        text reviewer
        text action "CONFIRM | REJECT | EDIT"
        jsonb corrections
        text notes
        timestamp created_at
    }

    TRACE_EVENT {
        uuid id PK
        uuid job_id FK
        text stage
        text provider
        text model
        text prompt_version
        float latency_ms
        int estimated_tokens
        float estimated_cost_usd
        bool success
        int retry_count
        bool fallback_used
        float confidence
        timestamp created_at
    }
```

### Schema notes

- **`EVIDENCE.embedding`** uses `pgvector` with 1536 dimensions (matches OpenAI `text-embedding-3-small`; configurable). An `ivfflat` or `hnsw` index will be created for approximate nearest-neighbor search.
- **`ENTITY_ALIAS`** tracks both automatic and human-reviewed entity merges. Uncertain merges (`merge_status = AUTO`) are surfaced for review.
- **`JOB_STAGE`** captures per-stage observability: which provider was used, whether fallback was triggered, latency, cost, and confidence. This directly feeds the observability dashboard.
- **`MISMATCH`** stores both the AI-detected and human-reviewed state, enabling the system to learn from corrections within a workspace.

---

## 4. AI Provider Abstraction Design

```python
# Simplified view of the provider interface hierarchy

class BaseProvider(ABC):
    """Every provider must support these operations."""
    
    @abstractmethod
    async def invoke(self, input: ProviderInput) -> ProviderOutput:
        """Run the primary operation."""
    
    @abstractmethod
    def validate(self, output: Any) -> ValidatedOutput:
        """Validate output against Pydantic schema. Raises ValidationError."""
    
    async def invoke_with_resilience(self, input: ProviderInput) -> ProviderOutput:
        """
        Wraps invoke() with:
        1. Timeout enforcement
        2. Retry with exponential backoff (configurable max_retries)
        3. Structured output validation
        4. Trace recording
        5. Falls through to fallback_provider if all retries fail
        """
    
    def record_trace(self, event: TraceEvent) -> None:
        """Log to Langfuse-compatible tracer."""


class TranscriptionProvider(BaseProvider):
    """Audio → Transcript + segments + confidence."""

class VisionProvider(BaseProvider):
    """Image → list[ExtractedEntity] with verbatim evidence."""

class ExtractionProvider(BaseProvider):
    """Raw evidence text → list[StructuredClaim]."""

class ReasoningProvider(BaseProvider):
    """Retrieved evidence → RealityGraph + BeliefGraph + Conflicts."""

class VerificationProvider(BaseProvider):
    """Mismatch + original evidence → VerificationVerdict."""

class EmbeddingProvider(BaseProvider):
    """Text → vector embedding."""
```

### Provider resolution strategy

```
invoke()
  ├── timeout? → retry (exponential backoff, max 3)
  ├── invalid output? → structured repair prompt → retry once
  ├── all retries exhausted? → fallback provider
  ├── fallback also fails? → return PartialResult with degraded confidence
  └── success → validate() → record_trace() → return
```

### Provider configuration

```python
# Configured via environment + config.py
PROVIDER_CONFIG = {
    "transcription": {
        "primary": "whisper",          # OpenAI Whisper API
        "fallback": "deepgram",        # Deepgram Nova-2
        "timeout_s": 120,
        "max_retries": 3,
    },
    "vision": {
        "primary": "gemini",           # Gemini 2.5 Flash
        "fallback": "openai_vision",   # GPT-4o
        "timeout_s": 60,
        "max_retries": 2,
    },
    "extraction": {
        "primary": "gemini",           # Gemini 2.5 Flash
        "fallback": "openai",          # GPT-4o-mini
        "timeout_s": 45,
        "max_retries": 2,
    },
    "reasoning": {
        "primary": "gemini",           # Gemini 2.5 Pro
        "fallback": "openai",          # GPT-4o
        "timeout_s": 90,
        "max_retries": 2,
    },
    "verification": {
        "primary": "openai",           # Independent from reasoning
        "fallback": "gemini",
        "timeout_s": 45,
        "max_retries": 2,
    },
}
```

> [!IMPORTANT]
> **The Skeptic (Stage 5) must use a different primary provider than the Reasoner (Stage 4)**. This ensures independent verification — the skeptic does not merely echo the reasoner's biases.

---

## 5. Background Job Design

```mermaid
sequenceDiagram
    participant UI as Frontend
    participant API as FastAPI
    participant RQ as Redis Queue
    participant W as Worker
    participant DB as PostgreSQL
    participant SSE as SSE Publisher

    UI->>API: POST /api/jobs (source_ids)
    API->>DB: Create ANALYSIS_JOB (status=QUEUED)
    API->>RQ: Enqueue job_id
    API-->>UI: 202 Accepted {job_id}
    
    UI->>SSE: GET /api/jobs/{id}/stream (SSE)
    
    W->>RQ: Dequeue job_id
    W->>DB: Update status → TRANSCRIBING
    W->>SSE: Emit {stage: "TRANSCRIBING", progress: 0%}
    
    Note over W: Stage 1 — Listener
    W->>DB: Persist transcript evidence
    W->>SSE: Emit {stage: "TRANSCRIBING", progress: 100%}
    
    Note over W: Stage 2 — Observer
    W->>DB: Update status → ANALYZING_IMAGE
    W->>SSE: Emit {stage: "ANALYZING_IMAGE"}
    W->>DB: Persist vision evidence
    
    Note over W: Stage 3 — Interpreter
    W->>DB: Update status → EXTRACTING
    W->>SSE: Emit {stage: "EXTRACTING"}
    W->>DB: Persist structured claims
    
    Note over W: Deterministic: normalize + store + retrieve
    W->>DB: Entity normalization
    W->>DB: Compute embeddings + store
    W->>DB: Hybrid retrieval for context
    
    Note over W: Stage 4 — Reasoner
    W->>DB: Update status → REASONING
    W->>SSE: Emit {stage: "REASONING"}
    W->>DB: Persist reality + belief graphs
    
    Note over W: Deterministic: mismatch detection
    W->>DB: Mismatch detection + confidence aggregation
    
    Note over W: Stage 5 — Skeptic
    W->>DB: Update status → VERIFYING
    W->>SSE: Emit {stage: "VERIFYING"}
    W->>DB: Persist verification verdicts
    
    Note over W: Deterministic: intervention computation
    W->>DB: Impact calculation + intervention ranking
    W->>DB: Update status → COMPLETED
    W->>SSE: Emit {stage: "COMPLETED"}
```

### Job states and transitions

```
QUEUED → TRANSCRIBING → ANALYZING_IMAGE → EXTRACTING
  → STORING → RETRIEVING → REASONING → DETECTING
  → VERIFYING → COMPUTING_INTERVENTION → COMPLETED

Any state can transition to:
  → PARTIAL_FAILURE (some stages failed, others succeeded)
  → FAILED (critical failure, no usable output)
```

### Failure handling per stage

| Stage fails | Behavior |
|---|---|
| Listener (audio) | Mark audio as FAILED, continue with image + text evidence. Set PARTIAL_FAILURE. |
| Observer (vision) | Mark images as FAILED, continue with audio + text. Set PARTIAL_FAILURE. |
| Interpreter | Critical — cannot proceed to reasoning. Retry. If persistent, FAILED. |
| Reasoner | Critical — retry + fallback. If persistent, produce partial graph from deterministic engine only. |
| Skeptic | Non-critical — mark mismatches as UNVERIFIED, continue. Set PARTIAL_FAILURE. |

---

## 6. Data Flow for One Complete Analysis

### Scenario

A workspace "Sprint-7" has:
- **Audio**: Voice note from Priya saying "The API contract is finished, I pushed it yesterday."
- **Screenshot**: Jira board showing task "API Contract" with status "In Progress."
- **Text message**: Slack message from Rahul: "I'm blocked waiting for the API contract."

### Step-by-step flow

```
┌──────────────────────────────────────────────────────────────────────┐
│ STEP 1: UPLOAD                                                       │
│                                                                      │
│ User uploads 3 files → Sources created in DB                        │
│   src_audio_001 (audio/mp3)                                          │
│   src_image_001 (image/png)                                          │
│   src_text_001  (text/plain)                                         │
│                                                                      │
│ User triggers analysis → Job created, queued                         │
└───────────────────────────────┬──────────────────────────────────────┘
                                │
                                v
┌──────────────────────────────────────────────────────────────────────┐
│ STEP 2: STAGE 1 — LISTENER                                          │
│                                                                      │
│ Whisper transcribes audio:                                           │
│   transcript: "The API contract is finished, I pushed it yesterday"  │
│   confidence: 0.94                                                   │
│   speaker: Priya (if diarization available)                          │
│                                                                      │
│ Output: Transcript artifact → persisted as raw evidence              │
└───────────────────────────────┬──────────────────────────────────────┘
                                │
                                v
┌──────────────────────────────────────────────────────────────────────┐
│ STEP 3: STAGE 2 — OBSERVER                                          │
│                                                                      │
│ Gemini vision analyzes screenshot:                                   │
│   entity: "API Contract"                                             │
│   state: "In Progress"                                               │
│   visible_text: "API Contract — Status: In Progress"                 │
│   confidence: 0.91                                                   │
│                                                                      │
│ Output: Extracted entities artifact → persisted                      │
└───────────────────────────────┬──────────────────────────────────────┘
                                │
                                v
┌──────────────────────────────────────────────────────────────────────┐
│ STEP 4: STAGE 3 — INTERPRETER                                       │
│                                                                      │
│ Claims extracted:                                                    │
│                                                                      │
│ From audio transcript:                                               │
│   Claim 1: FACT | entity=API Contract | state=COMPLETED              │
│            | person=Priya | evidence="...is finished, I pushed it"   │
│            | confidence=0.88                                         │
│                                                                      │
│ From screenshot:                                                     │
│   Claim 2: FACT | entity=API Contract | state=IN_PROGRESS            │
│            | source=Jira board screenshot                            │
│            | confidence=0.91                                         │
│                                                                      │
│ From text message:                                                   │
│   Claim 3: BELIEF | entity=API Contract | state=PENDING              │
│            | person=Rahul | action=WAITING                           │
│            | evidence="I'm blocked waiting for the API contract"     │
│            | confidence=0.92                                         │
│                                                                      │
│ ⚠ Note: Rahul's message creates BELIEF, not FACT.                   │
│   "I'm waiting" ≠ "The API is actually pending."                    │
│                                                                      │
│ ⚠ Note: Claims 1 and 2 are CONTRADICTORY FACTs                     │
│   (COMPLETED vs IN_PROGRESS). Both preserved independently.         │
│                                                                      │
│ Output: Structured claims artifact → persisted as Evidence rows     │
└───────────────────────────────┬──────────────────────────────────────┘
                                │
                                v
┌──────────────────────────────────────────────────────────────────────┐
│ STEP 5: DETERMINISTIC — Entity Normalization                         │
│                                                                      │
│ "API Contract" ≈ "API contract" ≈ "Backend Contract" (if alias)     │
│ normalized_entity = "api_contract"                                   │
│                                                                      │
│ Embeddings computed → stored in pgvector                             │
└───────────────────────────────┬──────────────────────────────────────┘
                                │
                                v
┌──────────────────────────────────────────────────────────────────────┐
│ STEP 6: HYBRID RETRIEVAL                                             │
│                                                                      │
│ Query: All evidence related to "api_contract" + involved persons    │
│                                                                      │
│ Retrieves:                                                           │
│   - Claim 1 (Priya, COMPLETED, audio)                               │
│   - Claim 2 (Jira, IN_PROGRESS, screenshot)                        │
│   - Claim 3 (Rahul, PENDING belief, text)                           │
│   - Any older evidence about api_contract from prior analyses       │
│                                                                      │
│ Reranked by recency + relevance                                     │
└───────────────────────────────┬──────────────────────────────────────┘
                                │
                                v
┌──────────────────────────────────────────────────────────────────────┐
│ STEP 7: STAGE 4 — REASONER                                          │
│                                                                      │
│ Input: Retrieved evidence (not entire workspace)                     │
│                                                                      │
│ REALITY GRAPH:                                                       │
│   api_contract:                                                      │
│     state: COMPLETED (confidence 0.88, audio, Priya, recent)        │
│     state: IN_PROGRESS (confidence 0.91, screenshot, Jira)          │
│     → CONTRADICTION: two FACT sources disagree                      │
│     → Reality uncertain, likely COMPLETED (Priya's statement         │
│       is more recent than screenshot capture time)                   │
│                                                                      │
│ BELIEF GRAPH:                                                        │
│   Priya → believes api_contract = COMPLETED                         │
│   Rahul → believes api_contract = PENDING → action: WAITING         │
│                                                                      │
│ CONFLICTS:                                                           │
│   Reality(api_contract) ≠ Rahul's Belief(api_contract)              │
│   Rahul's WAITING action may be a false blocker                     │
│                                                                      │
│ UNCERTAINTIES:                                                       │
│   Jira screenshot may be stale                                      │
│                                                                      │
│ Output: Graph artifact → persisted                                  │
└───────────────────────────────┬──────────────────────────────────────┘
                                │
                                v
┌──────────────────────────────────────────────────────────────────────┐
│ STEP 8: DETERMINISTIC — Mismatch Detection                          │
│                                                                      │
│ Rule: IF reality_state ∈ {COMPLETED}                                │
│       AND belief_state ∈ {PENDING, UNKNOWN}                         │
│       AND action = WAITING                                           │
│       THEN → POSSIBLE_FALSE_BLOCKER                                  │
│                                                                      │
│ Mismatch detected:                                                   │
│   entity: api_contract                                               │
│   person: Rahul                                                      │
│   reality: COMPLETED (confidence 0.88)                               │
│   belief: PENDING (confidence 0.92)                                  │
│   action: WAITING                                                    │
│   type: FALSE_BLOCKER                                                │
│   overall_confidence: 0.78 (reduced due to Jira contradiction)      │
└───────────────────────────────┬──────────────────────────────────────┘
                                │
                                v
┌──────────────────────────────────────────────────────────────────────┐
│ STEP 9: STAGE 5 — SKEPTIC (Independent Verification)                │
│                                                                      │
│ Receives: Original evidence (Claims 1, 2, 3) + mismatch claim      │
│ Provider: OpenAI (independent from Gemini reasoner)                  │
│                                                                      │
│ Analysis:                                                            │
│   - Priya's statement is direct first-person claim (strong)          │
│   - Jira screenshot may be outdated (weakens contradiction)          │
│   - Rahul's "blocked" is clearly a belief about state               │
│                                                                      │
│ Verdict: SUPPORTED (confidence 0.82)                                 │
│   Note: "Jira board status may be stale — recommend checking         │
│          the actual repository or deployment."                       │
└───────────────────────────────┬──────────────────────────────────────┘
                                │
                                v
┌──────────────────────────────────────────────────────────────────────┐
│ STEP 10: DETERMINISTIC — Intervention Engine                         │
│                                                                      │
│ WHO: Rahul                                                           │
│ WHAT: API contract was completed by Priya (pushed yesterday)         │
│ EVIDENCE: Audio transcript from Priya (confidence 0.88)              │
│ UNBLOCKED: Rahul can proceed with API integration work              │
│                                                                      │
│ Impact score: 0.85                                                   │
│   - 1 person directly unblocked                                     │
│   - Downstream tasks depend on Rahul's integration                  │
│   - High recency, verified by skeptic                               │
│                                                                      │
│ ALSO RECOMMEND:                                                      │
│   - Update Jira board to reflect COMPLETED status                   │
│   - Prevents future false readings from the task board              │
│                                                                      │
│ Intervention rendered → persisted → surfaced in UI                  │
└──────────────────────────────────────────────────────────────────────┘
```

---

## 7. Risk Analysis

| # | Risk | Severity | Mitigation |
|---|---|---|---|
| 1 | **LLM hallucinates a mismatch that doesn't exist** | HIGH | Skeptic stage independently verifies. Deterministic rules filter before LLM. Human review required for action. |
| 2 | **Entity normalization merges distinct entities** | MEDIUM | Conservative merging — uncertain merges flagged for human review. Similarity threshold configurable. |
| 3 | **Stale evidence treated as current** | MEDIUM | Time-aware retrieval. Recency weighting in confidence aggregation. Stale markers. |
| 4 | **Primary AI provider outage** | MEDIUM | Every provider has a fallback. Partial failure mode continues with available modalities. |
| 5 | **BELIEF mistakenly classified as FACT** | HIGH | Interpreter prompt explicitly enforces the distinction. Schema validation rejects claims missing `claim_type`. Evaluation harness tests this specifically. |
| 6 | **Audio transcription inaccuracy** | MEDIUM | Confidence scores propagated. Low-confidence transcripts reduce downstream mismatch confidence. Multiple modalities cross-validate. |
| 7 | **Screenshot text extraction misreads status** | MEDIUM | Vision provider asked for verbatim text only. "Never infer invisible text as certain fact" enforced in prompt. |
| 8 | **Redis worker crash mid-pipeline** | LOW | Each stage persists results independently. Job can be retried from last successful stage. Idempotent stage design. |
| 9 | **Prompt injection via uploaded text** | MEDIUM | Input sanitization. Uploaded content never injected raw into system prompts. Evidence quoted in delimited blocks. |
| 10 | **Cost explosion from large files** | LOW | File size limits enforced. Token estimation before LLM calls. Audio chunking for long recordings. |

---

## 8. Phase-by-Phase Implementation Plan

| Phase | What | Key deliverables | Verification |
|---|---|---|---|
| **1** | Repo structure, env config, DB schema | `docker-compose.yml`, Alembic migrations, `.env.example`, `config.py`, ORM models | `docker compose up` succeeds, migrations run, tables created |
| **2** | Workspace CRUD + multimodal upload | Workspace API, file upload to local storage, source tracking | Create workspace, upload files, verify DB records |
| **3** | Background job queue + live progress | Redis queue, worker process, SSE endpoint, job state machine | Enqueue dummy job, observe SSE events, verify state transitions |
| **4** | Audio, image, text ingestion (Stages 1-2) | Transcription + vision provider implementations with fallback | Upload audio → get transcript; upload image → get entities |
| **5** | Evidence normalization + persistence | Entity normalizer, claim schemas, evidence storage with embeddings | Verify claims persisted with correct types, embeddings stored |
| **6** | Hybrid retrieval | Lexical + vector search, metadata filtering, reranking | Query evidence, verify relevance ordering |
| **7** | Reality/belief reconstruction (Stage 3-4) | Interpreter + Reasoner with graph output | Verify FACT vs BELIEF distinction, graph structure |
| **8** | Deterministic mismatch engine | Mismatch detector, confidence aggregator, impact calculator | Unit tests with known mismatches, verify scores |
| **9** | Independent verification (Stage 5) | Skeptic provider (different from reasoner), verification verdicts | Verify independent provider used, correct verdicts |
| **10** | Intervention engine | Minimum-info intervention, ranking, persistence | Verify intervention content, ordering |
| **11** | Graph visualization | React Flow: Reality, Belief, Action graphs, MismatchNode | Visual verification of graphs, node interactions |
| **12** | Human review | Review queue, confirm/reject/edit actions, correction learning | Submit reviews, verify DB updates |
| **13** | Evaluation harness | 20+ test cases, metrics computation, eval dashboard | Run eval independently, verify metric calculations |
| **14** | Observability | Trace recording, trace viewer page, cost tracking | Verify traces recorded per stage, dashboard renders |
| **15** | Deployment + production checks | Dockerfile, security audit, final quality checks | End-to-end test with real inputs, no hard-coded results |

> [!IMPORTANT]
> Each phase will be verified before proceeding to the next. Phase boundaries are strict — no forward references to unbuilt components.

---

## Open Questions

> [!IMPORTANT]
> **Provider API keys**: Which AI providers do you have API keys for? The plan assumes access to at least two of: OpenAI, Google Gemini, Deepgram. If you only have one provider, the fallback strategy will use different models from the same provider instead.

> [!IMPORTANT]
> **Supabase vs local PostgreSQL**: Should we use Supabase (cloud-hosted) or a local PostgreSQL instance via Docker for development? The schema supports both, but connection setup differs.

> [!IMPORTANT]
> **File storage**: For hackathon scope, should uploaded files be stored on local disk, or do you want Supabase Storage / S3-compatible storage?

> [!NOTE]
> **Audio diarization**: Speaker identification from audio is challenging. The plan currently assumes speaker identity is provided as metadata or inferred from context. Full diarization can be added later.

> [!NOTE]
> **Scope of React Flow graphs**: The plan includes three separate graphs (Reality, Belief, Action). For the hackathon, should all three be implemented, or would Reality + Belief with a combined mismatch overlay be sufficient?
