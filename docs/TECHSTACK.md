# Speech Translator — Lean 2026 Tech Stack

Last reviewed: 2026-05-22.

This document replaces the previous broad roadmap. The new direction is a lean voice-to-voice translator for short voice memos.

**Current state**: documentation-only. The legacy `api/` and `web/` directories hold empty placeholders from the previous architecture and will be **replaced** (not migrated into) by the new `pipeline/` + `backend/` + `frontend/` layout described below. No `pyproject.toml`, `package.json`, `Dockerfile`, or `docker-compose.yml` exists yet. Everything described below — folder structure, model defaults, env vars, compose services — is the **target state** to build toward, not a description of what runs today.

## Documentation Review

Keep:

- React + Vite frontend.
- FastAPI backend.
- Provider/adapter shape for ASR, translation, and TTS.
- Independent per-stage provider selection (`ASR_PROVIDER`, `MT_PROVIDER`, `TTS_PROVIDER`).

Correct:

- The legacy `api/` + `web/` layout is replaced by domain-first `pipeline/` + `backend/` + `frontend/` with `contracts/`, `infra/`, `docs/`, and `scripts/` siblings.
- OpenAI fallback models use current audio models instead of defaulting to `whisper-1` and `tts-1`.
- Translation default is `gpt-5.4-nano` (cheap tier), not `gpt-5.4-mini`. Upgrade path documented but not the default.
- Local translation prefers newer multilingual local models such as Qwen3 via Ollama instead of locking the docs to Qwen2.5.
- Runtime docs target Node.js 24 LTS and Python 3.12.

Remove:

- PostgreSQL, SQLAlchemy, Alembic, MinIO, object storage, JWT auth, user models, persistent session/job history.
- The 10-phase roadmap that turns a small translator into a platform.
- SSE/job queue requirements as a default. Progress events can be added later only if processing latency makes the UI unclear.
- Cache layers that do not have measured latency or cost benefit.
- App-level rate limiting (per-IP concurrent cap). Cost guardrails are an operator concern; see "Cost Guardrails" below.

Deferred:

- Vietnamese as a target language. Vietnamese TTS requires a dedicated local-engine evaluation that is out of v1 scope.
- Live mode (`gpt-realtime-translate`). Demoted to a future possibility, not a v1 milestone (see "Future Possibilities").

## Product Goal

The app does one thing well:

```text
audio input -> ASR transcript -> translated text -> target-language speech
```

Primary v1 scenario: **translate typed text or an uploaded voice memo** into another language and get back a playable result.

Core user controls:

- Source language (from a fixed v1 allow-list).
- Target language (from a fixed v1 allow-list).
- Tone/style hint (free text, max 200 characters). Drives both translation register and TTS delivery.
- Voice selection (hybrid: per-language default is auto-picked; user can override).
- Type text by default, or switch to Audio mode to upload an existing audio file. Microphone recording is deferred.

v1 language allow-list: `en, es, fr, de, ja, zh`. Hand-verified during manual QA. Declared once in `pipeline/src/speech_translator/contracts.py` as `SupportedLanguage = Literal[...]`; FastAPI surfaces it via OpenAPI; the frontend reads the enum from generated types.

Core output:

- Original transcript.
- Translation.
- Generated target-language audio, referenced by a short-lived URL (TTL store).
- Processing status and structured errors.

## Architecture

```text
Browser
  - type text or upload audio
  - select source/target language
  - submit; receive transcript + translation + audio URL
  - fetch audio bytes from /api/v1/audio/{id}; play

FastAPI
  - validate request
  - run pipeline once
  - persist generated audio bytes to a disk TTL store
  - return JSON with transcript, translation, audio.url (relative)

Pipeline
  ASR adapter -> MT adapter -> TTS adapter
```

Default storage model:

- No database.
- No object storage.
- Disk TTL store for generated audio only, under `AUDIO_WORKSPACE_DIR` (defaults to `/tmp/speech-translator-audio`). Files expire after `AUDIO_TTL_SECONDS` (defaults to 1800 / 30 min). Background sweeper + lazy 404 on expired GET.
- Uploaded input audio uses the FastAPI `UploadFile` tempfile lifecycle — never touches the TTL store.

If persistence beyond the TTL store is needed later, design it as a new product decision, not as default infrastructure.

## Optimized Folder Architecture

