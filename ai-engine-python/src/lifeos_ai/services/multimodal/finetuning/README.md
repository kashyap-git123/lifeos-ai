# Phase 13 LoRA fine-tuning experiment

This experiment fine-tunes a small pretrained causal language model using Hugging Face Transformers and PEFT LoRA. It uses the included synthetic LifeOS instruction dataset; do not treat the tiny corpus as production training data.

Install optional dependencies with pip install -e '.[multimodal]'.

Run from ai-engine-python:

    python -m lifeos_ai.services.multimodal.finetuning.train_lora --model Qwen/Qwen2.5-0.5B-Instruct --train data/finetuning/phase13_train.jsonl --validation data/finetuning/phase13_validation.jsonl --output artifacts/phase13/qwen-lora
    python -m lifeos_ai.services.multimodal.finetuning.evaluate_lora --model Qwen/Qwen2.5-0.5B-Instruct --adapter artifacts/phase13/qwen-lora --validation data/finetuning/phase13_validation.jsonl

Model downloads require network access once; use a locally cached model path for offline training. CPU is supported but slow; a compatible GPU is recommended. Check model and dataset licenses before redistribution.
