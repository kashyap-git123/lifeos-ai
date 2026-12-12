"""Bounded in-process model/request telemetry with optional Langfuse export."""
from __future__ import annotations

import os
import threading
import time
from collections import deque
from contextlib import contextmanager
from typing import Iterator

_EVENTS: deque[dict] = deque(maxlen=2000)
_LOCK = threading.Lock()


def estimate_tokens(text: str | None) -> int:
    """Conservative text estimate; exact provider token counts should override it."""
    return max(0, (len(text or "") + 3) // 4)


def record_event(event: dict) -> None:
    safe = {key: value for key, value in event.items() if key not in {"prompt", "completion", "input", "output", "content"}}
    with _LOCK:
        _EVENTS.append({**safe, "recorded_at": time.time()})
    _export_langfuse(safe)


def _export_langfuse(event: dict) -> None:
    if not os.getenv("LIFEOS_LANGFUSE_PUBLIC_KEY") or not os.getenv("LIFEOS_LANGFUSE_SECRET_KEY"):
        return
    try:
        from langfuse import get_client
        client = get_client()
        with client.start_as_current_observation(as_type="span", name=str(event.get("operation", "model-call"))) as span:
            span.update(metadata={k: v for k, v in event.items() if k not in {"prompt", "completion"}})
    except Exception:
        # Telemetry export must never break the user's AI request.
        return


@contextmanager
def observe_model_call(operation: str, model: str, input_text: str = "") -> Iterator[dict]:
    started = time.perf_counter()
    result: dict = {}
    try:
        yield result
    finally:
        duration_ms = (time.perf_counter() - started) * 1000
        output_text = str(result.get("output_text", ""))
        record_event({
            "kind": "model", "operation": operation, "model": model,
            "latency_ms": round(duration_ms, 2),
            "input_tokens_estimated": estimate_tokens(input_text),
            "output_tokens_estimated": estimate_tokens(output_text),
            "input_tokens": result.get("input_tokens"),
            "output_tokens": result.get("output_tokens"),
            "success": bool(result.get("success", False)),
        })


def record_http_request(method: str, path: str, status_code: int, latency_ms: float) -> None:
    record_event({"kind": "http", "method": method, "path": path, "status_code": status_code,
                  "latency_ms": round(latency_ms, 2)})


def observability_summary() -> dict:
    with _LOCK:
        events = list(_EVENTS)
    model_events = [item for item in events if item.get("kind") == "model"]
    http_events = [item for item in events if item.get("kind") == "http"]
    retrieval_events = [item for item in events if item.get("kind") == "retrieval"]
    latencies = sorted(float(item.get("latency_ms", 0)) for item in model_events)
    def percentile(values: list[float], p: float) -> float:
        if not values:
            return 0.0
        return round(values[min(len(values) - 1, int((len(values) - 1) * p))], 2)
    return {
        "event_count": len(events), "model_call_count": len(model_events), "http_request_count": len(http_events),
        "retrieval_call_count": len(retrieval_events),
        "retrieved_chunk_count": sum(int(item.get("returned_chunks", 0)) for item in retrieval_events),
        "model_latency_ms": {"p50": percentile(latencies, .50), "p95": percentile(latencies, .95),
                             "average": round(sum(latencies) / len(latencies), 2) if latencies else 0.0},
        "estimated_input_tokens": sum(int(item.get("input_tokens_estimated", 0)) for item in model_events),
        "estimated_output_tokens": sum(int(item.get("output_tokens_estimated", 0)) for item in model_events),
        "provider_input_tokens": sum(int(item.get("input_tokens") or 0) for item in model_events),
        "provider_output_tokens": sum(int(item.get("output_tokens") or 0) for item in model_events),
        "models": sorted({str(item.get("model")) for item in model_events if item.get("model")}),
        "langfuse_configured": bool(os.getenv("LIFEOS_LANGFUSE_PUBLIC_KEY") and os.getenv("LIFEOS_LANGFUSE_SECRET_KEY")),
        "retention": "In-process bounded buffer (latest 2,000 events); configure Langfuse for durable traces.",
    }


def clear_events() -> None:
    with _LOCK:
        _EVENTS.clear()
