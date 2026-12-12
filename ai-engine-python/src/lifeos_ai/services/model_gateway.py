"""Provider boundary for local Ollama chat completions with JSON mode."""
from dataclasses import dataclass

import httpx

from lifeos_ai.core.config import Settings
from lifeos_ai.services.prompt_templates import (
    PLANNER_SYSTEM_PROMPT,
    planner_prompt,
)


@dataclass(frozen=True)
class ModelResult:
    content: str
    model: str
    provider: str
    prompt_tokens_estimate: int


class ModelUnavailable(RuntimeError):
    """Raised when the local Ollama service cannot be reached."""


class ModelOutputError(RuntimeError):
    """Raised when a prompt or model response cannot be used safely."""


def estimate_tokens(text: str) -> int:
    """Conservative preflight estimate; not a model-specific tokenizer."""
    return max(1, (len(text) + 3) // 4)


class OllamaGateway:
    def __init__(self, settings: Settings):
        self.settings = settings

    async def generate_planner_json(self, payload: dict) -> ModelResult:
        prompt = planner_prompt(payload)
        estimate = estimate_tokens(PLANNER_SYSTEM_PROMPT + prompt)
        if estimate > self.settings.ollama_num_ctx:
            raise ModelOutputError(
                f"Planner input exceeds configured context budget "
                f"({estimate} estimated tokens; limit {self.settings.ollama_num_ctx})."
            )

        body = {
            "model": self.settings.ollama_model,
            "stream": False,
            "format": "json",
            "messages": [
                {"role": "system", "content": PLANNER_SYSTEM_PROMPT},
                {"role": "user", "content": prompt},
            ],
            "options": {"num_ctx": self.settings.ollama_num_ctx, "temperature": 0.1},
        }
        try:
            async with httpx.AsyncClient(
                timeout=self.settings.ollama_timeout_seconds
            ) as client:
                response = await client.post(
                    self.settings.ollama_base_url.rstrip("/") + "/api/chat",
                    json=body,
                )
                response.raise_for_status()
                data = response.json()
        except (httpx.HTTPError, ValueError) as exc:
            raise ModelUnavailable(
                "Local Ollama is unavailable. Start Ollama and pull the configured model."
            ) from exc

        if not isinstance(data, dict):
            raise ModelOutputError("Ollama returned an invalid response envelope.")
        message = data.get("message")
        if not isinstance(message, dict):
            raise ModelOutputError("Ollama returned an invalid message envelope.")
        content = message.get("content")
        if not isinstance(content, str) or not content.strip():
            raise ModelOutputError("Ollama returned an empty response.")
        return ModelResult(
            content=content,
            model=str(data.get("model", self.settings.ollama_model)),
            provider="ollama",
            prompt_tokens_estimate=estimate,
        )


def chat_json(prompt: str, system: str = "") -> dict:
    """Synchronous local Ollama JSON-mode helper used by memory extraction and replies."""
    import json
    import httpx
    from lifeos_ai.core.config import get_settings

    settings = get_settings()
    body = {
        "model": settings.ollama_model,
        "stream": False,
        "format": "json",
        "messages": ([{"role": "system", "content": system}] if system else [])
                   + [{"role": "user", "content": prompt}],
        "options": {"num_ctx": settings.ollama_num_ctx, "temperature": 0.2},
    }
    try:
        with httpx.Client(timeout=settings.ollama_timeout_seconds) as client:
            response = client.post(settings.ollama_base_url.rstrip("/") + "/api/chat", json=body)
            response.raise_for_status()
            payload = response.json()
        raw = payload.get("message", {}).get("content", "")
        result = json.loads(raw)
        if not isinstance(result, dict):
            raise ValueError("Expected a JSON object.")
        return result
    except (httpx.HTTPError, ValueError, TypeError, KeyError) as exc:
        raise ModelUnavailable("Local Ollama JSON-mode inference is unavailable or invalid.") from exc
