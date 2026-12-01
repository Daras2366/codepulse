# CodePulse

[![CI](https://github.com/Daras2366/codepulse/actions/workflows/ci.yml/badge.svg)](https://github.com/Daras2366/codepulse/actions/workflows/ci.yml)

**Track your coding progress. Understand your weaknesses. Practice with a plan.**

CodePulse is a full-stack competitive programming analytics platform that consolidates coding activity from LeetCode and Codeforces into a unified dashboard. It combines structured performance analytics with a personalized AI coach to help developers identify weak topics, monitor consistency, and choose relevant problems for their next practice session.

Built with React, TypeScript, FastAPI, PostgreSQL, and Google Gemini.

## Table of contents

- [Features](#features)
- [Platform support](#platform-support)
- [Architecture](#architecture)
- [AI Coach](#ai-coach)
- [Technology stack](#technology-stack)
- [Getting started](#getting-started)
- [API overview](#api-overview)
- [Testing and evaluation](#testing-and-evaluation)
- [Continuous integration](#continuous-integration)
- [Deployment](#deployment)
- [Repository structure](#repository-structure)
- [Limitations and future work](#limitations-and-future-work)

## Features

| Module | Capabilities |
| --- | --- |
| Dashboard | Unified progress overview, platform summaries, solved counts, activity and rating visualizations |
| Platform profiles | Connect coding handles and synchronize supported platform data independently |
| Analytics | Rating progression, topic breakdown, difficulty distribution, submission activity and performance profiles |
| AI Coach | Personalized problem recommendations, contextual streaming chat and study plans |
| Goals | Create, update and track practice goals with calculated progress |
| Contests | Contest records, participation history and upcoming-contest information where available |
| Achievements | Achievement definitions and user-specific progress recognition |
| Authentication | Registration, login, JWT bearer authentication and protected user resources |

### Typical user journey

1. Create an account and sign in.
2. Add a LeetCode or Codeforces handle from the Platforms page.
3. Synchronize the profile to import available activity and statistics.
4. Explore the dashboard and analytics to understand progress across topics and difficulty levels.
5. Set practice goals and track achievements.
6. Request AI Coach recommendations or ask a question about your performance.
7. Synchronize again after practicing to refresh the available data.

## Platform support

| Platform | Status |
| --- | --- |
| LeetCode | Implemented synchronization |
| Codeforces | Implemented synchronization |
| CodeChef | Reserved in the platform architecture; synchronization not implemented |
| AtCoder | Reserved in the platform architecture; synchronization not implemented |

The platform model is extensible, but the current synchronization router only supports LeetCode and Codeforces. Available historical data varies by platform and public API limitations.

## Architecture

```mermaid
flowchart TD
    U[User] --> F[React + TypeScript frontend]
    F -->|REST API / JWT| A[FastAPI routers]
    A --> S[Service layer]
    S --> R[Repository layer]
    R --> DB[(PostgreSQL)]
    S --> I[Platform integration clients]
    I --> LC[LeetCode]
    I --> CF[Codeforces]
    S --> C[Performance analysis and AI Coach]
    C --> R
    C --> G[Google Gemini API]
```

### Backend design

- **Routers:** HTTP endpoints, request validation and authentication dependencies.
- **Services:** Synchronization, analytics, goal calculations and recommendation business logic.
- **Repositories:** Database access and reusable queries, separated from application logic.
- **Models and schemas:** SQLAlchemy ORM entities and Pydantic request/response contracts.
- **Integrations:** Platform-specific clients that isolate external API behavior.
- **Migrations:** Alembic manages database schema evolution.

The data model includes users, platform profiles, problems, submissions, topics, rating history, contests, goals, achievements and AI Coach records. User ownership checks protect profile-specific resources.

### Data synchronization

Platform-specific clients retrieve available coding activity. Synchronization services map external records to the shared data model, persist them through repositories and refresh the statistics used by dashboard and analytics endpoints. The frontend invalidates relevant TanStack Query caches after successful synchronization.

Codeforces submission import depth is configurable. LeetCode public profile statistics and locally stored submission history may cover different time ranges, so aggregate counts and historical charts should not be treated as interchangeable.

## AI Coach

CodePulse uses a hybrid approach: deterministic analytics provide the factual foundation, while Gemini adds contextual explanations and tool-assisted recommendations. It does not train a custom machine learning model.

```mermaid
flowchart TD
    A[Synced user activity] --> B[Performance analyzer]
    B --> C[Topic strengths, difficulty and consistency]
    C --> D[Candidate ranking and recommendation tools]
    D --> E[Gemini tool-calling agent]
    E --> F[Structured response validation]
    F --> G[Verified recommendations and explanations]
    G --> H[User feedback and study planning]
```

### Performance analysis and ranking

The backend calculates performance information from stored data instead of asking the language model to invent statistics. Candidate ranking considers topic fit, difficulty suitability, topic staleness, recent failure patterns and solvability. Diversity selection helps avoid overly repetitive problem lists.

### Agent and chat

- The recommendation agent can call backend tools to retrieve user-specific context and search the available problem catalog.
- Structured recommendations are parsed and verified against stored problem records.
- Streaming chat delivers incremental responses using Gemini's streaming generation interface.
- Study plans and contest information provide additional practice-planning context.
- Feedback supports solved, skipped, thumbs-up and thumbs-down actions; eligible accepted submissions can automatically mark matching recommendations as solved.

### Reliability and cost control

| Mechanism | Purpose |
| --- | --- |
| PostgreSQL-backed request budget | Atomically tracks Gemini attempts across workers and restarts |
| Recommendation cache | Reuses successful validated responses for a configurable TTL (24 hours by default) |
| Cache fingerprint | Includes user activity, active goals, model and prompt version to distinguish changed inputs |
| Generation locking | Reduces duplicate concurrent generation for the same fingerprint |
| Bounded retry and optional fallback | Handles eligible transient provider errors without unlimited retries |
| Per-user rate limits | Limits expensive coach requests; these limits are process-local |
| Observability | Records available latency, token usage, model, tool names, cache hits and error categories |

The AI coach requires a compatible Gemini model and valid API credentials. Provider availability and quotas can affect response generation.

## Technology stack

| Layer | Technologies |
| --- | --- |
| Frontend | React, TypeScript, Vite, TanStack Start, TanStack Router, TanStack Query |
| UI | Tailwind CSS, Radix UI, Lucide, Recharts |
| Backend | Python, FastAPI, Pydantic, Uvicorn, HTTPX |
| Database | PostgreSQL, SQLAlchemy, Alembic |
| Authentication | JWT, Argon2 password hashing (legacy bcrypt verification supported) |
| AI | Google Gemini API, Google Gen AI SDK, tool calling, structured responses |
| Quality | pytest, offline recommendation evaluation harness, ESLint, Prettier |

## Getting started

### Prerequisites

- Python 3.11 or newer recommended (use a version compatible with the pinned dependencies)
- Node.js 22.12+ recommended, with npm
- A PostgreSQL database (local or hosted)
- A Gemini API key for AI Coach generation

### 1. Clone the repository

```bash
git clone https://github.com/Daras2366/codepulse.git
cd codepulse
```

If the repository has been renamed, use its current clone URL instead.

### 2. Configure and start the backend

```bash
cd backend
python -m venv .venv
```

Activate the environment:

```bash
# macOS / Linux
source .venv/bin/activate

# Windows PowerShell
.venv\Scripts\Activate.ps1
```

```bash
pip install -r requirements.txt
# macOS / Linux
cp .env.example .env
# Windows PowerShell: Copy-Item .env.example .env
```

Edit `backend/.env` with your actual database credentials and a secure random signing key:

```dotenv
DATABASE_URL=postgresql://user:password@localhost:5432/codepulse
SECRET_KEY=replace-with-a-long-random-value
ALGORITHM=HS256
FRONTEND_URL=http://localhost:5173
GEMINI_API_KEY=
GEMINI_MODEL=
```

Generate a signing key with `python -c "import secrets; print(secrets.token_hex(32))"`. Never commit the resulting `.env` file. Create the PostgreSQL database before running migrations.

```bash
alembic upgrade head
uvicorn app.main:app --reload --port 8000
```

- API: http://127.0.0.1:8000
- Swagger UI: http://127.0.0.1:8000/docs
- Health endpoint: http://127.0.0.1:8000/health

### 3. Configure and start the frontend

In a separate terminal, from the repository root:

```bash
cd frontend
npm ci
```

Copy [`frontend/.env.example`](frontend/.env.example) to `frontend/.env.local` (or set the variable in your shell):

```dotenv
VITE_API_BASE_URL=http://127.0.0.1:8000
```

```bash
npm run dev
```

Open the local address printed by Vite (normally http://localhost:5173).

### 4. Enable AI Coach

Obtain a key from [Google AI Studio](https://aistudio.google.com/app/apikey) and add it to the backend environment. From `backend/`, list available models and probe a candidate model:

```bash
python scripts/test_gemini_models.py --list
python scripts/test_gemini_models.py --models MODEL_ID --capabilities text stream tools structured interactions
```

Set `GEMINI_MODEL` to a compatible identifier and restart the backend. Set `GEMINI_FALLBACK_MODEL` only if a secondary model has passed the relevant capability checks. Probes consume API quota; compatibility is not a guarantee of capacity.

See the [AI Coach guide](docs/AI_COACH.md) for additional configuration and the [documentation index](docs/README.md) for backend design references.

### Configuration reference

| Backend variable | Purpose / default |
| --- | --- |
| `DATABASE_URL` | PostgreSQL connection string (required) |
| `SECRET_KEY` | JWT signing secret (required) |
| `ALGORITHM` | JWT signing algorithm; example `HS256` |
| `FRONTEND_URL` | Allowed frontend origin; default `http://localhost:5173` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Access token lifetime; 60 |
| `CODEFORCES_SUBMISSION_LIMIT` | Maximum submissions per sync; 1000 |
| `CODEFORCES_SUBMISSION_PAGE_SIZE` | Submissions per Codeforces page; 100 |
| `GEMINI_API_KEY` | AI provider credential |
| `GEMINI_MODEL` / `GEMINI_FALLBACK_MODEL` | Verified primary / optional fallback model |
| `GEMINI_TIMEOUT_SECONDS` | Provider timeout; 30 |
| `GEMINI_MAX_RETRIES` | Retry limit; 1 |
| `GEMINI_RETRY_BASE_DELAY_SECONDS` / `GEMINI_RETRY_MAX_DELAY_SECONDS` | Exponential backoff bounds; 0.5 / 8 |
| `GEMINI_REQUESTS_PER_MINUTE` | Global attempt budget; 5 |
| `GEMINI_REQUESTS_PER_DAY` | Global attempt budget; 20 |
| `AI_COACH_RECOMMEND_CACHE_TTL_SECONDS` | Recommendation cache TTL; 86400 |
| `AI_COACH_RECOMMEND_RATE_LIMIT` | Per-user recommendation request limit; 20 |
| `AI_COACH_CHAT_RATE_LIMIT` | Per-user chat request limit; 60 |
| `AI_COACH_RATE_LIMIT_WINDOW_SECONDS` | Rate-limit window; 3600 |

Frontend: `VITE_API_BASE_URL` specifies the backend URL. Never put private API keys or database credentials in `VITE_` variables, which can be exposed to the browser.

## API overview

Selected endpoints (see Swagger UI for complete schemas and request bodies):

| Method | Endpoint | Purpose |
| --- | --- | --- |
| POST | `/auth/register` | Register a user |
| POST | `/auth/login` | Authenticate and receive a token |
| GET | `/users/me` | Current user |
| GET | `/platform-profiles/me` | Connected profiles |
| POST | `/sync/{platform}/{profile_id}` | Synchronize a supported platform |
| GET | `/dashboard/aggregate` | Combined dashboard |
| GET | `/analytics/performance` | Performance profile |
| GET | `/analytics/aggregate/topic-breakdown` | Topic analytics |
| GET | `/analytics/aggregate/rating-progression` | Rating analytics |
| GET / POST | `/goals/` | List or create goals |
| GET | `/achievements/me` | User achievements |
| GET | `/recommendations` | Deterministic recommendations |
| POST | `/ai-coach/recommend` | Agent-generated recommendations |
| POST | `/ai-coach/chat/stream` | Streaming AI chat |
| GET | `/ai-coach/study-plan` | Personalized study plan |
| POST | `/ai-coach/feedback` | Recommendation feedback |
| GET | `/health` | Basic service health |

Protected endpoints use `Authorization: Bearer <access_token>`.

## Testing and evaluation

### Backend tests

From `backend/`, with the environment configured:

```bash
pip install pytest
python -m pytest
```

The repository contains tests for authentication, ownership checks, synchronization, analytics, goals, migrations, recommendation ranking, structured outputs, feedback, caching, rate limits and provider failure handling. Use a dedicated test database when running database-related checks.

### Offline recommendation evaluation

The evaluation harness uses seeded synthetic user profiles and a problem catalog in an in-memory SQLite database. Candidate-mode evaluation does not require a Gemini API call:

```bash
python -m evals.run_eval --mode candidates --out evals/results/local-run.json
```

Metrics include grounding rate, unsolved rate, weak-topic coverage, difficulty fit and topic diversity. Agent-mode evaluation requires real Gemini credentials and consumes quota. See [evaluation documentation](backend/evals/README.md).

### Frontend checks

From `frontend/`:

```bash
npm run lint
npm run build
```

## Continuous integration

[GitHub Actions](.github/workflows/ci.yml) runs on pushes and pull requests to `main`, and can be started manually. The frontend job installs the lockfile with `npm ci`, checks TypeScript and ESLint, then builds the TanStack Start app. There is no frontend automated test script in the current package. The backend job checks Alembic heads and runs the pytest suite with an isolated SQLite URL, placeholder settings, and the existing mocked provider and platform clients. It does not use Neon or a real Gemini key. Full PostgreSQL migration deployment is verified separately when applying migrations to a deployment database.

Run the same checks locally from the repository root:

```bash
cd frontend
npm ci
npx tsc --noEmit
npm run lint
npm run build
```

For the backend, install `backend/requirements-dev.txt` alongside the application requirements, then set `DATABASE_URL=sqlite://`, a throwaway `SECRET_KEY`, `ALGORITHM=HS256`, `DEBUG=false`, and empty Gemini credentials before running `python -m alembic heads` and `python -m pytest -q -p no:cacheprovider` from `backend/`. The default pytest suite uses in-memory SQLite and mocks; live evaluation scripts and diagnostic API probes are not part of CI because they consume external API quota.

## Deployment

A suitable hosting arrangement is Vercel for the frontend, Render for the FastAPI backend and Neon for PostgreSQL.

1. Create a PostgreSQL database and set its connection string as the backend `DATABASE_URL` (retain required SSL parameters).
2. Configure the backend service with root directory `backend`, build command `pip install -r requirements.txt`, and start command `uvicorn app.main:app --host 0.0.0.0 --port $PORT`.
3. Apply `alembic upgrade head` against the deployment database before serving the updated application.
4. Set the backend secrets and Gemini settings in the hosting environment; set `FRONTEND_URL` to the deployed frontend origin.
5. Configure the frontend project with root directory `frontend`, the repository's TanStack Start/Vite/Nitro build (`npm run build`), and `VITE_API_BASE_URL` pointing to the deployed backend. Use the hosting provider's compatible Nitro/TanStack Start deployment configuration rather than assuming a static-only Vite build.
6. Redeploy after environment changes and verify login, sync, analytics and AI Coach behavior.

A sleeping backend instance may cause cold-start delays. AI availability also depends on provider quota and model compatibility.

## Repository structure

```text
codepulse/
├── backend/
│   ├── app/
│   │   ├── core/           # Configuration, security, database and rate limits
│   │   ├── integrations/   # External coding-platform clients
│   │   ├── models/         # SQLAlchemy entities
│   │   ├── repositories/   # Data-access layer
│   │   ├── routers/        # FastAPI endpoints
│   │   ├── schemas/        # Request and response validation
│   │   ├── services/       # Sync, analytics and AI Coach logic
│   │   └── main.py
│   ├── alembic/            # Schema migrations
│   ├── docs/               # Backend architecture documentation
│   ├── evals/              # Recommendation evaluation harness
│   ├── scripts/            # Diagnostics and maintenance utilities
│   ├── tests/              # Backend test suite
│   ├── .env.example
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── api/            # Typed API clients
│   │   ├── components/     # Reusable UI and dashboard components
│   │   ├── contexts/       # Authentication context
│   │   ├── hooks/          # Data fetching and application hooks
│   │   ├── lib/            # Shared utilities
│   │   └── routes/         # Application pages
│   ├── .env.example        # Public frontend API URL example
│   └── package.json
├── docs/                  # Documentation index and AI Coach guide
└── README.md
```

## Limitations and future work

- CodeChef and AtCoder synchronization are not implemented in the current router.
- Public platform APIs may expose incomplete historical submission and topic data.
- AI recommendations depend on available user history, the stored problem catalog and provider availability; they are guidance, not guaranteed learning outcomes.
- Per-user rate limiting is currently process-local; a distributed limiter would improve multi-worker enforcement.
- Future improvements could include deeper historical imports, additional platform integrations and expanded recommendation evaluations.

---

CodePulse is a personal software engineering project exploring competitive programming analytics, data integration and grounded AI-assisted learning.
