#!/usr/bin/env bash
set -euo pipefail

APP_DIR="$(cd "$(dirname "$0")" && pwd)"

echo "Starting SafeSLM backend on http://127.0.0.1:8000"
cd "$APP_DIR/backend"
"$APP_DIR/.venv/bin/uvicorn" app:app --host 127.0.0.1 --port 8000 &
BACKEND_PID=$!

cleanup() {
  kill "$BACKEND_PID" 2>/dev/null || true
  kill "$FRONTEND_PID" 2>/dev/null || true
}
trap cleanup EXIT

echo "Starting SafeSLM frontend on http://127.0.0.1:5173"
cd "$APP_DIR/frontend"
npm run dev &
FRONTEND_PID=$!

sleep 2
open "http://127.0.0.1:5173" || true

wait
