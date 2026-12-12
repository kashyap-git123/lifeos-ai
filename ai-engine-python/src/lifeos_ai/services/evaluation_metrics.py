"""Deterministic retrieval, citation and agent evaluation metrics."""
from __future__ import annotations

import math
from collections.abc import Sequence


def retrieval_metrics(expected_ids: Sequence[str | int], retrieved_ids: Sequence[str | int], k: int = 10) -> dict[str, float]:
    expected = {str(value) for value in expected_ids}
    ranked = [str(value) for value in retrieved_ids[:k]]
    relevant = [value for value in ranked if value in expected]
    recall = len(expected.intersection(ranked)) / len(expected) if expected else 0.0
    precision = len(relevant) / len(ranked) if ranked else 0.0
    reciprocal_rank = next((1.0 / (index + 1) for index, value in enumerate(ranked) if value in expected), 0.0)
    dcg = sum((1.0 / math.log2(index + 2)) for index, value in enumerate(ranked) if value in expected)
    ideal = sum(1.0 / math.log2(index + 2) for index in range(min(len(expected), k)))
    return {"recall_at_k": round(recall, 4), "precision_at_k": round(precision, 4),
            "mrr": round(reciprocal_rank, 4), "ndcg_at_k": round(dcg / ideal, 4) if ideal else 0.0}


def citation_metrics(expected_ids: Sequence[str | int], cited_ids: Sequence[str | int]) -> dict[str, float]:
    expected, cited = {str(x) for x in expected_ids}, {str(x) for x in cited_ids}
    true_positive = len(expected & cited)
    precision = true_positive / len(cited) if cited else 0.0
    recall = true_positive / len(expected) if expected else 0.0
    return {"citation_precision": round(precision, 4), "citation_recall": round(recall, 4)}


def aggregate_cases(cases: Sequence[dict], k: int = 10) -> dict:
    if not cases:
        raise ValueError("At least one evaluation case is required.")
    rows = []
    for case in cases:
        retrieval = retrieval_metrics(case.get("expected_document_ids", []), case.get("retrieved_document_ids", []), k)
        citations = citation_metrics(case.get("expected_citation_ids", case.get("expected_document_ids", [])),
                                     case.get("cited_document_ids", []))
        rows.append({**retrieval, **citations,
                     "answer_supported": float(bool(case.get("answer_supported", False))),
                     "agent_workflow_passed": float(bool(case.get("agent_workflow_passed", False)))})
    keys = rows[0].keys()
    return {"case_count": len(rows), "metrics": {key: round(sum(row[key] for row in rows) / len(rows), 4) for key in keys},
            "notes": ["Metrics are averaged over supplied human-labelled cases.",
                      "An empty expected-document set scores zero recall; curate labels before interpreting scores."]}
