#!/usr/bin/env sh
set -euo pipefail

echo "[prestart] validating environment and dependencies"

: "${DATABASE_URL:?DATABASE_URL is required}"
: "${JWT_SECRET:?JWT_SECRET is required}"

# basic postgres readiness
if command -v pg_isready >/dev/null 2>&1; then
  pg_isready -d "$DATABASE_URL" -t 5
fi

echo "[prestart] environment OK"
