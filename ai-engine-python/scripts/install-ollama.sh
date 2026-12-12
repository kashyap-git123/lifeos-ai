#!/usr/bin/env bash
set -euo pipefail

MODEL="${LIFEOS_OLLAMA_MODEL:-qwen2.5:3b}"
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

echo "Pulling ${MODEL}..."
ollama pull "${MODEL}"

echo "Running JSON-mode inference smoke test..."
OLLAMA_URL="${OLLAMA_URL}" LIFEOS_OLLAMA_MODEL="${MODEL}" python3 - <<'PY'
import json
import os
import urllib.request

url = os.environ["OLLAMA_URL"].rstrip("/") + "/api/chat"
payload = {
    "model": os.environ["LIFEOS_OLLAMA_MODEL"],
    "stream": False,
    "format": "json",
    "messages": [{"role": "user", "content": 'Return only JSON: {"ok": true, "service": "LifeOS"}'}],
    "options": {"num_ctx": 2048, "temperature": 0},
}
request = urllib.request.Request(url, data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"})
with urllib.request.urlopen(request, timeout=180) as response:
    result = json.load(response)
content = result.get("message", {}).get("content", "")
parsed = json.loads(content)
if parsed.get("ok") is not True:
    raise SystemExit(f"Unexpected model response: {content}")
print(f"Ollama inference succeeded with {result.get('model', os.environ['LIFEOS_OLLAMA_MODEL'])}.")
PY
