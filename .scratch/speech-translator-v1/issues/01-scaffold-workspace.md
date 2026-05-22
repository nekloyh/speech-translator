# 01 — Scaffold workspace and tooling

Status: ready-for-agent
Type: AFK
Created: 2026-05-22

## Parent

`.scratch/speech-translator-v1/PRD.md`

## What to build

Clear out the legacy layout, create the domain-first directory tree the PRD calls for, and stand up the smallest possible runnable scaffold for both backend and frontend. After this slice, `uv sync` works at the workspace root, `npm install` works in `frontend/`, FastAPI responds 200 on `/health`, and the Vite dev server loads a placeholder page. No business logic yet.

Concretely:

- Delete `api/` and `web/` (legacy placeholders).
- Move long-form docs into `docs/`: `git mv TECHSTACK.md docs/TECHSTACK.md`, `git mv IMPLEMENTATION_PROMPT.md docs/IMPLEMENTATION_PROMPT.md`. Keep `README.md` at the root.
- Create the directory tree under `pipeline/`, `backend/`, `frontend/`, `contracts/`, `infra/`, `scripts/`, `docs/adr/`. Use `.gitkeep` files only where directories would otherwise be empty.
- Write the root `pyproject.toml` declaring the uv workspace (members: `pipeline`, `backend`).
- Write `pipeline/pyproject.toml` (package `speech-translator`, dependencies: `openai`, `httpx`, `pydantic`; optional dependency group `local` with `faster-whisper`, `ollama`).
- Write `backend/pyproject.toml` (package `speech-translator-api`, depends on `fastapi`, `uvicorn[standard]`, `pydantic-settings`, `python-json-logger`, and the workspace `speech-translator`).
- Write `backend/Dockerfile` (Python 3.12 slim base, copy + `uv sync`, run uvicorn).
- Write `frontend/package.json`, `frontend/vite.config.ts`, `frontend/tsconfig.json`, `frontend/index.html` for a minimal React 19 + Vite 8 + TS 6 app. Pin `openapi-typescript` as a dev dependency.
- Write `frontend/Dockerfile` (Node 24 base, build static assets).
- Write `infra/docker-compose.yml` with `backend` and `frontend` services (no `ollama` yet).
- Write `scripts/bootstrap.sh`, `scripts/dev.sh`, `scripts/gen-contracts.sh` as one-line glue.
- Write `docs/adr/0001-domain-first-layout.md` — one page capturing why `pipeline/` sits at the root rather than the typical flat `backend/frontend` layout.
- Write a placeholder `pipeline/src/speech_translator/__init__.py`, `backend/src/speech_translator_api/main.py` with a FastAPI app that responds 200 on `/health` (returning `{"status": "ok"}`), and `frontend/src/main.tsx` + `frontend/src/app/App.tsx` rendering a "Speech Translator" h1.

## Acceptance criteria

- [ ] `api/` and `web/` directories are deleted from the working tree.
- [ ] `TECHSTACK.md` and `IMPLEMENTATION_PROMPT.md` live under `docs/`; `README.md` stays at root.
- [ ] `docs/adr/0001-domain-first-layout.md` exists and explains the layout decision.
- [ ] `uv sync` at the repo root succeeds and installs `pipeline` + `backend` into one `.venv`.
- [ ] `uv run --package speech-translator-api uvicorn speech_translator_api.main:app --host 0.0.0.0 --port 8000` starts the backend and `GET http://localhost:8000/health` returns `200 {"status": "ok"}`.
- [ ] `cd frontend && npm install && npm run dev` starts Vite at `http://localhost:5173` and renders a placeholder page with no console errors.
- [ ] `./scripts/dev.sh` starts backend + frontend together.
- [ ] `./scripts/bootstrap.sh` performs `uv sync` + `npm install` + `cp .env.example .env` idempotently.
- [ ] All new files at the repo root and under `docs/`, `.scratch/`, `pipeline/`, `backend/`, `frontend/`, `contracts/`, `infra/`, `scripts/` are tracked by git (no surprises from `.gitignore`).
- [ ] No reference to PostgreSQL, MinIO, JWT, sessions, or background jobs appears anywhere in the new scaffold.

## Blocked by

None — can start immediately.
