#!/usr/bin/env bash
set -Eeuo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
[[ -f .env ]] || { echo "Missing .env"; exit 1; }
set -a; source .env; set +a
previous="${LIFEOS_PREVIOUS_IMAGE_TAG:-previous}"
for image in lifeos-frontend lifeos-backend lifeos-ai-engine; do
  docker image inspect "$image:$previous" >/dev/null 2>&1 || { echo "Missing rollback image $image:$previous"; exit 1; }
done
LIFEOS_IMAGE_TAG="$previous" docker compose --env-file .env up -d --no-build --wait
echo "Rollback complete using image tag $previous."
