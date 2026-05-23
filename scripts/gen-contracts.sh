#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."

uv run --package speech-translator-api python -c "
import json
from speech_translator_api.main import app
print(json.dumps(app.openapi()))
" > contracts/openapi.json

cd frontend && npx openapi-typescript ../contracts/openapi.json -o ../contracts/openapi-types.ts
