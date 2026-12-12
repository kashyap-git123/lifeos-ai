"""Compare base and LoRA-adapted validation loss/perplexity on identical examples."""
from __future__ import annotations
import argparse, json, math
from pathlib import Path
import torch

def evaluate(model, tokenizer, rows: list[dict], max_length: int) -> dict:
    model.eval(); losses=[]
    for row in rows:
        text=f"### Instruction:\\n{row['instruction']}\\n\\n### Response:\\n{row['response']}{tokenizer.eos_token}"
        encoded=tokenizer(text, return_tensors="pt", truncation=True, max_length=max_length)
        with torch.no_grad(): output=model(**encoded, labels=encoded["input_ids"])
        losses.append(float(output.loss.detach().cpu()))
    mean_loss=sum(losses)/len(losses)
    return {"loss": round(mean_loss, 6), "perplexity": round(math.exp(min(mean_loss, 20)), 6), "examples": len(losses)}

def main() -> None:
    parser=argparse.ArgumentParser(); parser.add_argument("--model", default="Qwen/Qwen2.5-0.5B-Instruct"); parser.add_argument("--adapter", required=True); parser.add_argument("--validation", default="data/finetuning/phase13_validation.jsonl"); parser.add_argument("--output", default="artifacts/phase13/baseline-vs-lora.json"); parser.add_argument("--max-length", type=int, default=512); args=parser.parse_args()
    try:
        from peft import PeftModel
        from transformers import AutoModelForCausalLM, AutoTokenizer
    except ImportError as exc: raise SystemExit("Install optional dependencies: pip install -e '.[multimodal]'") from exc
    rows=[json.loads(line) for line in Path(args.validation).read_text(encoding="utf-8").splitlines() if line.strip()]
    tokenizer=AutoTokenizer.from_pretrained(args.model); base=AutoModelForCausalLM.from_pretrained(args.model)
    baseline=evaluate(base,tokenizer,rows,args.max_length); adapted=PeftModel.from_pretrained(base,args.adapter); tuned=evaluate(adapted,tokenizer,rows,args.max_length)
    result={"baseModel":args.model,"baseline":baseline,"lora":tuned,"relativeLossChange":round((tuned["loss"]-baseline["loss"])/baseline["loss"],6) if baseline["loss"] else None,"note":"The included validation set is tiny and synthetic; treat this as an engineering experiment only."}
    output=Path(args.output); output.parent.mkdir(parents=True,exist_ok=True); output.write_text(json.dumps(result,indent=2),encoding="utf-8"); print(json.dumps(result,indent=2))
if __name__ == "__main__": main()
