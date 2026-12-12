# Phase 14 — AI Evaluation and Observability

## Scope and implementation

This phase adds a repeatable evaluation and telemetry layer to LifeOS AI. It does not treat synthetic or hand-authored golden labels as proof of semantic quality.

### Delivered components

1. **Evaluation datasets:** versioned JSONL golden set at `ai-engine-python/data/evaluation/phase14_rag_agent_golden.jsonl`. Cases contain queries, expected/retrieved document IDs, expected/cited source IDs, answer-support labels and agent-workflow outcomes. Replace illustrative labels with reviewed corpus-specific examples before making quality claims.
2. **RAG evaluation:** deterministic Recall@K, Precision@K, MRR, nDCG@K, citation precision/recall and answer-support aggregation.
3. **Agent workflow regression:** the existing LangGraph unit/API/integration suite remains part of CI; the Phase 14 golden set also records workflow pass labels. Agent write actions remain behind the existing explicit approval path.
4. **RAGAS and DeepEval:** optional adapters in `services/optional_evaluators.py`. They run only when installed and evaluable cases include `answer` and `retrieved_contexts`; model-provider configuration is required.
5. **Langfuse:** optional span export from model observations. Configure `LIFEOS_LANGFUSE_PUBLIC_KEY`, `LIFEOS_LANGFUSE_SECRET_KEY` and `LANGFUSE_HOST` in the AI service environment. Telemetry export failures never fail user requests.
6. **Latency and tokens:** RAG embedding and answer calls record duration, model name and character-based estimated input/output tokens. Provider-reported token fields are retained when supplied. FastAPI request middleware records route/status/latency without capturing prompt or document content.
7. **Model benchmarks:** `scripts/benchmark_ollama_models.py` compares configured Ollama models on fixed prompts and reports mean/P95 latency and estimated output tokens. It does not claim semantic quality.
8. **Retrieval quality:** deterministic metrics include Recall@K, Precision@K, MRR, nDCG@K and citation precision/recall.
9. **Dashboard:** authenticated workspace page at `/evaluation`, backed by the Java gateway and internal Python observability summary.
10. **Regression tests:** metric, telemetry, golden dataset and existing agent graph tests run in the Phase 14 GitHub Actions workflow.

## Run locally

From `ai-engine-python`:

```bash
pip install -e ".[dev]"
python scripts/evaluate_phase14.py
python scripts/benchmark_ollama_models.py --models qwen2.5:3b,llama3.2:3b --repeats 2
pytest -q
```

Optional providers:

```bash
pip install -e ".[observability]"
```

The evaluator writes `artifacts/phase14-evaluation.json`; the benchmark writes `artifacts/model-benchmark.json`. Benchmark models must already be available in the configured Ollama instance.

## API

- Internal, service-token protected: `GET /internal/v1/observability/summary`
- Internal, service-token protected: `POST /internal/v1/observability/evaluate`
- Internal, service-token protected: `GET /internal/v1/observability/providers`
- Internal, service-token protected: `POST /internal/v1/observability/evaluate/providers` (optional RAGAS and DeepEval)
- Authenticated Java gateway: `GET /api/v1/observability/summary`
- Frontend: `/evaluation`

## Metric interpretation and limitations

- Dataset metrics are only as valid as their human labels and corpus IDs.
- Token estimates use approximately four characters per token; they are not tokenizer-exact. Ollama response token counts are not assumed unless explicitly returned.
- In-process telemetry retains the latest 2,000 events and resets when the Python process restarts. Langfuse is the durable trace option.
- RAGAS and DeepEval require their optional dependencies and a configured evaluator model/provider. CI validates deterministic metrics and adapters without making paid/external model calls.
- Model benchmark latency varies with hardware, model cache, quantization and concurrent load. Run repeated benchmarks on the target workstation.
- No quality score is synthesized when no evaluation run has been performed.
