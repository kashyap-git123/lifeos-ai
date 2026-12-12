#!/usr/bin/env bash
set -euo pipefail

MODEL="${LIFEOS_OLLAMA_MODEL:-qwen2.5:3b}"
EMBED_MODEL="${LIFEOS_EMBEDDING_MODEL:-nomic-embed-text}"
OLLAMA_URL="${LIFEOS_OLLAMA_BASE_URL:-http://127.0.0.1:11434}"

if ! command -v ollama >/dev/null 2>&1; then
  echo "Installing Ollama..."
  curl -fsSL https://ollama.com/install.sh | sh
fi
if ! curl -fsS "${OLLAMA_URL}/api/tags" >/dev/null 2>&1; then
  echo "Starting Ollama server..."
  (nohup ollama serve >/tmp/lifeos-ollama.log 2>&1 &)
fi
for attempt in $(seq 1 60); do
  if curl -fsS "${OLLAMA_URL}/api/tags" >/dev/null 2>&1; then break; fi
  sleep 2
done
curl -fsS "${OLLAMA_URL}/api/tags" >/dev/null || { echo "Ollama server did not become ready." >&2; exit 1; }

echo "Pulling chat model ${MODEL}..."
ollama pull "${MODEL}"
echo "Pulling embedding model ${EMBED_MODEL}..."
ollama pull "${EMBED_MODEL}"

OLLAMA_URL="${OLLAMA_URL}" LIFEOS_OLLAMA_MODEL="${MODEL}" LIFEOS_EMBEDDING_MODEL="${EMBED_MODEL}" python3 - <<'PY'
import json
import os
import urllib.request

base = os.environ["OLLAMA_URL"].rstrip("/")
def post(path, payload):
    request = urllib.request.Request(base + path, data=json.dumps(payload).encode(),
                                     headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=240) as response:
        return json.load(response)

chat = post("/api/chat", {
    "model": os.environ["LIFEOS_OLLAMA_MODEL"], "stream": False, "format": "json",
    "messages": [{"role": "user", "content": 'Return only JSON: {"ok": true}'}],
    "options": {"num_ctx": 2048, "temperature": 0},
})
assert json.loads(chat["message"]["content"]).get("ok") is True
embedding = post("/api/embed", {
    "model": os.environ["LIFEOS_EMBEDDING_MODEL"],
    "input": ["LifeOS private knowledge retrieval"],
})
vectors = embedding.get("embeddings", [])
assert len(vectors) == 1 and len(vectors[0]) == 768, "Expected 768-dimensional embeddings"
print("Verified local chat inference and 768-dimensional embeddings.")
PY
