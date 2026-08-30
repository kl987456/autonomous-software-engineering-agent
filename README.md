# ForgeGuard — Software Engineering Agent

An autonomous, human-governed engineering team: a risk supervisor delegates repository analysis, planning, patch proposal, test proposal, and code review, with bounded revision and a durable approval boundary. It intentionally **does not execute untrusted code or modify repositories** before an approved isolated-worker integration exists.

```mermaid
flowchart LR
 UI[Next.js console] -->|JWT| API[FastAPI control plane]
 API --> A[Issue + repository analyzer] --> P[Planner] --> D[Patch proposal] --> T[Test proposal] --> V[Reviewer] --> H{Human approval}
 API -. metadata .-> PG[(PostgreSQL)]
 API -. jobs/cache .-> RD[(Redis)]
 H -. future explicit handoff .-> S[Disposable isolated worker]
 S -. no network / no secrets / quotas .-> G[GitHub adapter]
```

## Run locally

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
pip install -e ".[dev]"
uvicorn backend.main:app --reload
pytest
```

Then `cd frontend`, `npm install`, `npm run dev`, and open `http://localhost:3000`. The demo UI uses `reviewer` / `reviewer-demo-password`. API docs are at `http://localhost:8000/docs`.

For containers, copy `.env.example` to `.env`, replace `SECRET_KEY`, then run `docker compose up --build`.

## Production boundaries

`MOCK_MODE=true` is the safe default. OpenAI and GitHub environment variables are reserved for explicit provider adapters and are never silently called. PostgreSQL and Redis are provisioned as the target topology; the MVP uses an in-memory run store for fast local evaluation. Replace it with async SQLAlchemy persistence and a Redis-backed queue before scaling beyond one API instance.

Tests cover auth, workflow artifacts, approval, and path traversal. `evals/` checks review-package completeness. Recommended CI adds Ruff, dependency/container scans, frontend typecheck/build, and an end-to-end approval test. Read [SECURITY.md](SECURITY.md) before adding execution.
