#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"

echo "Building frontend..."
cd "$ROOT/frontend"
npm install
npm run build

echo "Copying SPA template..."
cp "$ROOT/backend/static/frontend/index.html" "$ROOT/backend/templates/index.html"

echo "Collecting static files..."
cd "$ROOT/backend"
uv run python manage.py collectstatic --noinput

echo "Build complete."
