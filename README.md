# Speech Translator

Voice-to-voice translation app: record or upload speech, transcribe it, translate the text, then generate speech in another language.

Last reviewed: 2026-05-21.

## Scope

The project should stay focused on the core translation loop:

1. Capture or upload audio.
2. Run speech-to-text.
3. Translate into the target language.
4. Generate target-language speech.
5. Show transcript, translation, and playable output audio.

Out of scope for the lean app:

- Auth, accounts, roles, JWT, OAuth.
- PostgreSQL, Alembic migrations, MinIO, S3-compatible storage.
- Long-lived session/job history by default.
- Extra cache layers unless profiling proves they are needed.
- Multi-page routing and admin dashboards before the core flow is stable.

## Target Structure

Domain-first layout. The translation **pipeline** is the product; `backend/` and `frontend/` are delivery channels that wrap it.

```text
speech-translator/
  README.md                 # this file
  pyproject.toml            # uv workspace (pipeline + backend)
  .env.example

  pipeline/                 # core domain — speech_translator package
  backend/                  # FastAPI delivery — speech_translator_api package
  frontend/                 # React + Vite SPA
  contracts/                # generated OpenAPI spec + TS client
  infra/                    # docker-compose, deploy assets
  docs/                     # TECHSTACK.md, IMPLEMENTATION_PROMPT.md, adr/
  scripts/                  # bootstrap.sh, gen-contracts.sh, dev.sh
```

See `docs/TECHSTACK.md` for the full tree, folder decisions, and what *not* to add.

## Recommended Runtime

- Node.js 24 LTS for frontend tooling.
- Python 3.12 for backend runtime and ML package compatibility.
- `uv` for Python dependency management (workspace mode).
- Docker Compose (in `infra/`) for `backend`, `frontend`, and optional `ollama`.

## Development Commands

Use these once the new layout is scaffolded (see `docs/IMPLEMENTATION_PROMPT.md` Step 0):

```bash
# One-time setup
./scripts/bootstrap.sh        # uv sync (root workspace) + npm install (frontend) + cp .env.example .env

# Backend (FastAPI)
uv run --package speech-translator-api uvicorn speech_translator_api.main:app --reload --host 0.0.0.0 --port 8000

# Frontend (React + Vite)
cd frontend && npm run dev

# Both in parallel
./scripts/dev.sh

# Regenerate FE/BE contract after changing HTTP schemas
./scripts/gen-contracts.sh
```

Expected local URLs:

- Frontend: http://localhost:5173
- API docs: http://localhost:8000/docs

## Provider Strategy

Start with the simplest working provider path, then keep local/offline providers as adapters behind the same pipeline interface.

- **File mode (default, v1)**: 3-step OpenAI pipeline — `gpt-4o-mini-transcribe` → `gpt-5.4-mini` → `gpt-4o-mini-tts`.
- **Live mode (optional, second milestone)**: single-call `gpt-realtime-translate` for browser mic → translated audio out, 70 input → 13 output languages.
- **Local path**: faster-whisper for ASR, Ollama with `qwen3:8b` for translation, and a local TTS engine only after language/license validation.

See `TECHSTACK.md` for the full provider matrix, model selection rationale, and the **Vietnamese TTS quality risk** (the product's primary risk if Vietnamese is a target output language).

Do not add persistence, authentication, or storage services until there is a concrete product need.