Domain-first layout. The core translation **pipeline** is the product and sits at the root. `backend/` and `frontend/` are delivery channels — they wrap the pipeline for HTTP and browser users respectively. This makes "the pipeline is the product, FastAPI is one transport" explicit in the file tree.

```text
speech-translator/
  README.md                          # quickstart (kept at root for GitHub render)
  .env.example
  .gitignore
  pyproject.toml                     # uv workspace root (members: pipeline, backend)
  uv.lock

  pipeline/                          # CORE DOMAIN — Python package
    src/
      speech_translator/
        __init__.py
        contracts.py                 # ASR / Translator / TTS Protocol interfaces + domain types
        runner.py                    # orchestrate ASR -> translation -> TTS
        errors.py                    # normalized pipeline / provider errors
        providers/
          __init__.py
          registry.py                # pick adapter set from settings
          fake/                      # deterministic dev/test adapters
            asr.py translator.py tts.py
          openai/
            asr.py translator.py tts.py
          local/                     # optional; only when local mode is implemented
            faster_whisper.py ollama.py tts.py
        audio/
          __init__.py
          validation.py              # file size/type/duration checks
          workspace.py               # temp file lifecycle for one request
          encoding.py                # mp3/wav/base64 helpers if needed
    tests/
      unit/
        test_runner.py
        providers/
        audio/
    pyproject.toml                   # package: speech_translator

  backend/                           # FASTAPI DELIVERY — Python package
    src/
      speech_translator_api/
        __init__.py
        main.py                      # FastAPI app factory + error handlers
        settings.py                  # env parsing (CORS, limits, provider config, audio TTL)
        middleware/
          __init__.py
          request_id.py              # injects X-Request-ID
        http/
          __init__.py
          health.py                  # GET /health
          translate_audio.py         # POST /api/v1/translate-audio
          audio_store.py             # GET /api/v1/audio/{id}
          schemas.py                 # request/response DTOs + error envelope
    tests/
      api/
        test_translate_audio.py
        test_health.py
    pyproject.toml                   # package: speech_translator_api; depends on speech_translator
    Dockerfile

  frontend/                          # REACT + VITE DELIVERY — npm package
    public/
    src/
      main.tsx
      app/
        App.tsx                      # shell only; no business logic
      features/
        translator/
          TranslatorPage.tsx         # primary screen
          api.ts                     # imports generated client from contracts/
          types.ts
          components/
            LanguageControls.tsx
            AudioInput.tsx
            ResultPanel.tsx
            PlaybackControls.tsx
      shared/
        ui/                          # reusable buttons, fields, status indicators
        lib/
          audio.ts                   # browser audio helpers
          errors.ts
      styles/
        base.css theme.css
    index.html
    package.json
    vite.config.ts
    tsconfig.json
    Dockerfile

  contracts/                         # FE/BE shared surface (generated, checked in)
    openapi.json                     # generated from FastAPI
    openapi-types.ts                 # generated TS types via openapi-typescript

  infra/
    docker-compose.yml               # backend + frontend (+ optional ollama)

  docs/
    TECHSTACK.md                     # this file
    IMPLEMENTATION_PROMPT.md
    adr/
      0001-domain-first-layout.md    # Why pipeline/ sits at root

  scripts/
    bootstrap.sh                     # uv sync + npm install + cp .env.example
    gen-contracts.sh                 # FastAPI -> contracts/openapi.json -> openapi-typescript -> openapi-types.ts
    dev.sh                           # run backend + frontend in parallel
```

### Folder Decisions

- **`pipeline/` is the product.** It can be imported by a CLI, a worker, or a test harness without depending on FastAPI. The test seam is `from speech_translator.runner import run_pipeline`.
- **`backend/` is HTTP delivery, not business logic.** Routes validate input, call `pipeline.runner`, persist generated audio in the TTL store, and serialize results. Move any business rule that leaks here into `pipeline/`.
- **`frontend/` is browser delivery.** Same rule: any logic that could be tested without a DOM belongs in `pipeline/` (via the generated types) or `frontend/src/shared/lib/`.
- **`contracts/` is the FE/BE contract.** `openapi.json` is generated from FastAPI; `openapi-types.ts` is generated via `openapi-typescript`. Both are checked into git so frontend builds don't depend on backend running. The actual `fetch` calls are hand-written in `frontend/src/features/translator/api.ts` against the generated types — this keeps multipart/binary handling under our control. Regenerate via `scripts/gen-contracts.sh` after any HTTP schema change.
- **`infra/` holds deployment, not source.** Compose, future K8s manifests, nginx configs go here.
- **`docs/` holds long-form docs.** Root `README.md` stays put for GitHub's auto-render; everything deeper lives here.
- **`scripts/` holds one-line glue.** If a script grows past ~30 lines, promote it to a small Python/TS module under the relevant package.

