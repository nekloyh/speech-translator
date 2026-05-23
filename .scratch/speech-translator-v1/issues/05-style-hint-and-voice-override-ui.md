# 05 — Style hint + voice override UI

Status: ready-for-agent
Type: AFK
Created: 2026-05-22

## Parent

`.scratch/speech-translator-v1/PRD.md`

## What to build

Surface the two user-facing controls that the request DTO has accepted since issue 02 but that the v1 UI does not yet expose: the free-text style hint and the per-request voice override. Both fields flow through the existing `submitTranslate` call and the existing OpenAI adapters from issue 03 — no backend or pipeline code changes are needed.

- **Style hint input** — single-line `<input type="text">` (or short `<textarea>`) with the label "Style / tone (optional)", a `maxLength={200}` attribute, a visible character counter (`123 / 200`), and a small helper line listing example prompts ("e.g. casual conversational, formal business, excited"). Empty string is the default and means "neutral".
- **Voice override dropdown** — `<select>` whose options are `Default voice` (value `"default"`) plus the six named OpenAI voices (`alloy`, `echo`, `fable`, `onyx`, `nova`, `shimmer`). The first option is selected by default. Labels are the voice names; tooltip or helper text explains "Default uses a sensible voice per language."
- **Wiring** — both fields are included in the multipart form body submitted by `submitTranslate`. The pipeline DTO already accepts them (since issue 02), so this is pure UI plumbing.
- **STYLE_TOO_LONG mapping** — although the `maxLength` attribute prevents over-200 input on modern browsers, the error envelope's `STYLE_TOO_LONG` code must still map to a clear user-facing message ("Style hint must be 200 characters or fewer.") in case someone bypasses the input (paste from a script, older browser, API client).
- **Layout** — both controls live alongside the language selectors and the audio input on the same single screen. No new pages, no new routes.

After this slice, the v1 product is feature-complete from the PRD's user-story perspective: every documented user-facing control is in the UI.

## Acceptance criteria

- [ ] The style hint input enforces a 200-character maximum at the browser level (`maxLength`) and shows a live character counter.
- [ ] The voice dropdown has 7 entries: "Default voice" plus the six named OpenAI voices, in that order.
- [ ] Submitting with a non-empty style hint sends it as a form field on the multipart request; the OpenAI translator adapter receives it in its `instructions` (system) role, and the same hint reaches `gpt-4o-mini-tts` for delivery style. Verified by listening to two outputs with different style hints (e.g. "calm and slow" vs "excited and fast").
- [ ] Submitting with a non-default voice selection produces audibly different output between two voices for the same input.
- [ ] Submitting with the default voice uses the per-language mapping from issue 03.
- [ ] When the backend returns the `STYLE_TOO_LONG` error envelope, the UI shows a clear, copy-edited message keyed off the error code.
- [ ] No backend, pipeline, or contract regenerations are required by this slice.

## Blocked by

- `03-openai-adapters.md`
