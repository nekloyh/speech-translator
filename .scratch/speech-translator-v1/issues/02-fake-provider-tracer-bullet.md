# 02 — Fake-provider tracer bullet end-to-end

Status: ready-for-agent
Type: AFK
Created: 2026-05-22

## Parent

`.scratch/speech-translator-v1/PRD.md`

## What to build

The canonical end-to-end tracer bullet: a user can open the app, pick source and target languages, upload a fixture audio file, submit, and see a transcript + translation render plus a playable `<audio>` element — all powered by deterministic fake adapters that require no API key. This slice cuts vertically through every layer (pipeline → backend → frontend → tests) but only with fakes; real OpenAI calls come in issue 03.

Pipeline (Python package `speech_translator`):

- `contracts.py` — `SupportedLanguage = Literal["en", "es", "fr", "de", "ja", "zh"]`, request/result DTOs that include `style: str = Field("", max_length=200)` and `voice: VoiceChoice = "default"` fields even though the v1 UI in this slice does not surface them yet. The DTOs are the single source of truth that FastAPI's OpenAPI surfaces to the frontend.
- `runner.py` — `run_pipeline(adapters: PipelineAdapters, request: TranslateAudioRequest, audio_bytes: bytes) -> PipelineResult`. Orchestrates ASR → MT → TTS using only the Protocol interfaces.
- `errors.py` — `AppError` base + the v1 codes needed by this slice: `INVALID_AUDIO_FORMAT`, `AUDIO_TOO_LARGE`, `AUDIO_TOO_LONG`, `UNSUPPORTED_LANGUAGE`, `STYLE_TOO_LONG`, `VALIDATION_ERROR`, `PROVIDER_ERROR`, `AUDIO_NOT_FOUND`, `INTERNAL_ERROR`. Each owns its code, message, and HTTP status.
- `audio/validation.py` — pure function validating size (`MAX_UPLOAD_BYTES`), duration (`MAX_AUDIO_DURATION_SECONDS`), format (the OpenAI-accepted set), language pair (must both be in `SupportedLanguage`), and style length (≤200). Raises typed `AppError` subclasses.
- `audio/workspace.py` — disk-backed TTL audio store. `AudioStore.put(bytes) -> AudioRef`, `AudioStore.get(id) -> bytes | None`, `AudioStore.is_expired(ref) -> bool`. Files live under `AUDIO_WORKSPACE_DIR` (default `/tmp/speech-translator-audio`) and expire after `AUDIO_TTL_SECONDS` (default 1800). Background sweeper task started at FastAPI lifespan startup; GET-time lazy expiry check returns `AUDIO_NOT_FOUND` even before the sweeper runs.
- `providers/__init__.py`, `providers/registry.py` — `build_adapters_from_env(settings) -> PipelineAdapters` reads `ASR_PROVIDER`, `MT_PROVIDER`, `TTS_PROVIDER`.
- `providers/fake/` — `ASRAdapter` returning `f"[fake transcript of {len(audio)} bytes in {source_language}]"` with sha256 fixture overrides (a small dict containing at least one fixture: the sha256 of `pipeline/tests/fixtures/hello.wav` maps to `"Hello"`); `TranslationAdapter` returning `f"[fake {target_language} translation: {text}]"` with similar fixture overrides (`"Hello"` → `"Hola"` when targeting `es`); `TTSAdapter` returning the bytes of `pipeline/tests/fixtures/silence.mp3` (a small valid silent MP3 committed alongside).
- Provider Protocols (`ASRAdapter`, `TranslationAdapter`, `TTSAdapter`) declared in `contracts.py` or a sibling module.

Backend (Python package `speech_translator_api`):

- `settings.py` — pydantic-settings model reading the env vars from `.env.example`.
- `middleware/request_id.py` — mints a UUID4 per request, attaches it to a logging context, emits `X-Request-ID` header.
- `http/health.py` — already exists from issue 01; keep it.
- `http/schemas.py` — request DTO for the multipart form fields + response DTO mirroring the PRD's nested shape (`request_id`, `transcript`, `translation`, `audio:{url, mime_type, expires_at, duration_seconds}`).
- `http/translate_audio.py` — `POST /api/v1/translate-audio` accepting multipart audio + form fields. Validates, calls `run_pipeline`, writes TTS bytes to `AudioStore`, returns the nested response.
- `http/audio_store.py` — `GET /api/v1/audio/{id}` streams the stored file via `FileResponse`; returns the `AUDIO_NOT_FOUND` envelope when expired or missing.
- `main.py` — wires routers, middleware, CORS (from `CORS_ALLOWED_ORIGINS`), the AudioStore singleton, the sweeper task, and one FastAPI exception handler that maps both `AppError` and `RequestValidationError` into the `{error:{code,message,request_id}}` envelope.

