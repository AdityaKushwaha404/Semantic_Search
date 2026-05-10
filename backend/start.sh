#!/usr/bin/env bash
set -e

if [ -f ".venv/bin/activate" ]; then
  # shellcheck disable=SC1091
  . .venv/bin/activate
fi

exec uvicorn backend.app:app --host 0.0.0.0 --port "${PORT:-8000}"