### What Not To Add Yet

- `pipeline/src/speech_translator/{models,db,repositories}` or migrations.
- `backend/src/speech_translator_api/{auth,users}` or JWT utilities.
- `frontend/src/routes/` or page folders beyond the translator screen.
- A root `libs/` or `packages/` directory — keep delivery channels at root.
- A generic `utils/` bucket. Name the owner: `audio/encoding.py`, `shared/lib/errors.ts`.

### When To Split Later

Split only when the deletion test says the module is earning its keep:

- Add a sibling `worker/` package only if translation becomes truly long-running or async.
- Add `storage/` only if generated audio must survive beyond the current response.
- Add `cli/` as a sibling delivery channel if a non-HTTP entrypoint is requested.
- Add `auth/` inside `backend/` only when the app has users, billing, quota, or private history.

## Backend

| Area | Choice | Notes |
| --- | --- | --- |
| Framework | FastAPI | Typed async API + generated OpenAPI (drives `contracts/`). |
| Runtime | Python 3.12 | 2026 baseline; avoids ML compat risk from 3.13/3.14. |
| Server | Uvicorn | Dev and container entrypoint. |
| Package manager | `uv` | Workspace mode manages `pipeline/` + `backend/` in one venv. |
| Config | pydantic-settings | Minimal `.env` loading in `backend/.../settings.py`. |
| HTTP client | httpx | Provider calls where the SDK is not used. |
| OpenAI SDK | `openai` Python SDK | API-first ASR, translation, TTS, realtime. |
| Database | None by default | Removed from lean scope. |
| Auth | None by default | Removed from lean scope. |
| Cache | None by default | Add only after measurement. |

### uv workspace setup

Root `pyproject.toml` declares the two Python members as a uv workspace. One `uv sync` installs everything into a single `.venv` at the root.

```toml
# pyproject.toml (root)
[tool.uv.workspace]
members = ["pipeline", "backend"]

[tool.uv.sources]
speech-translator = { workspace = true }
```

```toml
# backend/pyproject.toml
[project]
name = "speech-translator-api"
dependencies = [
  "fastapi",
  "uvicorn[standard]",
  "pydantic-settings",
  "python-json-logger",
  "speech-translator",  # resolved from workspace
]
```

```toml
# pipeline/pyproject.toml
[project]
name = "speech-translator"
dependencies = [
  "openai",
  "httpx",
  "pydantic",
]

[project.optional-dependencies]
local = ["faster-whisper", "ollama"]
```

Import flow:

```python
# backend/src/speech_translator_api/http/translate_audio.py
from speech_translator.runner import run_pipeline
from speech_translator.contracts import PipelineRequest
```

The backend never reaches inside `pipeline.providers.*` directly — it goes through `runner` and `contracts`. This keeps the domain boundary enforceable by grep.

API surface:

```text
GET  /health
POST /api/v1/translate-audio
GET  /api/v1/audio/{id}
```

`POST /api/v1/translate-audio` accepts multipart audio plus source language, target language, optional style hint, and optional voice override. It returns a nested JSON object:

```jsonc
{
  "request_id": "f81d4fae-7dec-11d0-a765-00a0c91e6bf6",
  "transcript": {
    "text": "Hola, ¿cómo estás?",
    "source_language": "es",
    "duration_seconds": 2.4
  },
  "translation": {
    "text": "Hello, how are you?",
    "target_language": "en"
  },
  "audio": {
    "url": "/api/v1/audio/9c2d…",
    "mime_type": "audio/mpeg",
    "expires_at": "2026-05-22T17:38:00Z",
    "duration_seconds": 2.1
  }
}
```

`GET /api/v1/audio/{id}` streams the generated audio from the disk TTL store via `FileResponse`. Returns `AUDIO_NOT_FOUND` (404) once the file has expired or been swept.

