from lifeos_ai.services.observability import (
    clear_events, estimate_tokens, observability_summary, observe_model_call, record_http_request,
)


def test_token_estimation_is_deterministic():
    assert estimate_tokens("12345") == 2
    assert estimate_tokens("") == 0


def test_model_call_and_http_metrics_are_recorded():
    clear_events()
    with observe_model_call("test-call", "mock-model", "some prompt") as result:
        result["output_text"] = "a short response"
        result["success"] = True
    record_http_request("GET", "/health", 200, 2.5)
    summary = observability_summary()
    assert summary["model_call_count"] == 1
    assert summary["http_request_count"] == 1
    assert summary["estimated_input_tokens"] == 3
    assert summary["models"] == ["mock-model"]
