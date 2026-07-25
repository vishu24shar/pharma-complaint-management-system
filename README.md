# Pharma Complaint Management System (PCMS)

An AI-powered customer complaint management system for pharmaceutical
manufacturing. Complaints submitted through the UI are automatically
analyzed by a LangGraph agent that summarizes the issue, classifies its
risk, checks for duplicate/related complaints, and recommends a CAPA
(Corrective and Preventive Action).

## Table of contents

- [Overview](#overview)
- [Tech stack](#tech-stack)
- [Architecture](#architecture)
- [AI pipeline (LangGraph)](#ai-pipeline-langgraph)
- [Project structure](#project-structure)
- [Setup](#setup)
  - [Option A: Docker Compose (recommended)](#option-a-docker-compose-recommended)
  - [Option B: Run services manually](#option-b-run-services-manually)
- [Environment variables](#environment-variables)
- [Seeding demo data](#seeding-demo-data)
- [API reference](#api-reference)
- [Frontend workflow](#frontend-workflow)
- [Known limitations](#known-limitations)

## Overview

Pharmaceutical manufacturers receive customer complaints through many
channels (customers, healthcare professionals, regulators, internal QA).
Each complaint has to be triaged, checked against prior complaints,
risk-assessed, and routed to a CAPA process — all under regulatory
scrutiny. PCMS digitizes that workflow and layers AI assistance on top
of it, while keeping a human reviewer in the loop for every AI output.

When a complaint is submitted:

1. It's saved immediately and shows up in the complaint list as
   `pending` AI analysis.
2. A background task kicks off a LangGraph agent that embeds the
   complaint, checks it against recent history for duplicates,
   classifies its risk, summarizes it, and drafts a CAPA
   recommendation.
3. The UI polls the complaint every few seconds while analysis is
   running and updates automatically once it completes.
4. A QA reviewer can confirm/dismiss detected duplicates and accept
   (or write their own) CAPA action from the complaint detail page.

## Tech stack

| Layer | Technology |
|---|---|
| Frontend | React 18, Redux Toolkit + RTK Query, React Router, Google Inter (via `@fontsource/inter`) |
| Backend | FastAPI, SQLAlchemy 2.0, Pydantic Settings |
| AI orchestration | LangGraph |
| LLMs | Groq — `gemma2-9b-it` (fast tasks: risk classification, summarization), `llama-3.3-70b-versatile` (complex task: CAPA recommendation) |
| Embeddings | `sentence-transformers` (`all-MiniLM-L6-v2`, 384-dim) |
| Database | PostgreSQL 16 with the `pgvector` extension |
| Containerization | Docker, Docker Compose |

## Architecture

```
┌─────────────┐      REST (JSON)      ┌──────────────┐
│   React SPA │ ───────────────────▶ │   FastAPI    │
│  (Redux/RTK │ ◀─────────────────── │   backend    │
│    Query)   │                       └──────┬───────┘
└─────────────┘                              │
                                              │ background task
                                              ▼
                                     ┌──────────────────┐
                                     │  LangGraph agent  │
                                     │  (complaint_agent) │
                                     └────────┬───────────┘
                                              │
                                ┌─────────────┼─────────────┐
                                ▼             ▼             ▼
                          Groq (LLMs)   sentence-        PostgreSQL
                          gemma2-9b-it  transformers      + pgvector
                          llama-3.3-70b (local embed)
```

- The API creates a complaint row synchronously and returns immediately
  (`ai_analysis_status: pending`), then schedules the LangGraph run as
  a FastAPI `BackgroundTasks` job. This keeps complaint submission fast
  even though the AI pipeline can take several seconds.
- The frontend has no separate "AI service" call — it just polls
  `GET /complaints/{id}` and reads the `ai_*` fields once they're
  populated.

## AI pipeline (LangGraph)

`backend/app/ai/graph.py` defines a linear `StateGraph` over a typed
`ComplaintAnalysisState` (see `backend/app/ai/state.py`):

```
embed_complaint → find_duplicates → classify_risk → summarize_complaint → recommend_capa → persist_results
```

| Node | What it does | Model / tool |
|---|---|---|
| `embed_complaint` | Embeds product name, lot/batch, and description into a 384-dim vector | `sentence-transformers` (local, no LLM call) |
| `find_duplicates` | Rule-based match (same product + batch/lot within 90 days) **and** semantic match (pgvector cosine distance ≥ 0.75 on the embedding) | pgvector |
| `classify_risk` | Classifies risk as `low / medium / high / critical` with factors, regulatory flags, and rationale | Groq `gemma2-9b-it` |
| `summarize_complaint` | Writes a 3–5 sentence QA-reviewer summary | Groq `gemma2-9b-it` |
| `recommend_capa` | Pulls CAPA history from similar past complaints (found in `find_duplicates`) into the prompt, then drafts root cause / corrective action / preventive action / suggested owner | Groq `llama-3.3-70b-versatile` |
| `persist_results` | Writes everything back to Postgres, dedupes duplicate records, creates a `CAPARecord`, and logs to the complaint timeline + audit log | — |

Every LLM node has a safe fallback (e.g. default "medium" risk, or the
raw complaint description truncated to 500 chars as the summary) if the
Groq call fails or returns malformed JSON, so one bad LLM response
doesn't break the whole pipeline — the complaint is still marked
`completed_with_errors` rather than left in limbo.

All AI outputs are advisory: the UI displays a persistent note that
"AI-assisted analysis requires review by a qualified person. Not for
auto-closure," and CAPA/duplicate actions require an explicit human
click (Accept / Confirm / Dismiss) before they affect complaint status.

## Project structure

```
pharma-complaint-system/
├── backend/
│   ├── app/
│   │   ├── ai/
│   │   │   ├── graph.py          # LangGraph pipeline definition
│   │   │   ├── state.py          # Typed agent state
│   │   │   ├── llm.py            # Groq model factory (fast/complex)
│   │   │   ├── embedder.py       # sentence-transformers wrapper
│   │   │   └── nodes/            # embed, duplicates, risk, summary, capa, persist
│   │   ├── api/routes/           # complaints.py, ai.py
│   │   ├── models/complaint.py   # SQLAlchemy models (Complaint, CAPARecord, etc.)
│   │   ├── schemas/complaint.py  # Pydantic request/response schemas
│   │   ├── services/             # complaint_service.py, ai_service.py
│   │   ├── config.py             # Settings (env-driven)
│   │   ├── database.py           # Engine, session, pgvector extension setup
│   │   └── main.py               # FastAPI app + router registration
│   ├── scripts/seed_complaints.py
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── api/complaintsApi.js  # RTK Query endpoints
│   │   ├── app/store.js          # Redux store
│   │   ├── features/
│   │   │   ├── dashboard/Dashboard.jsx
│   │   │   ├── complaints/       # List, Form, Detail
│   │   │   ├── ai/AIAnalysisPanel.jsx
│   │   │   └── ui/uiSlice.js     # Local UI state (active tab, sidebar)
│   │   └── components/           # Layout, Sidebar, RiskBadge
│   ├── package.json
│   └── Dockerfile
├── docker-compose.yml
├── .env.example
└── .gitignore
```

## Setup

### Prerequisites

- A free [Groq API key](https://console.groq.com/keys)
- Docker + Docker Compose **or** Python 3.11+ and Node.js 20+ if running
  services manually

### Option A: Docker Compose (recommended)

```bash
git clone <this-repo-url>
cd pharma-complaint-system

cp .env.example .env
# then edit .env and set GROQ_API_KEY=<your key>

docker compose up --build
```

This starts three services:

- `db` — Postgres 16 with pgvector, on `localhost:5432`
- `backend` — FastAPI on `localhost:8000` (docs at `/docs`)
- `frontend` — Vite dev server on `localhost:5173`

Once containers are healthy, open **http://localhost:5173**.

To load sample complaints:

```bash
docker compose exec backend python scripts/seed_complaints.py
```

### Option B: Run services manually

**Database**

```bash
docker run -d --name pcms-db -p 5432:5432 \
  -e POSTGRES_USER=pcms -e POSTGRES_PASSWORD=pcms -e POSTGRES_DB=complaints \
  pgvector/pgvector:pg16
```

**Backend**

```bash
cd backend
python -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp ../.env.example ../.env   # edit GROQ_API_KEY, and set DATABASE_URL to localhost
uvicorn app.main:app --reload --port 8000
```

**Frontend**

```bash
cd frontend
npm install
npm run dev
```

The frontend expects the API at `http://localhost:8000/api/v1` by
default (see `VITE_API_BASE_URL` below).

## Environment variables

Set these in a `.env` file at the project root (see `.env.example`):

| Variable | Description | Default |
|---|---|---|
| `DATABASE_URL` | Postgres connection string | `postgresql://pcms:pcms@localhost:5432/complaints` |
| `GROQ_API_KEY` | Your Groq API key — **required** for AI analysis to work | *(empty)* |
| `GROQ_MODEL_FAST` | Model used for risk classification & summarization | `gemma2-9b-it` |
| `GROQ_MODEL_COMPLEX` | Model used for CAPA recommendation | `llama-3.3-70b-versatile` |
| `JWT_SECRET` | Reserved for future auth (not currently enforced) | *(placeholder)* |
| `CORS_ORIGINS` | Comma-separated list of allowed frontend origins | `http://localhost:5173` |
| `VITE_API_BASE_URL` | API base URL the frontend calls | `http://localhost:8000/api/v1` |

## Seeding demo data

```bash
python backend/scripts/seed_complaints.py
```

Adds two sample complaints (a discolored-tablet quality complaint and a
damaged blister-pack packaging complaint) so the dashboard and list
views aren't empty on first run. The script is idempotent — it skips
seeding if complaints already exist.

For a fuller demo, submit a few complaints through the UI using the
same product/lot/batch combination to see duplicate detection fire,
and try varying severity/description language (e.g. mentioning patient
harm) to see the risk classifier respond differently.

## API reference

Base path: `/api/v1`

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/complaints` | List complaints (filter by `status`, `risk_level`; paginated) |
| `POST` | `/complaints` | Create a complaint; schedules AI analysis in the background |
| `GET` | `/complaints/{id}` | Get a complaint with duplicates, CAPA records, and timeline |
| `PATCH` | `/complaints/{id}` | Update status/severity |
| `GET` | `/complaints/{id}/duplicates` | List detected duplicates |
| `POST` | `/complaints/{id}/duplicates/{dup_id}/review` | Confirm or dismiss a detected duplicate |
| `POST` | `/complaints/{id}/capa` | Create a CAPA record, or accept the AI-recommended one |
| `POST` | `/complaints/{id}/analyze` | Re-run the LangGraph pipeline on demand |
| `GET` | `/dashboard/metrics` | Aggregate counts by status/risk for the dashboard |
| `GET` | `/health` | Health check |

Interactive Swagger docs are available at `http://localhost:8000/docs`
once the backend is running.

## Frontend workflow

1. **Dashboard** — total/open/high-risk/pending-analysis counters, plus
   breakdowns by status and risk level.
2. **Complaints list** — sortable table with AI risk badge and AI
   analysis status per row.
3. **New Complaint form** — captures source, product/lot/batch,
   complaint type, severity, and description; submitting routes
   straight to the complaint's detail page.
4. **Complaint detail** — tabbed view:
   - **Details** — the raw complaint record.
   - **AI Analysis** — live-polled summary, risk classification with
     rationale/factors/regulatory flags, duplicate list with
     confirm/dismiss actions, and the CAPA recommendation with an
     "Accept AI CAPA Recommendation" button.
   - **Timeline** — full audit trail (creation, status changes, AI
     analysis completion).

## Known limitations

- No authentication is enforced yet (`JWT_SECRET` is defined but unused) —
  fine for a local demo, not for production use.
- Schema is created via `Base.metadata.create_all()` at startup rather
  than versioned Alembic migrations.
- Duplicate/semantic search re-scans the table on every analysis run;
  for very large complaint volumes you'd want an ANN index
  (e.g. `ivfflat`/`hnsw` on the pgvector column) rather than a plain
  ORDER BY.
- OCR/document parsing of uploaded complaint PDFs or emails is not
  implemented — complaints are entered as structured form data.
