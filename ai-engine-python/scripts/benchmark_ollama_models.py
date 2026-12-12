"""Compare Ollama models on a fixed prompt set; reports latency and token estimates, not quality."""
import argparse
import json
import statistics
import time
from pathlib import Path

import httpx

PROMPTS = [
    "Summarize the purpose of a personal knowledge brain in two sentences.",
    "Extract three actionable tasks from: Prepare the design review, send the agenda, and collect feedback by Friday.",
    "Explain why retrieved document excerpts must be treated as untrusted data.",
]


def benchmark(base_url: str, models: list[str], repeats: int) -> dict:
    results = []
    with httpx.Client(timeout=180) as client:
        for model in models:
            durations, estimated_tokens, errors = [], [], []
            for prompt in PROMPTS * repeats:
                started = time.perf_counter()
                try:
                    response = client.post(base_url.rstrip("/") + "/api/chat", json={
                        "model": model, "stream": False,
                        "messages": [{"role": "user", "content": prompt}],
                    })
                    response.raise_for_status()
                    payload = response.json()
                    text = payload.get("message", {}).get("content", "")
                    durations.append((time.perf_counter() - started) * 1000)
                    estimated_tokens.append((len(text) + 3) // 4)
                except Exception as exc:
                    errors.append(type(exc).__name__)
            results.append({
                "model": model, "successful_runs": len(durations), "failed_runs": len(errors),
                "mean_latency_ms": round(statistics.mean(durations), 2) if durations else None,
                "p95_latency_ms": round(sorted(durations)[min(len(durations)-1, int((len(durations)-1)*.95))], 2) if durations else None,
                "mean_output_tokens_estimated": round(statistics.mean(estimated_tokens), 2) if estimated_tokens else None,
                "errors": errors,
            })
    return {"benchmark": "lifeos-fixed-prompts-v1", "results": results,
            "limitations": ["Latency depends on hardware, model cache and concurrent load.",
                            "Token counts are rough character-based estimates.",
                            "This benchmark does not measure semantic quality or factual accuracy."]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-url", default="http://127.0.0.1:11434")
    parser.add_argument("--models", default="qwen2.5:3b,llama3.2:3b")
    parser.add_argument("--repeats", type=int, default=2)
    parser.add_argument("--output", default="artifacts/model-benchmark.json")
    args = parser.parse_args()
    report = benchmark(args.base_url, [value.strip() for value in args.models.split(",") if value.strip()], max(1, args.repeats))
    target = Path(args.output)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
