import asyncio

import pytest

from lifeos_ai.core.config import Settings
from lifeos_ai.services.knowledge_embeddings import EmbeddingUnavailable, OllamaEmbeddings


def test_embeddings_are_requested_in_bounded_batches(monkeypatch):
    batch_sizes = []

    class FakeResponse:
        def __init__(self, count):
            self.count = count

        def raise_for_status(self):
            return None

        def json(self):
            return {"embeddings": [[0.1, 0.2, 0.3] for _ in range(self.count)]}

    class FakeClient:
        def __init__(self, timeout):
            assert timeout == 90

        async def __aenter__(self):
            return self

        async def __aexit__(self, *_):
            return None

        async def post(self, _url, json):
            batch_sizes.append(len(json["input"]))
            return FakeResponse(len(json["input"]))

    monkeypatch.setattr("lifeos_ai.services.knowledge_embeddings.httpx.AsyncClient", FakeClient)
    settings = Settings(embedding_dimensions=3)
    result = asyncio.run(OllamaEmbeddings(settings).embed(["chunk"] * 65))
    assert batch_sizes == [32, 32, 1]
    assert len(result) == 65
    assert len(result[0]) == 3


def test_embedding_dimension_mismatch_is_rejected(monkeypatch):
    class FakeResponse:
        def raise_for_status(self):
            return None

        def json(self):
            return {"embeddings": [[0.1, 0.2]]}

    class FakeClient:
        def __init__(self, timeout):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *_):
            return None

        async def post(self, *_args, **_kwargs):
            return FakeResponse()

    monkeypatch.setattr("lifeos_ai.services.knowledge_embeddings.httpx.AsyncClient", FakeClient)
    with pytest.raises(EmbeddingUnavailable, match="dimension mismatch"):
        asyncio.run(OllamaEmbeddings(Settings(embedding_dimensions=3)).embed(["one chunk"]))