Avoid separate session/job APIs until there is a real need for long-running background processing.

### Input Limits

Enforce at `audio/validation.py`. Reject early with a clear typed error envelope rather than streaming a multi-MB upload to a provider that will reject it anyway.

| Limit | Value | Reason |
| --- | --- | --- |
| Max file size | 25 MB | Matches OpenAI Audio API hard limit. |
| Max duration | 10 minutes | Cost ceiling per request; prevents abuse. |
| Accepted formats | `mp3`, `m4a`, `wav`, `webm`, `mp4`, `mpga`, `mpeg`, `ogg`, `flac` | OpenAI Audio API accepted set; reject everything else. |
| Style hint length | 200 characters | Hard cap on the free-text tone/style field; prevents prompt-injection bloat. |
| Language pair | Both ends inside the v1 allow-list | Pydantic `Literal` enforces this at the schema layer. |

### Cost Guardrails

The lean app has no auth and no per-user accounting, so app-level rate limiting is theater. Cost containment is an operator concern:

- Set a hard daily spending cap in the OpenAI dashboard.
- Input limits above prevent the most expensive abuses.
- Add app-level rate limiting only when there is an observed abuse pattern, not preemptively.

### Error Envelope

All non-2xx responses share one shape:

```json
{
  "error": {
    "code": "AUDIO_TOO_LONG",
    "message": "Audio must be 10 minutes or shorter.",
    "request_id": "f81d4fae-7dec-11d0-a765-00a0c91e6bf6"
  }
}
```

v1 error codes:

- `INVALID_AUDIO_FORMAT` (415)
- `AUDIO_TOO_LARGE` (413)
- `AUDIO_TOO_LONG` (400)
- `UNSUPPORTED_LANGUAGE` (400)
- `STYLE_TOO_LONG` (400)
- `VALIDATION_ERROR` (422) — catch-all for Pydantic
- `PROVIDER_ERROR` (502) — ASR/MT/TTS adapter failure
- `AUDIO_NOT_FOUND` (404) — expired or missing audio URL
- `INTERNAL_ERROR` (500) — last resort

Defined in `pipeline/src/speech_translator/errors.py` and surfaced via a FastAPI exception handler in `backend/src/speech_translator_api/main.py`.

### CORS

Frontend at `http://localhost:5173`, API at `http://localhost:8000` — different origins. Configure `fastapi.middleware.cors.CORSMiddleware` with origins from a `CORS_ALLOWED_ORIGINS` env var (comma-separated). Default to the Vite dev URL in development; require explicit production origins before deploy.

### Observability

Lean but non-zero:

- Use stdlib `logging` with a JSON formatter (e.g. `python-json-logger`).
- Inject a `request_id` (UUID4) via FastAPI middleware; include it in every log line and the response header `X-Request-ID`.
- Log one structured line per pipeline stage: `{request_id, stage, provider, model, duration_ms, status}`. This is the minimum surface needed to debug "why was this translation slow?" without a full APM.
- Do not log audio bytes, transcripts, or translations by default — privacy. Log sizes and durations only.

## Frontend

| Area | Choice | Notes |
| --- | --- | --- |
| Framework | React 19 | Current stable React major. |
| Build tool | Vite 8 | Requires Node `^20.19.0 || >=22.12.0`; Node 24 LTS is the clean target. |
| Language | TypeScript 6 | Use project compatibility testing before pinning a patch release. |
| Icons | lucide-react | Keep for compact tool controls. |
| Data fetching | Native `fetch` or Axios | TanStack Query is not needed for a single submit/result flow. |
| Routing | None by default | A single-screen tool fits the product better. |

Frontend scope:

- One primary workspace screen.
- Language selectors.
- Text input and file upload.
- Tone/style input.
- Submit button with processing state.
- Transcript and translation panels.
- Audio playback for generated speech.

Do not add landing pages, session lists, account screens, or admin screens unless the product direction changes.

## AI Pipeline

v1 has one delivery mode: file mode. Each adapter slot is configurable independently via `ASR_PROVIDER`, `MT_PROVIDER`, `TTS_PROVIDER` so the eventual migration to self-hosted models can swap one stage at a time. `pipeline/src/speech_translator/providers/registry.py` composes a `PipelineAdapters(asr, mt, tts)` from these three env vars at startup.

