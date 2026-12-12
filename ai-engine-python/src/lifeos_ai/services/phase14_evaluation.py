"""Deterministic RAG retrieval and agent contract evaluation utilities."""

import json
import math
from pathlib import Path
from typing import Any

DATASET = Path(__file__).resolve().parents[3] / "data" / "evaluation" / "rag-golden.jsonl"


def load_golden_dataset() -> list[dict[str, Any]]:
    if not DATASET.exists():
        return []
    return [
        json.loads(line)
        for line in DATASET.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def _dcg(values: list[int]) -> float:
    return sum(v / math.log2(i + 2) for i, v in enumerate(values))


def retrieval_metrics(retrieved: list[str], relevant: list[str], k: int = 5) -> dict[str, float]:
    ranked = retrieved[: max(1, k)]
    truth = set(relevant)
    flags = [int(item in truth) for item in ranked]
    first = next((i + 1 for i, flag in enumerate(flags) if flag), None)
    ideal = [1] * min(len(truth), len(ranked))
    return {
        "hitRate": float(any(flags)),
        "precisionAtK": round(sum(flags) / max(1, k), 4),
        "recallAtK": round(len(set(ranked) & truth) / max(1, len(truth)), 4),
        "mrr": round(1 / first, 4) if first else 0.0,
        "ndcgAtK": round(_dcg(flags) / max(_dcg(ideal), 1e-12), 4),
    }


def run_golden_evaluation() -> dict[str, Any]:
    cases = load_golden_dataset()
    results = []
    for case in cases:
        metrics = retrieval_metrics(
            case.get("retrievedDocumentIds", []),
            case.get("relevantDocumentIds", []),
            int(case.get("k", 5)),
        )
        results.append({"id": case["id"], **metrics})
    keys = ("hitRate", "precisionAtK", "recallAtK", "mrr", "ndcgAtK")
    aggregate = {
        key: round(sum(row[key] for row in results) / max(1, len(results)), 4) for key in keys
    }
    return {
        "dataset": DATASET.name,
        "caseCount": len(cases),
        "metrics": aggregate,
        "cases": results,
        "qualification": "Synthetic fixtures validate metric plumbing; they are not a production RAG quality benchmark.",
    }


def agent_contract_metrics(result: dict[str, Any]) -> dict[str, float]:
    state_ok = result.get("status") in {"AWAITING_APPROVAL", "COMPLETED", "REJECTED", "FAILED"}
    actions = bool(result.get("proposedActions"))
    approval_ok = (
        not actions or bool(result.get("requiresApproval")) or result.get("status") == "COMPLETED"
    )
    return {
        "validState": float(state_ok),
        "approvalGate": float(approval_ok),
        "runIdPresent": float(bool(result.get("runId"))),
    }
