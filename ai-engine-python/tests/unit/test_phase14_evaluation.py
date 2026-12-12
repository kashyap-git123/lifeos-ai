from lifeos_ai.services.phase14_evaluation import (
    agent_contract_metrics,
    load_golden_dataset,
    retrieval_metrics,
)


def test_golden_dataset_is_versioned():
    assert len(load_golden_dataset()) >= 5


def test_retrieval_metrics_perfect_rank():
    result = retrieval_metrics(["a", "b"], ["a", "b"], 2)
    assert result["hitRate"] == 1.0
    assert result["mrr"] == 1.0
    assert result["recallAtK"] == 1.0
    assert result["ndcgAtK"] == 1.0


def test_retrieval_metrics_miss():
    result = retrieval_metrics(["x", "y"], ["a"], 2)
    assert result["hitRate"] == 0.0
    assert result["mrr"] == 0.0


def test_agent_approval_contract():
    result = agent_contract_metrics(
        {
            "status": "AWAITING_APPROVAL",
            "requiresApproval": True,
            "proposedActions": [{"type": "create_task"}],
            "runId": "run-1",
        }
    )
    assert result == {"validState": 1.0, "approvalGate": 1.0, "runIdPresent": 1.0}
