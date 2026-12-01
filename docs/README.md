# CodePulse documentation

The [project README](../README.md) covers features, local setup, testing and deployment. This directory holds guides that need more detail:

- [AI Coach](AI_COACH.md): deterministic recommendations, Gemini features, quotas, model checks and troubleshooting.
- [Backend architecture](../backend/docs/SYSTEM_ARCHITECTURE.md): design notes for the layered API. Sections describing future integrations are proposals, not deployed features.
- [API specification](../backend/docs/API_SPECIFICATION.md): endpoint design reference; the running FastAPI OpenAPI page at `/docs` is the source of truth for current request and response schemas.
- [Database design](../backend/docs/DATABASE_DESIGN.md): schema concepts. Alembic migrations and SQLAlchemy models define the implemented schema.
- [Data synchronization](../backend/docs/DATA_SYNC_STRATEGY.md): synchronization design and implementation notes.
- [AI Coach persistence and feedback](../backend/docs/AI_COACH_STAGE4.md): cache, rate limits, observability and feedback details.
- [Project overview](../backend/docs/PROJECT_OVERVIEW.md): early goals and roadmap; proposed platforms and features are identified separately from current support.
- [Evaluation harness](../backend/evals/README.md): offline candidate evaluation and optional Gemini agent evaluation.

The backend design documents retain historical proposals for context. For current behavior, check the application code, migrations and the project README before relying on a design example.
