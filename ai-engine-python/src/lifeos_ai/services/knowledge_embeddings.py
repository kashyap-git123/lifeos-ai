"""Ollama embedding client with dimension checks and bounded batches."""
import httpx

from lifeos_ai.core.config import Settings

EMBEDDING_BATCH_SIZE = 32


class EmbeddingUnavailable(RuntimeError):
    pass


class OllamaEmbeddings:
    def __init__(self, settings: Settings):
        self.settings = settings

    async def embed(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []
        results: list[list[float]] = []
        try:
            async with httpx.AsyncClient(timeout=self.settings.ollama_timeout_seconds) as client:
                for start in range(0, len(texts), EMBEDDING_BATCH_SIZE):
                    batch = texts[start : start + EMBEDDING_BATCH_SIZE]
                    response = await client.post(
                        self.settings.ollama_base_url.rstrip("/") + "/api/embed",
                        json={"model": self.settings.embedding_model, "input": batch},
                    )
                    response.raise_for_status()
                    payload = response.json()
                    vectors = payload.get("embeddings") if isinstance(payload, dict) else None
                    if not isinstance(vectors, list) or len(vectors) != len(batch):
                        raise EmbeddingUnavailable("The embedding model returned an invalid response.")
                    expected = self.settings.embedding_dimensions
                    if any(not isinstance(vector, list) or len(vector) != expected for vector in vectors):
                        raise EmbeddingUnavailable(
                            f"Embedding dimension mismatch; expected {expected} dimensions."
                        )
                    results.extend(vectors)
        except (httpx.HTTPError, ValueError) as exc:
            raise EmbeddingUnavailable(
                "The local embedding model is unavailable. Start Ollama and pull the configured embedding model."
            ) from exc
        return results
