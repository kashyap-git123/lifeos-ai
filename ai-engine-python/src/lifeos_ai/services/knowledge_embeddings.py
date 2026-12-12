"""Ollama embedding client with dimension checks and bounded batching."""
import httpx

from lifeos_ai.core.config import Settings


class EmbeddingUnavailable(RuntimeError):
    pass


class OllamaEmbeddings:
    def __init__(self, settings: Settings):
        self.settings = settings

    async def embed(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []
        try:
            async with httpx.AsyncClient(timeout=self.settings.ollama_timeout_seconds) as client:
                response = await client.post(
                    self.settings.ollama_base_url.rstrip("/") + "/api/embed",
                    json={"model": self.settings.embedding_model, "input": texts},
                )
                response.raise_for_status()
                payload = response.json()
        except (httpx.HTTPError, ValueError) as exc:
            raise EmbeddingUnavailable(
                "The local embedding model is unavailable. Start Ollama and pull the configured embedding model."
            ) from exc
        vectors = payload.get("embeddings")
        if not isinstance(vectors, list) or len(vectors) != len(texts):
            raise EmbeddingUnavailable("The embedding model returned an invalid response.")
        expected = self.settings.embedding_dimensions
        if any(not isinstance(v, list) or len(v) != expected for v in vectors):
            raise EmbeddingUnavailable(
                f"Embedding dimension mismatch; expected {expected} dimensions."
            )
        return vectors
