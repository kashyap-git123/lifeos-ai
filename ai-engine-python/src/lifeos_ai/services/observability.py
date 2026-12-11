"""In-memory, privacy-conscious request/model telemetry. No prompts or user data are recorded."""
import threading
from collections import deque
from datetime import datetime, timezone

_EVENTS = deque(maxlen=3000)
_TOTAL = {"requests": 0, "errors": 0, "modelCalls": 0, "inputTokens": 0, "outputTokens": 0}
_LOCK = threading.Lock()

def record_request(path: str, status: int, latency_ms: float) -> None:
    with _LOCK:
        _EVENTS.append({"type": "http", "path": path, "status": status,
                        "latencyMs": round(latency_ms, 2), "at": datetime.now(timezone.utc).isoformat()})
        _TOTAL["requests"] += 1
        _TOTAL["errors"] += int(status >= 500)

def record_model(provider: str, model: str, latency_ms: float, input_tokens: int = 0, output_tokens: int = 0) -> None:
    with _LOCK:
        _EVENTS.append({"type": "model", "provider": provider, "model": model,
                        "latencyMs": round(latency_ms, 2), "inputTokens": input_tokens,
                        "outputTokens": output_tokens, "at": datetime.now(timezone.utc).isoformat()})
        _TOTAL["modelCalls"] += 1
        _TOTAL["inputTokens"] += max(0, input_tokens)
        _TOTAL["outputTokens"] += max(0, output_tokens)

def snapshot() -> dict:
    with _LOCK:
        events, totals = list(_EVENTS), dict(_TOTAL)
    def pct(values, p):
        if not values: return 0.0
        values = sorted(values)
        return round(values[min(len(values)-1, int((len(values)-1)*p))], 2)
    http = [e["latencyMs"] for e in events if e["type"] == "http"]
    model = [e["latencyMs"] for e in events if e["type"] == "model"]
    return {"totals": totals, "http": {"p50LatencyMs": pct(http,.5), "p95LatencyMs": pct(http,.95)},
            "models": {"p50LatencyMs": pct(model,.5), "p95LatencyMs": pct(model,.95)},
            "recentEvents": events[-100:], "retention": "In-memory; resets on process restart."}

def export_langfuse(event: dict) -> bool:
    """Best-effort opt-in export. Never contacts Langfuse unless explicitly enabled."""
    import os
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