### File Mode — API-first Path

Three-step adapter pipeline. Cheap-tier defaults.

| Step | Provider | Recommended model | Notes |
| --- | --- | --- | --- |
| ASR | OpenAI Audio API | `gpt-4o-mini-transcribe` | Current transcriptions endpoint. Upgrade to `gpt-4o-transcribe` only if accuracy is the bottleneck. |
| Translation | OpenAI Responses API | `gpt-5.4-nano` (default) | Upgrade path: `gpt-5.4-mini` if quality is insufficient; `gpt-5.5` only if mini is insufficient. Translation rarely needs the flagship model. |
| TTS | OpenAI Audio API | `gpt-4o-mini-tts` | Hybrid voice selection: per-language default mapping lives in the adapter; user can override per request. |

**Style hint plumbing.** The translation prompt always uses `instructions` (system role); the user's style hint is interpolated into a defensive template that explicitly tells the model the user message contains only source text. The TTS adapter passes a non-empty hint via `gpt-4o-mini-tts` `instructions` for vocal delivery.

### File Mode — Local Path

Optional adapters, not required infrastructure. Long-term destination is self-hosted / fine-tuned models — local is the future, OpenAI is the bridge.

| Step | Provider | Recommended model | Notes |
| --- | --- | --- | --- |
| ASR | faster-whisper | `large-v3-turbo`, `medium`, or `small` | Pick based on RAM/GPU budget. Most mature local piece; first stage to migrate. |
| Translation | Ollama | `qwen3:8b` recommended, `qwen3:4b` budget | Strong multilingual local baseline. |
| TTS | Local TTS engine | Validate per-language quality + license before adopting as default. | Hardest stage to migrate; defer until v1 ships. |

### Deferred — Vietnamese Output

Vietnamese is intentionally **not** in v1's language allow-list. Vietnamese TTS is the weakest output for most engines (tonal, limited training data) and a credible Vietnamese-output product needs a dedicated local-engine evaluation budget that v1 cannot absorb. When the local TTS work begins, the evaluation checklist below applies:

- Record 5 sample translations spanning short/medium/long output (10s, 30s, 90s).
- Have a native Vietnamese speaker rate intelligibility and tone accuracy on a 1–5 scale.
- Document per-engine results in this file.

Candidate engines when Vietnamese is revisited: ElevenLabs multilingual (paid API fallback), then local Kokoro / F5-TTS / XTTS. If quality is unacceptable from all of them, treat that as a product-blocking issue, not a "ship anyway and improve later" issue.

### Future Possibilities — Live Mode

A future product could add a live-conversation mode using `gpt-realtime-translate` (single-call speech-to-speech, ~70 input languages → ~13 output languages as of 2026-05). This would be a new transport (WebRTC or WebSocket), a new endpoint, and a new ADR — not a refactor of the file-mode pipeline. The file-mode adapter shape deliberately does not leave seams for it; if live mode ships later it is new code.

## Environment

Per-stage provider selection — each independent:

```env
VITE_API_URL=http://localhost:8000
ASR_PROVIDER=openai
MT_PROVIDER=openai
TTS_PROVIDER=openai
OPENAI_API_KEY=
OPENAI_TRANSCRIBE_MODEL=gpt-4o-mini-transcribe
OPENAI_TRANSLATION_MODEL=gpt-5.4-nano
OPENAI_TTS_MODEL=gpt-4o-mini-tts
OPENAI_TTS_DEFAULT_VOICE=
```

Generated audio TTL store:

```env
AUDIO_WORKSPACE_DIR=/tmp/speech-translator-audio
AUDIO_TTL_SECONDS=1800
```

Optional local variables:

```env
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=qwen3:8b
LOCAL_ASR_MODEL=large-v3-turbo
LOCAL_TTS_ENGINE=
```

Removed variables:

- `DATABASE_URL`
- `POSTGRES_*`
- `MINIO_*`
- `SECRET_KEY`
- JWT/auth settings
- `PIPELINE_PROVIDER` (replaced by per-stage `ASR_PROVIDER`, `MT_PROVIDER`, `TTS_PROVIDER`)
- `OPENAI_REALTIME_TRANSLATE_MODEL` (live mode demoted; out of v1)

## Infrastructure

Compose file lives at `infra/docker-compose.yml`. Default services:

