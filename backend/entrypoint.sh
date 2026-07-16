#!/usr/bin/env sh
set -eu

mkdir -p "${STORAGE_ROOT:-/app/storage}/uploads"
alembic upgrade head
python -m app.seed
exec uvicorn app.main:app --host 0.0.0.0 --port 8000
