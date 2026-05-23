# Implementation Prompt — Speech Translator Lean 2026

Use this prompt only when implementation work is explicitly requested. The current request was documentation-only.

## Context

Project: `speech-translator`

Goal: rebuild or update the app as a lean voice-to-voice translator for short voice memos:

```text
audio input -> transcript -> translation -> generated target-language speech
```

Do not expand the product into an auth, storage, database, or job-management platform.

## Current Documentation Decisions

Read these files first:

1. `README.md`
2. `TECHSTACK.md` (will move to `docs/TECHSTACK.md` during Step 0 scaffolding)
3. `.env.example`

The docs intentionally remove:

- Auth, JWT, OAuth, user accounts.
- PostgreSQL, SQLAlchemy, Alembic.
- MinIO, S3, persistent audio object storage.
- Session list/detail routing as a default product shape.
- Background jobs and SSE as mandatory architecture.
- Cache layers without measured need.
- App-level rate limiting (replaced by OpenAI dashboard cost caps + input limits).
- Live mode as a v1 milestone (demoted to a future possibility).

## Target Folder Architecture

Domain-first layout. See `TECHSTACK.md` for the full tree and rationale; the canonical shape to scaffold is:

```text
speech-translator/
  README.md
  pyproject.toml                # uv workspace root
  .env.example

  pipeline/                     # CORE DOMAIN (package: speech_translator)
    src/speech_translator/
      contracts.py runner.py errors.py
      providers/{registry.py,fake,openai,local}/
      audio/{validation,workspace,encoding}.py
    tests/unit/
    pyproject.toml

  backend/                      # FASTAPI DELIVERY (package: speech_translator_api)
    src/speech_translator_api/
      main.py settings.py
      middleware/request_id.py
      http/{health,translate_audio,audio_store,schemas}.py
    tests/api/
    pyproject.toml
    Dockerfile

  frontend/                     # REACT DELIVERY
    src/
      main.tsx
      app/App.tsx
      features/translator/{TranslatorPage.tsx,api.ts,types.ts,components/}
      shared/{ui,lib}/
      styles/
    package.json vite.config.ts tsconfig.json index.html
    Dockerfile

  contracts/                    # generated openapi.json + openapi-types.ts
  infra/docker-compose.yml
  docs/{TECHSTACK.md, IMPLEMENTATION_PROMPT.md, adr/}
  scripts/{bootstrap.sh, gen-contracts.sh, dev.sh}
```

Key constraints:

- The Python package inside `pipeline/` is named `speech_translator` (owns the domain name). The package inside `backend/` is `speech_translator_api`.
- The backend imports `from speech_translator.runner import ...` and `from speech_translator.contracts import ...` only. It does not reach into `speech_translator.providers.*` directly.
- The frontend imports its types from `contracts/openapi-types.ts` (generated). The actual `fetch` calls are hand-written in `frontend/src/features/translator/api.ts` against those types.
- Do not recreate the old `routers/sessions.py`, `routers/jobs.py`, `core/db.py`, or generic `services/*` layout. The product is the translation pipeline, not session management.
- There is no `http/live_translate.py`. Live mode is out of scope for v1.

## Product Requirements

The usable app should support:

- Type text by default OR upload an audio file in Audio mode. Microphone recording is deferred.
- Choose source language and target language from a fixed v1 allow-list (en/es/fr/de/ja/zh).
- Hybrid voice selection: a per-language default voice is auto-picked; the user can override.
- Optional free-text tone/style hint (max 200 characters) that drives both translation register and TTS delivery.
- Show transcript and translation.
- Play generated target-language audio (fetched from a short-lived audio URL).

The API surface:

```text
GET  /health
POST /api/v1/translate-audio
GET  /api/v1/audio/{id}
```

`POST /api/v1/translate-audio` runs one pipeline and returns JSON pointing at the generated audio via `audio.url`. `GET /api/v1/audio/{id}` streams the bytes from the disk TTL store. Do not introduce persistent sessions or job records.

## Provider Strategy

Pipeline stages are independently configurable via environment:

```text
ASR_PROVIDER   = openai | local | fake
MT_PROVIDER    = openai | local | fake
TTS_PROVIDER   = openai | local | fake
```

`pipeline/src/speech_translator/providers/registry.py` composes a `PipelineAdapters(asr, mt, tts)` object at startup from these three env vars. The runner has no knowledge of which provider any stage uses.

Recommended API-first defaults (file mode, cheap tier):

- ASR: `gpt-4o-mini-transcribe`.
- Translation: `gpt-5.4-nano` default; `gpt-5.4-mini` upgrade if quality is insufficient; `gpt-5.5` only if mini is insufficient.
- TTS: `gpt-4o-mini-tts` with per-language default voice mapping inside the adapter.

Recommended local options (incremental migration target):

- ASR: faster-whisper with `large-v3-turbo`, `medium`, or `small`.
- Translation: Ollama with `qwen3:8b` or `qwen3:4b`.
- TTS: validate language support and license before adopting any local engine. Vietnamese is the highest-risk language but is out of v1 scope; revisit when local TTS work begins.

Live mode is a possible future product, not a v1 milestone. The file-mode adapter shape does not anticipate live mode; if live mode ships later it is new code, not a refactor.

## Implementation Rules

