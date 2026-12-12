"""Run a PEFT LoRA fine-tuning experiment on instruction JSONL data."""
from __future__ import annotations
import argparse
from pathlib import Path

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default="Qwen/Qwen2.5-0.5B-Instruct")
    parser.add_argument("--train", default="data/finetuning/phase13_train.jsonl")
    parser.add_argument("--validation", default="data/finetuning/phase13_validation.jsonl")
    parser.add_argument("--output", default="artifacts/phase13/qwen-lora")
    parser.add_argument("--epochs", type=float, default=2.0)
    parser.add_argument("--max-length", type=int, default=512)
    args = parser.parse_args()
    try:
        from datasets import load_dataset
        from peft import LoraConfig, TaskType, get_peft_model
        from transformers import AutoModelForCausalLM, AutoTokenizer, DataCollatorForLanguageModeling, Trainer, TrainingArguments
    except ImportError as exc: raise SystemExit("Install optional dependencies: pip install -e '.[multimodal]'") from exc
    dataset = load_dataset("json", data_files={"train": args.train, "validation": args.validation})
    tokenizer = AutoTokenizer.from_pretrained(args.model)
    if tokenizer.pad_token is None: tokenizer.pad_token = tokenizer.eos_token
    def tokenize(batch):
        texts = [f"### Instruction:\\n{instruction}\\n\\n### Response:\\n{response}{tokenizer.eos_token}" for instruction, response in zip(batch["instruction"], batch["response"], strict=True)]
        return tokenizer(texts, truncation=True, max_length=args.max_length)
    tokenized = dataset.map(tokenize, batched=True, remove_columns=dataset["train"].column_names)
    model = AutoModelForCausalLM.from_pretrained(args.model)
    model = get_peft_model(model, LoraConfig(task_type=TaskType.CAUSAL_LM, r=8, lora_alpha=16, lora_dropout=0.05, target_modules=["q_proj", "v_proj"]))
    model.print_trainable_parameters()
    output = Path(args.output); output.mkdir(parents=True, exist_ok=True)
    training = TrainingArguments(output_dir=str(output), num_train_epochs=args.epochs, learning_rate=2e-4, per_device_train_batch_size=1, per_device_eval_batch_size=1, gradient_accumulation_steps=4, logging_steps=1, eval_strategy="epoch", save_strategy="epoch", report_to="none", fp16=False, bf16=False, load_best_model_at_end=True, metric_for_best_model="eval_loss")
    trainer = Trainer(model=model, args=training, train_dataset=tokenized["train"], eval_dataset=tokenized["validation"], data_collator=DataCollatorForLanguageModeling(tokenizer, mlm=False))
    trainer.train(); model.save_pretrained(output); tokenizer.save_pretrained(output)
    print({"output": str(output), "evaluation": trainer.evaluate()})
if __name__ == "__main__": main()
