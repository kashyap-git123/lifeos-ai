#!/usr/bin/env bash
set -Eeuo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
[[ -f .env ]] || { echo "Missing .env"; exit 1; }
set -a; source .env; set +a
model="${LIFEOS_OLLAMA_MODEL:-qwen2.5:3b}"
embedding="${LIFEOS_EMBEDDING_MODEL:-nomic-embed-text}"
vision="${LIFEOS_VISION_MODEL:-moondream}"
docker compose --env-file .env up -d ollama
docker compose --env-file .env exec ollama ollama pull "$model"
docker compose --env-file .env exec ollama ollama pull "$embedding"
docker compose --env-file .env exec ollama ollama pull "$vision"
echo "Local chat, embedding and vision models are pulled."
