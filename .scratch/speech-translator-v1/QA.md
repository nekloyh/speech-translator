# Prototype QA pass

Date: 2026-05-23
Status: ready-for-human

## Scope checked

- PRD plus issues 01-07 under `.scratch/speech-translator-v1/issues/`.
- Pipeline/backend/frontend happy paths for fake providers.
- Text mode, upload mode, style hint, voice override, local-provider registration, CI workflow, Docker builds, OpenAPI generation.
- OpenAI model defaults checked against official OpenAI model docs.

## Issues found and resolved

1. Frontend Docker build failed on Node 24/npm 11.
   - Cause: `frontend/Dockerfile` used `npm install` without copying `package-lock.json`, so npm re-resolved dependencies and hit the known `openapi-typescript@7.13.0` peer range against TypeScript 6.
   - Fix: copy `package-lock.json` and existing `.npmrc`, then run `npm ci`.

2. Docker build context was too large.
   - Cause: no root `.dockerignore`, so local `node_modules`, build output, reports, and scratch files were sent to Docker.
   - Fix: added `.dockerignore`; observed frontend context drop from about 179 MB to about 2 KB, backend context to about 46 KB.

3. Input mode switching kept stale user input.
   - Cause: switching between Text and Audio cleared result/error state but not the previous text or selected file.
   - Fix: `TranslatorPage` now clears `text` and `file` on mode switch, with a Playwright regression smoke.

## Verification run

- `uv sync`
- `npm ci`
- `uv run pytest pipeline/tests/ backend/tests/` -> 52 passed.
- `npm run typecheck` -> passed.
- `npm test` -> passed; no Vitest test files yet.
- `npm run build` -> passed.
- `npx playwright test` -> 3 passed.
- `./scripts/gen-contracts.sh` -> passed; no contract diff.
- `uv run python -c 'import yaml; yaml.safe_load(open(".github/workflows/ci.yml")); print("ci yaml ok")'` -> passed.
- `docker compose -f infra/docker-compose.yml config` -> passed.
- `docker build -f backend/Dockerfile -t speech-translator-backend-check .` -> passed.
- `docker build -f frontend/Dockerfile -t speech-translator-frontend-check .` -> passed.
- `git diff --check` -> passed.

## Manual or environment-dependent checks left

- OpenAI style/voice audible QA was not run because it requires a real `OPENAI_API_KEY` and paid TTS calls.
- Local ASR with an actual `faster-whisper` model was not run; current coverage uses stubbed local-provider unit tests.
- Local MT with a live Ollama server and `qwen3:8b` was not run; current coverage uses stubbed local-provider unit tests.
- `TTS_PROVIDER=local` is intentionally a `PROVIDER_ERROR` stub per issue 06.
- GitHub Actions was validated locally as YAML, but the workflow has not been pushed, so `gh workflow view ci` cannot prove the remote workflow yet.

## Notes

- Official OpenAI docs currently list `gpt-5.4-nano`, `gpt-4o-mini-transcribe`, and `gpt-4o-mini-tts`, so no model-default change was needed.
- The generated OpenAPI files already match the current backend schema.
