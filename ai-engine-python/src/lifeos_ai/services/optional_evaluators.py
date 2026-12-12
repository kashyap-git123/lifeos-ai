"""Optional RAGAS and DeepEval adapters. They are opt-in and never required at runtime."""
from __future__ import annotations


def provider_status() -> dict[str, str]:
    result = {}
    for name in ("ragas", "deepeval", "langfuse"):
        try:
            __import__(name)
            result[name] = "available"
        except ImportError:
            result[name] = "not_installed"
    return result


def evaluate_with_ragas(cases: list[dict]) -> dict:
    try:
        from ragas import EvaluationDataset, evaluate
        from ragas.metrics import AnswerRelevancy, Faithfulness
    except ImportError as exc:
        return {"status": "skipped", "reason": "Install the observability extra to use RAGAS."}
    samples = [{
        "user_input": case["query"],
        "retrieved_contexts": case.get("retrieved_contexts", []),
        "response": case.get("answer", ""),
    } for case in cases if case.get("answer") and case.get("retrieved_contexts")]
    if not samples:
        return {"status": "skipped", "reason": "Cases need answer and retrieved_contexts fields."}
    try:
        dataset = EvaluationDataset.from_list(samples)
        result = evaluate(dataset, metrics=[Faithfulness(), AnswerRelevancy()])
        return {"status": "completed", "scores": result.to_pandas().mean(numeric_only=True).to_dict()}
    except Exception as exc:
        return {"status": "failed", "reason": f"RAGAS evaluation could not run with configured model providers: {type(exc).__name__}"}


def evaluate_with_deepeval(cases: list[dict]) -> dict:
    try:
        from deepeval.metrics import AnswerRelevancyMetric, FaithfulnessMetric
        from deepeval.test_case import LLMTestCase
    except ImportError:
        return {"status": "skipped", "reason": "Install the observability extra to use DeepEval."}
    scores = []
    for case in cases:
        if not case.get("answer") or not case.get("retrieved_contexts"):
            continue
        try:
            test_case = LLMTestCase(input=case["query"], actual_output=case["answer"],
                                    retrieval_context=case["retrieved_contexts"])
            metrics = [FaithfulnessMetric(threshold=0.7), AnswerRelevancyMetric(threshold=0.7)]
            for metric in metrics:
                metric.measure(test_case)
                scores.append(float(metric.score))
        except Exception:
            continue
    if not scores:
        return {"status": "skipped", "reason": "No evaluable cases or no configured evaluator model provider."}
    return {"status": "completed", "mean_metric_score": round(sum(scores) / len(scores), 4),
            "scored_metric_count": len(scores)}
