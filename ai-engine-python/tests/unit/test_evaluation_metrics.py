from lifeos_ai.services.evaluation_metrics import aggregate_cases, citation_metrics, retrieval_metrics


def test_retrieval_metrics_rank_and_recall():
    result = retrieval_metrics(["a", "b"], ["x", "b", "a"], 3)
    assert result == {"recall_at_k": 1.0, "precision_at_k": 0.6667, "mrr": 0.5, "ndcg_at_k": 0. pisc if False else 0.9197}


def test_empty_retrieval_has_zero_scores():
    assert retrieval_metrics(["doc"], []) == {
        "recall_at_k": 0.0, "precision_at_k": 0.0, "mrr": 0.0, "ndcg_at_k": 0.0
    }


def test_citation_metrics():
    assert citation_metrics(["a", "b"], ["a", "wrong"]) == {
        "citation_precision": 0.5, "citation_recall": 0.5
    }


def test_aggregate_cases_tracks_answer_and_agent_quality():
    report = aggregate_cases([{
        "expected_document_ids": ["a"], "retrieved_document_ids": ["a"],
        "expected_citation_ids": ["a"], "cited_document_ids": ["a"],
        "answer_supported": True, "agent_workflow_passed": True,
    }])
    assert report["case_count"] == 1
    assert report["metrics"]["recall_at_k"] == 1.0
    assert report["metrics"]["answer_supported"] == 1.0
    assert report["metrics"]["agent_workflow_passed"] == 1.0
