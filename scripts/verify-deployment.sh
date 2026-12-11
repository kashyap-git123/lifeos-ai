#!/usr/bin/env bash
set -Eeuo pipefail
[[ -f .env ]] || { echo "Missing .env"; exit 1; }
docker compose --env-file .env ps
port="$(grep -E '^HTTP_PORT=' .env | tail -n1 | cut -d= -f2)"
port="${port:-8088}"
curl --fail --silent --show-error "http://127.0.0.1:$port/login" >/dev/null
echo "Frontend responds. Confirm backend and AI health with docker compose ps and logs."
