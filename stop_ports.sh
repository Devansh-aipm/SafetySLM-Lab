#!/usr/bin/env bash
set -euo pipefail

lsof -ti tcp:8000 | xargs kill -9 2>/dev/null || true
lsof -ti tcp:5173 | xargs kill -9 2>/dev/null || true

echo "Stopped processes on ports 8000 and 5173."
