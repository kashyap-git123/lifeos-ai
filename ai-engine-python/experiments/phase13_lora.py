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
    parser.add_argument("--held-out-ratio", type=float, default=0.25)
    args = parser.parse_args()
    try:
        import torch
        from datasets import Dataset
        from peft import LoraConfig, TaskType, get_peft_model
        from transformers import AutoModelForCausalLM, AutoTokenizer, Trainer, TrainingArguments
    except ImportError as exc:
        raise SystemExit("Install optional dependencies: pip install -e '.[phase13]'") from exc
    rows = [
        json.loads(x)
        for x in Path(args.dataset).read_text(encoding="utf-8").splitlines()
        if x.strip()
    ]
    if len(rows) < 4:
        raise SystemExit("At least four reviewed examples are required.")
    if not 0 < args.held_out_ratio < 1:
        raise SystemExit("--held-out-ratio must be between 0 and 1.")
    held_out_count = max(1, round(len(rows) * args.held_out_ratio))
    train_rows = rows[:-held_out_count]
    held_out_rows = rows[-held_out_count:]
    if not train_rows:
        raise SystemExit("The split leaves no training examples.")
    tokenizer = AutoTokenizer.from_pretrained(args.model)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    baseline = AutoModelForCausalLM.from_pretrained(args.model)
    model = baseline
    model.config.pad_token_id = tokenizer.pad_token_id
    is_gpt2 = "gpt2" in args.model.lower()
    adapter = LoraConfig(
        task_type=TaskType.CAUSAL_LM,
        r=4,
        lora_alpha=8,
        lora_dropout=0.05,
        target_modules=["c_attn"] if is_gpt2 else ["q_proj", "v_proj"],
        fan_in_fan_out=is_gpt2,
    )
    model = get_peft_model(model, adapter)

    def encode(row):
        text = (
            "Instruction: "
            + row["instruction"]
            + "\nResponse: "
            + row["output"]
            + tokenizer.eos_token
        )
        tokens = tokenizer(text, truncation=True, max_length=128, padding="max_length")
        tokens["labels"] = list(tokens["input_ids"])
        return tokens

    train_dataset = Dataset.from_list(train_rows).map(
        encode, remove_columns=list(train_rows[0].keys())
    )
    held_out_dataset = Dataset.from_list(held_out_rows).map(
        encode, remove_columns=list(held_out_rows[0].keys())
    )
    output = Path(args.output)
    output.mkdir(parents=True, exist_ok=True)
    training = TrainingArguments(
        output_dir=str(output),
        max_steps=args.max_steps,
        per_device_train_batch_size=1,
        gradient_accumulation_steps=4,
        learning_rate=2e-4,
        logging_steps=5,
        save_strategy="no",
        report_to=[],
        fp16=bool(torch.cuda.is_available()),
        use_cpu=not torch.cuda.is_available(),
    )
    trainer = Trainer(model=model, args=training, train_dataset=train_dataset)
    trainer.train()
    adapter_loss = trainer.evaluate(eval_dataset=held_out_dataset)["eval_loss"]
    baseline_trainer = Trainer(model=baseline, args=training, train_dataset=train_dataset)
    baseline_loss = baseline_trainer.evaluate(eval_dataset=held_out_dataset)["eval_loss"]
    model.save_pretrained(output / "adapter")
    tokenizer.save_pretrained(output / "adapter")
    report = {
        "model": args.model,
        "examples": len(rows),
        "trainExamples": len(train_rows),
        "heldOutExamples": len(held_out_rows),
        "steps": args.max_steps,
        "device": "cuda" if torch.cuda.is_available() else "cpu",
        "trainableParameters": sum(p.numel() for p in model.parameters() if p.requires_grad),
        "baselineHeldOutLoss": round(float(baseline_loss), 6),
        "adapterHeldOutLoss": round(float(adapter_loss), 6),
        "heldOutLossImprovement": round(float(baseline_loss - adapter_loss), 6),
        "qualification": "Pipeline smoke test only. Run a held-out baseline-vs-adapter evaluation before claiming quality improvement.",
    }
    (output / "experiment.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
