#!/usr/bin/env sh
set -eu

: "${HOST:=0.0.0.0}"
: "${PORT:=8000}"

exec uvicorn app.main:app --host "$HOST" --port "$PORT"
