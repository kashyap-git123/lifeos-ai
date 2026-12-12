"""Compare local Ollama model candidates on identical prompts; saves raw timing/token evidence."""

import argparse
import json
import time
from pathlib import Path

import httpx

PROMPTS = [
    "Return JSON with a concise title and priority for: Prepare a release demo before Friday.",
    "Return JSON with a concise title and priority for: Fix a production outage affecting every user.",
    "Summarize in two sentences: The team approved the migration plan but postponed deployment until security review is complete.",
]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--models", default="qwen2.5:3b")
    parser.add_argument("--base-url", default="http://127.0.0.1:11434")
    parser.add_argument("--output", default="artifacts/phase14-model-benchmark.json")
    args = parser.parse_args()
    results = []
    with httpx.Client(timeout=180) as client:
        for model in [m.strip() for m in args.models.split(",") if m.strip()]:
            for index, prompt in enumerate(PROMPTS):
                started = time.perf_counter()
                response = client.post(
                    args.base_url.rstrip("/") + "/api/chat",
                    json={
                        "model": model,
                        "stream": False,
                        "messages": [{"role": "user", "content": prompt}],
                        "options": {"temperature": 0},
                    },
                )
                response.raise_for_status()
                body = response.json()
                results.append(
                    {
                        "model": model,
                        "case": index + 1,
                        "latencyMs": round((time.perf_counter() - started) * 1000, 2),
                        "inputTokens": body.get("prompt_eval_count", 0),
                        "outputTokens": body.get("eval_count", 0),
                        "answer": body.get("message", {}).get("content", ""),
                    }
                )
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(
        json.dumps(
            {
                "results": results,
                "warning": "This records runtime performance only. Human or automated quality scoring on a held-out set is required before choosing a model.",
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    print(output)


if __name__ == "__main__":
    main()
