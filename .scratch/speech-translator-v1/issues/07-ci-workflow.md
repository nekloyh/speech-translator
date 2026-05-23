# 07 — CI workflow

Status: ready-for-agent
Type: AFK
Created: 2026-05-22

## Parent

`.scratch/speech-translator-v1/PRD.md`

## What to build

Replace the previously-deleted legacy CI workflow with a fresh GitHub Actions workflow that runs the v1 test suites against the new layout. Optional: only build this when you actually want CI back; the previous `.github/workflows/ci.yml` was deleted deliberately.

- **Workflow file** — a new `.github/workflows/ci.yml` triggered on push to `main` and on pull requests targeting `main`.
- **Backend / pipeline test job** — Ubuntu runner, Python 3.12, install `uv`, `uv sync`, run `pytest pipeline/tests/ backend/tests/` with env `ASR_PROVIDER=fake MT_PROVIDER=fake TTS_PROVIDER=fake`. No `OPENAI_API_KEY`, no Postgres, no MinIO.
- **Frontend test job** — Ubuntu runner, Node 24, `cd frontend && npm ci && npm run typecheck && npm test` (Vitest). No Playwright in this job.
- **Playwright smoke job** — Ubuntu runner with both Python and Node, `uv sync` + `npm ci`, install Playwright browsers, run `npx playwright test` against a backend booted with `*_PROVIDER=fake`. Cache Playwright browsers between runs.
- **Docker build job** — build `backend/Dockerfile` and `frontend/Dockerfile` to verify they still build cleanly; do not push images. Cache layers.
- **No secrets required.** All jobs run against fakes. The legacy `DATABASE_URL`, `SECRET_KEY`, and `USE_LOCAL_MODELS` env vars must not appear anywhere in the new workflow.

If you decide CI is not wanted yet, close this issue with `Status: wontfix` and a note explaining the reasoning.

## Acceptance criteria

- [ ] `.github/workflows/ci.yml` exists and is valid YAML; `gh workflow view ci` shows it.
- [ ] All jobs pass on the first push after this slice merges.
- [ ] No job references `DATABASE_URL`, `SECRET_KEY`, `USE_LOCAL_MODELS`, `POSTGRES_*`, or `MINIO_*`.
- [ ] No job hits the real OpenAI API; tests run with `*_PROVIDER=fake`.
- [ ] Python is 3.12, Node is 24, `uv` is the Python dependency manager, `npm ci` is used in the frontend.
- [ ] Docker builds for `backend/` and `frontend/` succeed without pushing.

## Blocked by

- `02-fake-provider-tracer-bullet.md`