- Ask before restoring deleted code if the working tree shows tracked app files removed. Do not assume deletion is accidental.
- Keep edits scoped to the lean product flow.
- Do not add database, auth, MinIO, Redis, queues, or route-heavy UI.
- Do not keep old docs-driven phases that mention PostgreSQL, MinIO, JWT, or session/job persistence.
- Keep `backend/src/speech_translator_api/http/` thin; orchestration belongs in `pipeline/src/speech_translator/runner.py`.
- Keep provider-specific SDK calls inside `pipeline/src/speech_translator/providers/*` adapters.
- The backend imports `speech_translator.runner` and `speech_translator.contracts` only. Never `speech_translator.providers.*` from backend code.
- The pipeline's `contracts.py` declares the language allow-list as a `Literal` type used inside the request DTO. FastAPI surfaces it as an OpenAPI enum; the frontend reads it from generated types. Single source of truth.
- The OpenAI translator adapter passes the user's style hint via the Responses API `instructions` parameter (system role), never as user-role content. The defensive prompt template instructs the model that the user message contains only source text.
- Keep browser workflow code inside `frontend/src/features/translator/`; `App.tsx` is only the shell.
- Frontend API calls go through hand-written fetches in `features/translator/api.ts` that import types from `contracts/openapi-types.ts` (regenerated by `scripts/gen-contracts.sh` via `openapi-typescript`).
- Prefer simple request/response behavior before background work.
- Add tests at the pipeline interface (`pipeline/tests/`), not around provider internals that should be mocked.
- Errors use a consistent envelope: `{error: {code, message, request_id}}` with codes defined in `pipeline/src/speech_translator/errors.py`.

## Suggested Implementation Order

0. **Clean up the old skeleton and scaffold the new layout.** The working tree currently has empty placeholders from the previous architecture:

   ```text
   api/            (whole tree — empty placeholders from legacy layout)
   web/            (whole tree — empty placeholders from legacy layout)
   ```

   **Delete `api/` and `web/` entirely.** They will be replaced by `pipeline/` + `backend/` + `frontend/`, not migrated. Then move docs into `docs/` and scaffold the new shape:

   ```text
   # Remove
   rm -rf api web

   # Move long-form docs (keep README at root)
   mkdir -p docs/adr
   git mv TECHSTACK.md docs/TECHSTACK.md
   git mv IMPLEMENTATION_PROMPT.md docs/IMPLEMENTATION_PROMPT.md

   # Create scaffolding directories
   mkdir -p pipeline/src/speech_translator/{providers/{fake,openai,local},audio}
   mkdir -p pipeline/tests/unit
   mkdir -p backend/src/speech_translator_api/{middleware,http}
   mkdir -p backend/tests/api
   mkdir -p frontend/src/{app,features/translator/components,shared/{ui,lib},styles}
   mkdir -p frontend/public
   mkdir -p contracts infra scripts
   ```

   Then create the missing top-level files this layout assumes: root `pyproject.toml` (uv workspace), `pipeline/pyproject.toml`, `backend/pyproject.toml`, `backend/Dockerfile`, `frontend/package.json`, `frontend/vite.config.ts`, `frontend/tsconfig.json`, `frontend/index.html`, `frontend/Dockerfile`, `infra/docker-compose.yml`. Write `docs/adr/0001-domain-first-layout.md` capturing the layout rationale.

1. Confirm the desired starting point if app code is absent or deleted.
2. Define shared request/response schemas for the single translate-audio flow (incl. the `SupportedLanguage` Literal, voice/style fields, and the error envelope).
3. Implement fake adapters first so the API and UI can run without paid/local AI dependencies. Use echo + sha256 fixture allow-list for ASR/MT; tiny silence MP3 for TTS.
4. Add OpenAI adapters with current model defaults (file mode: ASR + translation + TTS). Per-language default voice mapping lives in the TTS adapter.
5. Add the disk TTL audio store under `audio/workspace.py` with `AUDIO_WORKSPACE_DIR` + `AUDIO_TTL_SECONDS` env vars. Background sweeper + lazy 404 on expired GET.
6. Add local adapters behind explicit environment config (defer Vietnamese-TTS evaluation).
7. Build the single-screen frontend workflow:
   - 7a. Submit-from-text by default; render transcript/translation/audio.
   - 7b. Submit-from-upload in Audio mode with fixture audio; render transcript/translation/audio.
   - 7c. Defer `useRecorder.ts` and recording-state UI to a follow-up microphone slice.
8. Add focused tests:
   - pytest unit tests against fake adapters.
   - pytest API tests via `httpx.AsyncClient` against the FastAPI app.
   - Vitest component tests for `LanguageControls`, `AudioInput`, `ResultPanel`.
   - One Playwright smoke: upload fixture WAV → assert transcript/translation render + audio element has `src`. Backend uses `*_PROVIDER=fake`.

## Done Criteria

- `README.md` commands match the actual app paths.
- `/health` responds.
- `POST /api/v1/translate-audio` accepts audio and returns `{request_id, transcript, translation, audio:{url, mime_type, expires_at, duration_seconds}}`.
- `GET /api/v1/audio/{id}` streams the generated MP3 and returns `AUDIO_NOT_FOUND` 404 after TTL expiry.
- Input validation rejects files >25 MB, >10 min, or unsupported formats with a clear typed error code.
- Unsupported language pair is rejected with `UNSUPPORTED_LANGUAGE`.
- Style hint over 200 characters is rejected with `STYLE_TOO_LONG`.
- All errors use the `{error: {code, message, request_id}}` envelope.
- CORS middleware accepts the configured frontend origin and rejects others.
- Every response includes an `X-Request-ID` header that matches structured log lines for that request and matches `request_id` in the JSON body.
- The frontend can submit text by default, submit uploaded audio in Audio mode, and play the translated speech.
- Vitest component tests + pytest unit tests pass; one Playwright smoke against `*_PROVIDER=fake` passes.
- No auth, database, MinIO, or cache service is required for local development.