- `backend` — built from `backend/Dockerfile`, depends on `pipeline/` via the uv workspace.
- `frontend` — built from `frontend/Dockerfile`.

Optional service:

- `ollama`, only when `MT_PROVIDER=local` or when local translation is being tested.

Do not add PostgreSQL, MinIO, Redis, or auth services to the default local stack.

Repository hygiene:

- Keep `.env.example` tracked. If `.gitignore` uses `.env.*`, add an explicit exception for `.env.example`.
- Keep generated audio, model weights, caches, and local transcripts out of git.
- `contracts/openapi.json` and `contracts/openapi-types.ts` ARE checked in (generated on demand, but committed so frontend builds without backend running).

## Testing Strategy

Pinned stack:

| Layer | Tool | Notes |
| --- | --- | --- |
| Backend unit/integration | `pytest` + `pytest-asyncio` | Async pipeline + httpx test client. |
| Backend HTTP | `httpx.AsyncClient` against FastAPI app | No live server needed. |
| Frontend unit/component | `Vitest` + `@testing-library/react` | Vite-native, no Jest config drift. |
| Frontend E2E / smoke | `Playwright` | One smoke test covers the whole flow. |
| Provider mocking | Fake adapters (see `providers/fake/`) | Default for all tests; do not hit OpenAI in CI. |

Backend:

- Unit-test `pipeline/runner.py` against fake ASR/MT/TTS adapters.
- Test request validation, size/duration/format rejection, style-length cap, and unsupported-language rejection in `audio/validation.py` and the request DTO.
- Test the disk TTL store lifecycle: write → read → expire → 404.
- Test CORS middleware allows configured origin, rejects others.
- Snapshot the JSON response and error envelope shapes to catch accidental schema drift.

Fake adapters (`pipeline/src/speech_translator/providers/fake/`):

- ASR/MT default to echo behavior (e.g. `"[fake transcript of N bytes in {lang}]"`) plus a sha256 fixture allow-list that overrides into clean outputs for known inputs (`hello.wav` → `"Hello"` → `"Hola"`). Lets the Playwright smoke assert on natural-looking text while ad-hoc dev never crashes on unknown audio.
- TTS returns a small valid silence MP3 (committed under `pipeline/tests/fixtures/silence.mp3`). The `<audio>` element accepts it as a valid `src`.

Frontend:

- Component-test `LanguageControls`, `AudioInput`, `ResultPanel` in isolation.
- One Playwright smoke for text mode and one for upload mode: load page → set languages → submit fixture input → assert transcript + translation render and audio element has a `src`.

End-to-end:

- The Playwright smoke runs against a backend launched with `ASR_PROVIDER=fake MT_PROVIDER=fake TTS_PROVIDER=fake` — no API key, no network.
- A separate, **manually triggered** integration test can hit real OpenAI with a tiny fixture to catch model/API regressions; do not run on every PR.

## Near-term Backlog

1. Scaffold the new layout: delete `api/` + `web/`, create `pipeline/` + `backend/` + `frontend/` + `contracts/` + `infra/` + `docs/` + `scripts/` (see `docs/IMPLEMENTATION_PROMPT.md` Step 0). Write `docs/adr/0001-domain-first-layout.md`.
2. Stand up the uv workspace and verify `from speech_translator import runner` works from `backend/`.
3. Implement fake adapters in `pipeline/src/speech_translator/providers/fake/` (echo + sha256 fixture allow-list; tiny silence MP3 for TTS).
4. Wire OpenAI adapters with the file-mode cheap-tier defaults. Build the disk TTL store under `audio/workspace.py`.
5. Generate the first `contracts/openapi.json` + `contracts/openapi-types.ts` via `openapi-typescript` and connect the frontend translator screen (upload first).
6. Keep microphone capture (`useRecorder.ts` and recording-state UI) as a follow-up slice after text/upload are stable.
7. Add focused tests around `pipeline.runner`, the `/api/v1/translate-audio` and `/api/v1/translate-text` HTTP boundaries, the TTL store lifecycle, and Playwright smoke coverage.
8. Add local provider adapters only behind explicit per-stage config; migrate ASR first, MT second, TTS last.

Anything involving users, billing, persistence beyond the TTL store, object storage, admin views, queues, advanced caching, or live mode should be tracked as a separate product decision.
