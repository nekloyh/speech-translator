#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."

uv sync
[ -f .env ] || cp .env.example .env
(cd frontend && npm install)
