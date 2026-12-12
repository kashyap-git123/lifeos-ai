"""Run deterministic golden-set evaluation and optional evaluator availability checks."""
import argparse
import json
from pathlib import Path

from lifeos_ai.services.evaluation_metrics import aggregate_cases


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", default="data/evaluation/phase14_rag_agent_golden.jsonl")
    parser.add_argument("--output", default="artifacts/phase14-evaluation.json")
    args = parser.parse_args()
    cases = [json.loads(line) for line in Path(args.dataset).read_text(encoding="utf-8").splitlines() if line.strip()]
    report = aggregate_cases(cases, 10)
    providers = {}
    for name in ("ragas", "deepeval", "langfuse"):
        try:
            __import__(name)
            providers[name] = "installed"
        except ImportError:
            providers[name] = "not installed; install the observability extra to enable"
    report["dataset"] = str(args.dataset)
    report["optional_integrations"] = providers
    target = Path(args.output)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