Contracts:

- `scripts/gen-contracts.sh` runs the backend's OpenAPI dump and pipes it through `openapi-typescript` to produce `contracts/openapi-types.ts`. Both `contracts/openapi.json` and `contracts/openapi-types.ts` are committed.

Frontend:

- `frontend/src/features/translator/api.ts` — two hand-written `fetch` functions: `submitTranslate(file, params): Promise<TranslateAudioResponse>` and (if needed) `fetchAudio(url)`. Imports types from `contracts/openapi-types.ts`. Throws a typed error when the response status is non-2xx by reading the envelope.
- `frontend/src/features/translator/components/LanguageControls.tsx` — two `<select>` elements driven by the OpenAPI-generated enum, not a hand-maintained list.
- `frontend/src/features/translator/components/AudioInput.tsx` — `<input type="file" accept="audio/*">` for this slice. Microphone recording is deferred beyond issue 04.
- `frontend/src/features/translator/components/ResultPanel.tsx` — renders `transcript.text`, `translation.text`, and an `<audio src={audio.url}>` once a result is in state.
- `frontend/src/features/translator/components/PlaybackControls.tsx` — minimal play/pause if browser-native controls are insufficient; otherwise rely on `<audio controls>`.
- `frontend/src/features/translator/TranslatorPage.tsx` — composes the components, manages `idle | submitting | success | error` state, surfaces error envelope messages keyed by `code`.
- `frontend/src/app/App.tsx` — renders `<TranslatorPage>`. No router.

Tests:

- `pipeline/tests/unit/test_runner.py` — given fake adapters, runner produces a result whose transcript/translation chain through correctly and whose style hint reaches both the translator and TTS adapter via spy fakes. Provider failure is wrapped in `PROVIDER_ERROR`.
- `pipeline/tests/unit/test_audio_validation.py` — one test per rejection code plus a happy-path test.
- `pipeline/tests/unit/test_audio_workspace.py` — put/get round-trip; lazy expiry returns `None` after TTL via freezegun or explicit mtime manipulation; sweeper removes expired files; cleanup on shutdown.
- `frontend/e2e/translate-audio.smoke.spec.ts` — one Playwright spec: load page → pick languages → upload `pipeline/tests/fixtures/hello.wav` → click submit → assert text containing `"Hello"` and `"Hola"` appears (from the fixture allow-list in the fake adapters) → assert `<audio>` has a `src` attribute matching `/api/v1/audio/.+`. Playwright config's `webServer` boots the backend with `ASR_PROVIDER=fake MT_PROVIDER=fake TTS_PROVIDER=fake`.

## Acceptance criteria

- [ ] With `ASR_PROVIDER=fake MT_PROVIDER=fake TTS_PROVIDER=fake` and no `OPENAI_API_KEY` set, `./scripts/dev.sh` brings up the app and the user can complete an end-to-end translation through the browser using a fixture WAV.
- [ ] `POST /api/v1/translate-audio` returns the nested JSON shape from the PRD: `{request_id, transcript:{text,source_language,duration_seconds}, translation:{text,target_language}, audio:{url,mime_type,expires_at,duration_seconds}}`.
- [ ] `GET /api/v1/audio/{id}` streams the stored MP3 with `Content-Type: audio/mpeg` and returns the `AUDIO_NOT_FOUND` envelope (404) once expired.
- [ ] All non-2xx responses use the `{error:{code,message,request_id}}` envelope, including Pydantic validation errors.
- [ ] Every response carries an `X-Request-ID` header whose value matches `request_id` in the JSON body.
- [ ] Input limits are enforced: files over 25 MB → `AUDIO_TOO_LARGE` (413), files over 10 minutes → `AUDIO_TOO_LONG` (400), unsupported formats → `INVALID_AUDIO_FORMAT` (415), style hint over 200 chars → `STYLE_TOO_LONG` (400), unknown language → `UNSUPPORTED_LANGUAGE` (400).
- [ ] CORS allows the configured frontend origin and rejects others.
- [ ] `contracts/openapi.json` and `contracts/openapi-types.ts` are committed; `scripts/gen-contracts.sh` regenerates them.
- [ ] The frontend language dropdowns are populated from the OpenAPI enum (no hand-maintained list in TypeScript).
- [ ] `pytest pipeline/tests/` passes with no real-network calls.
- [ ] `npx playwright test frontend/e2e/translate-audio.smoke.spec.ts` passes against a backend with `*_PROVIDER=fake`.
- [ ] The fake TTS returns a small valid silent MP3 that the browser `<audio>` element loads without errors.

## Blocked by

- `01-scaffold-workspace.md`
