#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."

export ASR_PROVIDER="${ASR_PROVIDER:-fake}"
export MT_PROVIDER="${MT_PROVIDER:-fake}"
export TTS_PROVIDER="${TTS_PROVIDER:-fake}"

uv run --package speech-translator-api uvicorn speech_translator_api.main:app --host 0.0.0.0 --port 8000 --reload &
BACKEND_PID=$!

cd frontend && npm run dev &
FRONTEND_PID=$!

cleanup() {
  kill $BACKEND_PID $FRONTEND_PID 2>/dev/null || true
}
trap cleanup EXIT INT TERM

wait
