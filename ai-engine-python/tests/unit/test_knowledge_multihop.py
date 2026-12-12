import asyncio
from datetime import datetime, timezone

from lifeos_ai.core.config import Settings
from lifeos_ai.schemas.knowledge import Citation, KnowledgeAnswer, KnowledgeQueryRequest
from lifeos_ai.services.knowledge_rag import KnowledgeRag


def test_multi_hop_runs_second_retrieval_using_first_answer():
    rag = KnowledgeRag(Settings(), store=object())
    calls = []
    citation_one = Citation(
        source_index=1, document_id=1, filename="one.txt", title="First",
        chunk_id=11, chunk_index=0, quote="first source", relevance=0.8,
    )
    citation_two = Citation(
        source_index=1, document_id=2, filename="two.txt", title="Second",
        chunk_id=22, chunk_index=1, quote="second source", relevance=0.9,
    )

    async def fake_ask(user_id, request):
        calls.append((user_id, request.query))
        if len(calls) == 1:
            return KnowledgeAnswer(answer="First-pass bridge concept", citations=[citation_one],
                                   retrieval={"hybrid_candidates": 1})
        return KnowledgeAnswer(answer="Verified second-pass answer", citations=[citation_two],
                               retrieval={"hybrid_candidates": 2})

    rag.ask = fake_ask
    result = asyncio.run(rag.ask_multi_hop(
        7, KnowledgeQueryRequest(query="How does the project retrieve documents?", multi_hop=True)
    ))
    assert calls[0][0] == calls[1][0] == 7
    assert "First-pass bridge concept" in calls[1][1]
    assert result.answer == "Verified second-pass answer"
    assert result.citations[0].document_id == 2
    assert result.retrieval["multi_hop_passes"] == 2
