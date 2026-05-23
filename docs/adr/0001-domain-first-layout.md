# ADR 0001: Domain-First Layout

Status: accepted

The translation pipeline is the core product, while the FastAPI backend and React frontend are delivery channels around it. The repository keeps `pipeline/` at the root so ASR, translation, TTS, validation, provider selection, and tests can evolve without being owned by the HTTP API package.

This avoids hiding domain logic under `backend/` and makes future provider swaps easier: OpenAI, local, and fake adapters all implement the same pipeline contracts before any web concern is involved. `backend/` stays thin around request parsing, error envelopes, CORS, and audio streaming. `frontend/` stays thin around the generated OpenAPI contract and user workflow.

The accepted top-level shape is:

```text
pipeline/   # core speech_translator package
backend/    # FastAPI delivery package
frontend/   # React/Vite app
contracts/  # generated OpenAPI artifacts
infra/      # local deployment glue
scripts/    # developer commands
docs/       # architecture and implementation notes
```

Consequences:

- Pipeline modules must not import backend or frontend code.
- Backend route handlers should delegate orchestration to `speech_translator.runner`.
- Generated contracts are the boundary between backend schemas and frontend TypeScript.
