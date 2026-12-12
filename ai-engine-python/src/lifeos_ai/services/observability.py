"""In-memory, privacy-conscious request/model telemetry with opt-in Langfuse export."""

import os
import threading
from collections import deque
from datetime import UTC, datetime

_EVENTS = deque(maxlen=3000)
_TOTAL = {"requests": 0, "errors": 0, "modelCalls": 0, "inputTokens": 0, "outputTokens": 0}
_LOCK = threading.Lock()


def export_langfuse(event: dict) -> bool:
    if os.getenv("LIFEOS_LANGFUSE_ENABLED", "false").lower() != "true":
        return False
    try:
        from langfuse import get_client

        client = get_client()
        client.create_event(name="lifeos.telemetry", metadata=event)
        client.flush()
        return True
    except Exception:
        return False


def record_request(path: str, status: int, latency_ms: float) -> None:
    event = {
        "type": "http",
        "path": path,
        "status": status,
        "latencyMs": round(latency_ms, 2),
        "at": datetime.now(UTC).isoformat(),
    }
    with _LOCK:
        _EVENTS.append(event)
        _TOTAL["requests"] += 1
        _TOTAL["errors"] += int(status >= 500)
    export_langfuse(event)


def record_model(
    provider: str, model: str, latency_ms: float, input_tokens: int = 0, output_tokens: int = 0
) -> None:
    event = {
        "type": "model",
        "provider": provider,
        "model": model,
        "latencyMs": round(latency_ms, 2),
        "inputTokens": max(0, input_tokens),
        "outputTokens": max(0, output_tokens),
        "at": datetime.now(UTC).isoformat(),
    }
    with _LOCK:
        _EVENTS.append(event)
        _TOTAL["modelCalls"] += 1
        _TOTAL["inputTokens"] += event["inputTokens"]
        _TOTAL["outputTokens"] += event["outputTokens"]
    export_langfuse(event)


def snapshot() -> dict:
    with _LOCK:
        events, totals = list(_EVENTS), dict(_TOTAL)

    def pct(values, p):
        if not values:
            return 0.0
        values = sorted(values)
        return round(values[min(len(values) - 1, int((len(values) - 1) * p))], 2)

    http = [e["latencyMs"] for e in events if e["type"] == "http"]
    model = [e["latencyMs"] for e in events if e["type"] == "model"]
    return {
        "totals": totals,
        "http": {"p50LatencyMs": pct(http, 0.5), "p95LatencyMs": pct(http, 0.95)},
        "models": {"p50LatencyMs": pct(model, 0.5), "p95LatencyMs": pct(model, 0.95)},
        "recentEvents": events[-100:],
        "retention": "In-memory; resets on process restart.",
    }
