# Phase 13 and 14 implementation notes

## Phase 13 — multimodal foundations
- Local speech-to-text endpoint uses faster-whisper on CPU int8. Configure LIFEOS_WHISPER_MODEL; tiny is the resource-conscious default.
- OCR uses Pillow and pytesseract. The native Tesseract executable must also be installed on the host.
- Image understanding uses an Ollama vision model configured with LIFEOS_VISION_MODEL. The default setting is llava:7b; on a 4 GB GPU, select a smaller quantized vision model or run on CPU.
- Meeting summaries chain local speech transcription into local Ollama JSON summarization.
- Transformer and attention study notes and a LoRA training script/dataset are required before Phase 13 can be considered complete. The training run must produce a held-out baseline-vs-adapter report; a checked-in synthetic dataset alone is not evidence of quality.

## Phase 14 — evaluation and observability
- A versioned synthetic RAG fixture and deterministic retrieval metrics are included.
- Protected endpoints expose datasets, RAG evaluation and a dashboard JSON payload.
- Request and model telemetry must record latency and token counts without storing prompts, request bodies, secrets or user IDs.
- RAGAS, DeepEval and Langfuse are optional; install and validate them against local/self-hosted services. Never silently use paid judge APIs.
- Current telemetry is in-memory and resets on restart. Durable production observability and frontend dashboard wiring remain follow-up integration requirements.

## Verification gates
Run the Python suite, static analysis, LoRA experiment, speech-to-text, OCR, image understanding, meeting summarization, RAGAS, DeepEval and Langfuse tests on the target workstation. Compare model candidates on an identical held-out dataset and record quality, latency and memory. Do not mark a task complete solely because its endpoint or script exists.
