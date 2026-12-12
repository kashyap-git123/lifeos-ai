# Phase 13–14 implementation and verification record

## Phase 13
The branch adds protected local multimodal routes for faster-whisper speech transcription, Tesseract OCR, Ollama vision, and transcription-to-meeting-notes. Optional dependency groups are used so the base API does not download large ML runtimes. A small synthetic instruction dataset and LoRA experiment script are included. The accompanying study should cover tokenization, embeddings, positional encoding, scaled dot-product attention, multi-head attention, causal masking, residuals, layer normalization, next-token prediction and low-rank adapters.

The LoRA script defaults to sshleifer/tiny-gpt2 to validate the training pipeline on constrained hardware. This model is not a meaningful production benchmark. Run a separate held-out evaluation and record baseline/adapter task metrics before calling the experiment successful.

## Phase 14
The branch adds a synthetic versioned RAG golden set, deterministic hit-rate, precision@k, recall@k, MRR and nDCG metrics, agent approval contract metrics, protected evaluation endpoints and request/model telemetry. The dashboard endpoint returns the evaluation and telemetry payload. Telemetry is in-memory and intentionally excludes prompt text, request bodies, secrets and user identifiers.

RAGAS, DeepEval and Langfuse are optional integrations. Their dependencies can be installed independently; the live integrations must be configured and tested against local/self-hosted services. No paid judge API or external telemetry is enabled by default.

## Required acceptance evidence
- Run the Python tests and Ruff; retain the logs.
- Run LoRA training and compare base vs adapter on a disjoint, reviewed test set.
- Execute speech-to-text, OCR, vision and meeting summary with installed local runtimes.
- Run RAGAS and DeepEval with a local judge and record dataset/model/version metadata.
- Verify Langfuse ingestion against a local/self-hosted instance.
- Benchmark candidate models on the same prompts and held-out labels; record quality, latency, memory and token usage.
- Verify the dashboard in the running application and check telemetry privacy.

These steps require a real runtime and workstation dependencies. Code presence and synthetic fixture tests alone do not make either phase 100% complete.

## Local verification performed
- Python environment created from `pyproject.toml` and the full pytest suite passed: 42 tests.
- Focused Phase 13/14 tests passed: speech/OCR payload validation, multimodal route behavior, RAG metrics and observability payloads.
- The LoRA experiment now splits reviewed examples into training and held-out sets and reports baseline loss, adapter loss and held-out loss improvement.
- Spring Boot integration completed for protected multimodal and evaluation proxy endpoints.
- Next.js dependencies restored, TypeScript passed, ESLint passed and the production build passed.
- Java backend Maven tests passed after restoring Spring Boot 4 test dependencies and fixing unauthenticated 401 handling.

## Live-runtime gates still requiring workstation evidence
- Faster-whisper transcription, native Tesseract OCR and Ollama vision/meeting summarization.
- A real LoRA training run and disjoint baseline-vs-adapter evaluation.
- RAGAS, DeepEval and Langfuse against local or self-hosted runtimes.
- Live model benchmarking and frontend dashboard verification with all services running.
