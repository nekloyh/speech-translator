# 04 — Text / Audio input mode UI

Status: ready-for-agent
Type: AFK
Created: 2026-05-22
Updated: 2026-05-23

## Parent

`.scratch/speech-translator-v1/PRD.md`

## What to build

Add a mode toggle at the top of the translator UI:

- **Text mode** — default mode. Shows a textarea, submits to `POST /api/v1/translate-text`, and never invokes ASR.
- **Audio mode** — shows the existing upload input and submits to `POST /api/v1/translate-audio`. This is the only mode that uses ASR.
- **Shared controls** — source language, target language, result panel, loading state, and error envelope UX are shared.
- **Response shape** — both modes render the same `TranslateAudioResponse` shape.

Microphone recording is deferred. The v1 cost-aware prototype only needs text input plus the existing upload path.

## Acceptance criteria

- [ ] Text mode is selected by default when the page loads.
- [ ] Text mode renders a textarea and submit button, and the button is disabled for empty/whitespace-only text.
- [ ] Submitting text calls `/api/v1/translate-text` and renders transcript, translation, and playable audio using the existing result panel.
- [ ] Switching to Audio mode renders the existing upload input and preserves the issue 02 upload flow.
- [ ] Audio mode is the only mode that submits audio to `/api/v1/translate-audio`.
- [ ] Existing Playwright upload smoke still passes.
- [ ] Add a Playwright or component-level smoke for the text path if it can be done without mocking browser-only APIs.

## Blocked by

- `03-openai-adapters.md`
