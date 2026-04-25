#!/usr/bin/env bash
set -e

until pg_isready -h db -p 5432 -U challenge_user; do
  echo "Waiting for PostgreSQL..."
  sleep 2
done

alembic upgrade head
python -m app.seed
uvicorn app.main:app --host 0.0.0.0 --port 8000
