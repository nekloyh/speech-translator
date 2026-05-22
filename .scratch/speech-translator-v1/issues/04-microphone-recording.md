# 04 — Microphone recording

Status: ready-for-agent
Type: AFK
Created: 2026-05-22

## Parent

`.scratch/speech-translator-v1/PRD.md`

## What to build

Add an in-browser recording path alongside the existing file upload. The user can click "Record", speak, click "Stop", and submit the recorded blob through the same `submitTranslate` call that file uploads already use. The backend endpoint, multipart format, and response shape do not change — this is a pure frontend addition.

- **`useRecorder` hook** — finite-state machine with states `idle | requesting-permission | recording | stopped | error`. Internally manages `getUserMedia` + `MediaRecorder` lifecycle, picks the best supported MIME type per browser (prefer `audio/webm;codecs=opus`, fall back to `audio/mp4;codecs=aac`, then `audio/ogg`), maintains an elapsed-time counter, and exposes a `File` once recording stops. Permission denial transitions to the `error` state with a typed reason (`PERMISSION_DENIED`, `NO_MEDIA_DEVICES`, `RECORDER_FAILURE`).
- **`AudioInput` component (extended from issue 02)** — gains two modes selectable by a tab or toggle: "Upload" (existing `<input type="file">`) and "Record" (new). The Record mode shows a record button when idle, a stop button + an elapsed `MM:SS` counter when recording, and a "Use this take" + "Discard" pair once stopped. The selected `File` (from either mode) is the same shape downstream.
- **Permission-denied UX** — when the hook surfaces `PERMISSION_DENIED`, render a clear message explaining how to re-enable the microphone permission for the user's browser. Do not retry automatically.
- **Codec → MIME on upload** — when the recorded `File` is submitted, set its `name` to something predictable (e.g. `recording-{timestamp}.webm`) and ensure the `Content-Type` matches the selected MediaRecorder MIME so the backend's format validation accepts it. The backend's accepted format list already includes `webm`, `mp4`, `ogg`.
- **No automated tests for the hook** — per PRD test scope, the `useRecorder` hook is validated by manual browser smoke testing only. The Playwright smoke from issue 02 still uses upload, not recording, because mocking MediaRecorder in CI is not justified for v1.

## Acceptance criteria

- [ ] User can click "Record", speak, click "Stop", and submit; the same response shape comes back as for a file upload.
- [ ] The recording state surface shows an elapsed-time counter that updates at least every second.
- [ ] Discarding a recording returns the UI to `idle` without submitting.
- [ ] Permission denial shows a clear, copy-edited message; the app does not retry `getUserMedia` automatically.
- [ ] Recording works in current Chrome and current Firefox on Linux at minimum. Safari is a stretch goal — note any Safari-specific bugs in this issue's comments.
- [ ] The recorded `File`'s MIME type is one of the backend's accepted formats; the backend does not reject recordings with `INVALID_AUDIO_FORMAT` under normal conditions.
- [ ] Existing file-upload flow continues to work unchanged.
- [ ] `npx playwright test` (the upload smoke from issue 02) still passes.

## Blocked by

- `02-fake-provider-tracer-bullet.md`
