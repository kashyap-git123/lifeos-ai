#!/usr/bin/env bash
set -Eeuo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
[[ -f .env ]] || { echo "Missing .env. Copy .env.example to .env and replace all placeholders."; exit 1; }
set -a; source .env; set +a
current="${LIFEOS_IMAGE_TAG:-local}"
previous="${LIFEOS_PREVIOUS_IMAGE_TAG:-previous}"
if docker compose --env-file .env ps --status running --services | grep -qx postgres; then
  bash scripts/backup-postgres.sh
fi
for image in lifeos-frontend lifeos-backend lifeos-ai-engine; do
  if docker image inspect "$image:$current" >/dev/null 2>&1; then docker image tag "$image:$current" "$image:$previous"; fi
done
docker compose --env-file .env config --quiet
docker compose --env-file .env build
if ! docker compose --env-file .env up -d --wait; then
  echo "Deployment health checks failed; attempting rollback to tag $previous."
  LIFEOS_IMAGE_TAG="$previous" docker compose --env-file .env up -d --no-build --wait || true
  exit 1
fi
echo "LifeOS AI is available at http://127.0.0.1:${HTTP_PORT:-8088}"
