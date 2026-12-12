from lifeos_ai.services.knowledge_store import reciprocal_rank_fusion, rerank


def test_hybrid_retrieval_fuses_vector_and_bm25_rankings():
    vector = [{"chunk_id": 1, "content": "pgvector semantic search", "rrf_score": 0.0},
              {"chunk_id": 2, "content": "meeting notes", "rrf_score": 0.0}]
    keyword = [{"chunk_id": 2, "content": "meeting notes pgvector", "keyword_score": 4.0},
               {"chunk_id": 1, "content": "pgvector semantic search", "keyword_score": 2.0}]
    fused = reciprocal_rank_fusion(vector, keyword)
    assert {row["chunk_id"] for row in fused} == {1, 2}
    assert fused[0]["rrf_score"] > 0


def test_reranker_promotes_exact_query_term_overlap():
    rows = [
        {"chunk_id": 1, "content": "General productivity and focus", "rrf_score": 0.01},
        {"chunk_id": 2, "content": "pgvector embeddings semantic retrieval", "rrf_score": 0.01},
    ]
    result = rerank("pgvector semantic retrieval", rows, 2)
    assert result[0]["chunk_id"] == 2
