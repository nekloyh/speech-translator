# 06 — Local provider adapters (post-v1 migration starter)

Status: ready-for-agent
Type: AFK
Created: 2026-05-22

## Parent

`.scratch/speech-translator-v1/PRD.md`

## What to build

Implement the first cut of local-provider adapters so individual stages can be swapped off OpenAI without changing the pipeline runner, backend, or frontend. This slice begins the project's long-term migration to self-hosted models; it does not finish it.

Migration order is **ASR first, MT second, TTS last** — the same order the PRD documents. TTS is intentionally a clearly-erroring stub because the eventual Vietnamese-targeted local TTS work is its own future product milestone.

- **Local ASR adapter** — wraps `faster-whisper` (installed via the `local` optional dependency group on `pipeline/`). Reads `LOCAL_ASR_MODEL` (default `large-v3-turbo`) from settings, loads the model lazily on first call, and exposes the same `ASRAdapter` Protocol. Output transcript + duration. Wraps faster-whisper exceptions in `PROVIDER_ERROR`. Activated when `ASR_PROVIDER=local`.
- **Local MT adapter** — wraps the `ollama` Python client to call a model on `OLLAMA_BASE_URL` (default `http://localhost:11434`) with `OLLAMA_MODEL` (default `qwen3:8b`). The same defensive prompt template from the OpenAI translator adapter — `instructions` containing the source/target/style guidance, user message containing only the source text — is used here too. Activated when `MT_PROVIDER=local`.
- **Local TTS adapter** — `LocalTTSAdapter` that reads `LOCAL_TTS_ENGINE` from settings; if unset or set to an unsupported engine, raises `PROVIDER_ERROR` with a clear message ("Local TTS is not yet implemented; a dedicated milestone is required for Vietnamese-targeted local TTS. See docs/TECHSTACK.md → Deferred — Vietnamese Output."). This is an intentional stub.
- **Registry** — `build_adapters_from_env` instantiates the local variants when the corresponding `*_PROVIDER` env is `local`.
- **Docker compose** — extend `infra/docker-compose.yml` with an `ollama` service profile that is opt-in (e.g. `docker compose --profile local up`). Do not start `ollama` by default.

Vietnamese is **not** added to the `SupportedLanguage` Literal in this slice. Vietnamese reactivates only in a separate, future milestone covering local TTS evaluation (the evaluation checklist already lives in `docs/TECHSTACK.md`).

## Acceptance criteria

- [ ] With `ASR_PROVIDER=local` on a machine with `faster-whisper` installed, transcription works against a fixture WAV.
- [ ] With `MT_PROVIDER=local` and a running Ollama server at `OLLAMA_BASE_URL` serving `OLLAMA_MODEL`, translation works against a fixture transcript.
- [ ] Mixing providers works: e.g. `ASR_PROVIDER=local MT_PROVIDER=openai TTS_PROVIDER=openai` runs without changes to the runner or backend.
- [ ] `TTS_PROVIDER=local` raises `PROVIDER_ERROR` with the explanatory message; the backend surfaces it via the error envelope.
- [ ] `docker compose --profile local up` brings up the `ollama` service alongside `backend` + `frontend`; default `docker compose up` does not.
- [ ] The pipeline package's `local` optional dependency group installs `faster-whisper` and `ollama`; the base install does not pull them.
- [ ] `*_PROVIDER=fake` and `*_PROVIDER=openai` paths still work without regression.
- [ ] No Vietnamese-related code, fixtures, or test cases are added in this slice.

## Blocked by

- `03-openai-adapters.md`
