"""Optional, resource-limited LoRA pipeline smoke test."""
import argparse
import json
from pathlib import Path

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default="sshleifer/tiny-gpt2")
    parser.add_argument("--dataset", default="data/finetuning/phase13-instructions.jsonl")
    parser.add_argument("--output", default="artifacts/phase13-lora")
    parser.add_argument("--max-steps", type=int, default=20)
    args = parser.parse_args()
    try:
        import torch
        from datasets import Dataset
        from peft import LoraConfig, TaskType, get_peft_model
        from transformers import AutoModelForCausalLM, AutoTokenizer, Trainer, TrainingArguments
    except ImportError as exc:
        raise SystemExit("Install optional dependencies: pip install -e '.[phase13]'") from exc
    rows = [json.loads(x) for x in Path(args.dataset).read_text(encoding="utf-8").splitlines() if x.strip()]
    if len(rows) < 4:
        raise SystemExit("At least four reviewed examples are required.")
    tokenizer = AutoTokenizer.from_pretrained(args.model)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    model = AutoModelForCausalLM.from_pretrained(args.model)
    model.config.pad_token_id = tokenizer.pad_token_id
    is_gpt2 = "gpt2" in args.model.lower()
    adapter = LoraConfig(task_type=TaskType.CAUSAL_LM, r=4, lora_alpha=8, lora_dropout=.05,
        target_modules=["c_attn"] if is_gpt2 else ["q_proj", "v_proj"], fan_in_fan_out=is_gpt2)
    model = get_peft_model(model, adapter)
    def encode(row):
        text = "Instruction: " + row["instruction"] + "\nResponse: " + row["output"] + tokenizer.eos_token
        tokens = tokenizer(text, truncation=True, max_length=128, padding="max_length")
        tokens["labels"] = list(tokens["input_ids"])
        return tokens
    dataset = Dataset.from_list(rows).map(encode, remove_columns=list(rows[0].keys()))
    output = Path(args.output)
    output.mkdir(parents=True, exist_ok=True)
    training = TrainingArguments(output_dir=str(output), max_steps=args.max_steps,
        per_device_train_batch_size=1, gradient_accumulation_steps=4, learning_rate=2e-4,
        logging_steps=5, save_strategy="no", report_to=[], fp16=bool(torch.cuda.is_available()),
        use_cpu=not torch.cuda.is_available())
    Trainer(model=model, args=training, train_dataset=dataset).train()
    model.save_pretrained(output / "adapter")
    tokenizer.save_pretrained(output / "adapter")
    report = {"model": args.model, "examples": len(rows), "steps": args.max_steps,
              "device": "cuda" if torch.cuda.is_available() else "cpu",
              "trainableParameters": sum(p.numel() for p in model.parameters() if p.requires_grad),
              "qualification": "Pipeline smoke test only. Run a held-out baseline-vs-adapter evaluation before claiming quality improvement."}
    (output / "experiment.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))

if __name__ == "__main__":
    main()
