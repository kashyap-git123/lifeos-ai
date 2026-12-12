"""Local-only embeddings through the configured Ollama embedding model."""

import httpx
from fastapi import HTTPException

from lifeos_ai.core.config import get_settings


def embed(text: str) -> list[float]:
    settings = get_settings()
    try:
        response = httpx.post(
            settings.ollama_base_url.rstrip("/") + "/api/embed",
            json={"model": settings.embedding_model, "input": text},
            timeout=settings.ollama_timeout_seconds,
        )
        response.raise_for_status()
        vectors = response.json().get("embeddings") or []
        if not vectors or not vectors[0]:
            raise ValueError("Ollama returned no embedding")
        vector = [float(value) for value in vectors[0]]
        if len(vector) != settings.embedding_dimensions:
            raise ValueError(
                f"Expected {settings.embedding_dimensions} dimensions, got {len(vector)}"
            )
        return vector
    except (httpx.HTTPError, ValueError, KeyError) as exc:
        raise HTTPException(
            status_code=503,
            detail="Local embedding model unavailable. Start Ollama and pull the configured embedding model.",
        ) from exc
