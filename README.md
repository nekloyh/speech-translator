# Speech Translator

Speech translation app: type text by default, or upload speech for transcription, translation, and generated speech in another language.

Last reviewed: 2026-05-22.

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

Adapters are selected per stage, not per pipeline. `ASR_PROVIDER`, `MT_PROVIDER`, and `TTS_PROVIDER` each pick from `openai | local | fake` independently, so the eventual migration to self-hosted models can swap one stage at a time.

- **v1 default**: 3-step OpenAI file-mode pipeline — `gpt-4o-mini-transcribe` → `gpt-5.4-nano` → `gpt-4o-mini-tts`. Cheap-tier defaults; upgrade the translation model only if quality is the bottleneck.
- **Local path (incremental)**: faster-whisper for ASR, Ollama with `qwen3:8b` for translation, local TTS only after per-language quality validation. Long-term destination is self-hosted / fine-tuned models.
- **Languages**: tight v1 allow-list of hand-verified languages (en/es/fr/de/ja/zh). Vietnamese is deliberately deferred until a dedicated local TTS evaluation passes.

See `TECHSTACK.md` for the full provider matrix, model defaults, and the audio-output TTL store design.

Live mode (`gpt-realtime-translate`) is a possible future product, not a v1 milestone. It would be a separate ADR; the file-mode pipeline does not leave seams for it.

Do not add persistence, authentication, or storage services until there is a concrete product need.
