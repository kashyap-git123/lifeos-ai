# Phase 13 — Fine-tuning and Multimodal AI

## Scope
Adds a pretrained-model LoRA experiment, synthetic instruction dataset, speech transcription, OCR, image question answering and meeting-note extraction to the Python AI service. All routes are internal and require the existing shared service token. Spring Boot remains the authentication and authorization boundary.

## Transformer and attention fundamentals
A tokenizer maps text to token IDs; embeddings map IDs to vectors. Positional information represents sequence order. Self-attention computes scaled dot-product attention: Attention(Q,K,V) = softmax(QK^T / sqrt(d_k))V. Causal masking prevents decoder positions from attending to future tokens. Multi-head attention learns multiple relationships in parallel. Residual connections, normalization and feed-forward blocks stabilize representations. Autoregressive training minimizes next-token cross entropy; perplexity is the exponential of mean token loss.

## LoRA experiment
The training script uses a small pretrained causal model and PEFT LoRA adapters on query/value projections (rank 8, alpha 16). Base weights remain frozen. The evaluation script compares baseline and adapter validation loss/perplexity on identical held-out instruction examples. Default model is Qwen2.5-0.5B-Instruct; model downloads require network access once, or a local cache. The sample dataset is small and synthetic, so experiment results are a learning baseline, not a quality claim.

## Multimodal capabilities
- Speech-to-text: faster-whisper, default tiny model, CPU/int8; model weights are downloaded/cached on first use.
- OCR: Tesseract with Pillow and pytesseract; install the Tesseract system binary and language data separately.
- Image understanding: BLIP VQA (Salesforce/blip-vqa-base) via Transformers; weights must be cached for offline use.
- Meeting notes: audio transcription plus deterministic extractive summary and candidate decisions/actions. Human review is required; no automatic task creation occurs.

## API
All endpoints use prefix /internal/v1/multimodal and the existing X-Internal-Service-Token dependency: GET /capabilities; POST /speech-to-text (multipart file); POST /ocr (multipart file, optional language); POST /image-understanding (multipart file and question); POST /meeting-summary (JSON transcript/title/language); POST /meeting-from-audio (multipart file and optional title).

## Run
Install optional dependencies with pip install -e '.[multimodal]'. Install Tesseract separately. Start the existing service with its normal run script. The routes are not exposed to browsers; call through Spring Boot after user authentication and file authorization. Apply upload limits, malware scanning, retention policy and consent before processing recordings or images.

## Limitations
The training examples are synthetic and insufficient for production fine-tuning. Audio and BLIP inference need optional packages and model weights. Speaker diarization is not implemented. Meeting action extraction is heuristic, not semantic ground truth. Confirm all candidate decisions and actions before creating tasks. Evaluate real-world accuracy, fairness, privacy and licensing before deployment.
