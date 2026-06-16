#!/bin/sh
set -eu

if [ -n "${DATABASE_URL:-}" ]; then
    # Normalize provider-supplied URLs (e.g. Render/Heroku give "postgres://"
    # or bare "postgresql://") to the psycopg v3 driver this app ships with.
    # Any explicit driver such as "postgresql+psycopg://" is left untouched.
    case "$DATABASE_URL" in
        postgresql+*://*)
            ;;
        postgres://*)
            DATABASE_URL="postgresql+psycopg://${DATABASE_URL#postgres://}"
            export DATABASE_URL
            ;;
        postgresql://*)
            DATABASE_URL="postgresql+psycopg://${DATABASE_URL#postgresql://}"
            export DATABASE_URL
            ;;
    esac
fi

echo "Running database migrations..."
alembic upgrade head

echo "Starting Gunicorn with ${WEB_CONCURRENCY:-2} workers on port ${PORT:-8000}..."
exec gunicorn app.main:app \
    -k uvicorn.workers.UvicornWorker \
    -w "${WEB_CONCURRENCY:-2}" \
    -b "0.0.0.0:${PORT:-8000}" \
    --timeout 120 \
    --graceful-timeout 30 \
    --keep-alive 5 \
    --access-logfile - \
    --error-logfile -
