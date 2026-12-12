# LifeOS AI — Python AI Service

Internal FastAPI service. Spring Boot remains the public API and authentication authority. All internal AI endpoints require X-Internal-Service-Token.

## Phase 13
Optional multimodal endpoints are under /internal/v1/multimodal: speech-to-text (faster-whisper), OCR (Pillow + pytesseract + native Tesseract), local Ollama image understanding, and meeting transcription/summaries. Install optional phase13 dependencies with pip install -e '.[phase13]'. Install Tesseract separately. Select a resource-appropriate Ollama vision model with LIFEOS_VISION_MODEL.

## Phase 14
A versioned synthetic RAG golden dataset, deterministic retrieval metrics, agent contract metrics, protected evaluation endpoints and privacy-conscious in-memory request telemetry are included. Optional integrations are installed with pip install -e '.[phase14]'. Langfuse is opt-in; no remote telemetry is sent by default. See docs/phase-13-14-implementation-notes.md.

## Security
Do not expose internal routes publicly. Java authenticates users and remains the authorization boundary. Telemetry does not store prompts, request bodies, credentials or user IDs. Use only local model providers for private user content.

## Verification
Run bash scripts/test.sh or scripts/test.ps1. Runtime checks involving Ollama, Whisper model weights, Tesseract, RAGAS, DeepEval and Langfuse require explicit local setup. Synthetic fixture metrics are not production quality evidence.
