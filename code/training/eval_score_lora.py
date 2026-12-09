"""Score a manifest with a trained score-only LoRA checkpoint, in the experiment-folder format.

Writes experiments/<exp>/raw/<name>.jsonl (one record per item; `score` is the expected score
sum_k k * P(k) over the digit tokens, `digit_probs` keeps the full distribution), so
`judge report --manifest <manifest> --exp <exp>` gives the same metrics as for the frontier judges.

    python training/eval_score_lora.py --adapter checkpoints/score-lora-sabench/best \
        --manifest sa-bench_test --exp E3_score_lora_v1 --name score-lora-sabench
    python training/eval_score_lora.py --adapter ... --manifest real-v1 --test-split-only \
        --exp E4_score_lora_real_v1 --name score-lora-sabench
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path

import torch
import torch.nn.functional as F
from peft import PeftModel
from transformers import AutoModelForImageTextToText, AutoProcessor

sys.path.insert(0, str(Path(__file__).resolve().parent))
from train_score_lora import DIGITS, load_image  # noqa: E402

from interior_judge import experiment  # noqa: E402
from interior_judge.data import load_manifest  # noqa: E402
from interior_judge.prompts import PROMPT_VERSION, SYSTEM, build_score_only_prompt  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--adapter", default="none", help="checkpoint dir from train_score_lora.py (best/ or last/); 'none' = zero-shot base model")
    ap.add_argument("--model", default="Qwen/Qwen3-VL-4B-Instruct")
    ap.add_argument("--revision", default="main")
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--test-split-only", action="store_true", help="real photos: only data/real_interiors/splits/test_v1.txt")
    ap.add_argument("--exp", required=True)
    ap.add_argument("--name", required=True, help="model name used in the report")
    ap.add_argument("--batch", type=int, default=8)
    ap.add_argument("--max-side", type=int, default=1024)
    a = ap.parse_args()

    items = load_manifest(a.manifest)
    if a.test_split_only:
        test = set((ROOT / "data/real_interiors/splits/test_v1.txt").read_text().split())
        items = [it for it in items if "images/" + Path(it["image_path"]).name in test]
    experiment.init(a.exp, a.manifest, items)
    out = experiment.exp_dir(a.exp) / "raw" / (a.name.replace("/", "__") + ".jsonl")

    dtype = torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16
    zero_shot = a.adapter == "none"
    processor = AutoProcessor.from_pretrained(a.model, revision=a.revision) if zero_shot else AutoProcessor.from_pretrained(a.adapter)
    processor.tokenizer.padding_side = "left"
    digit_ids = torch.tensor([processor.tokenizer.encode(d, add_special_tokens=False)[0] for d in DIGITS], device="cuda")
    base = AutoModelForImageTextToText.from_pretrained(a.model, revision=a.revision, torch_dtype=dtype).to("cuda")
    model = (base if zero_shot else PeftModel.from_pretrained(base, a.adapter)).eval()

    started = experiment.now()
    with out.open("w") as f, torch.no_grad():
        for i in range(0, len(items), a.batch):
            chunk = items[i:i + a.batch]
            msgs = [[{"role": "system", "content": [{"type": "text", "text": SYSTEM}]},
                     {"role": "user", "content": [{"type": "image", "image": it["image_path"]},
                                                  {"type": "text", "text": build_score_only_prompt(it["dimension"])}]}]
                    for it in chunk]
            texts = [processor.apply_chat_template(m, tokenize=False, add_generation_prompt=True) for m in msgs]
            imgs = [load_image(it["image_path"], a.max_side) for it in chunk]
            enc = processor(text=texts, images=imgs, padding=True, return_tensors="pt").to("cuda")
            p = F.softmax(model(**enc).logits[:, -1, :].float()[:, digit_ids], -1)
            for it, row in zip(chunk, p.tolist()):
                f.write(json.dumps({
                    "item_id": it["item_id"], "dimension": it["dimension"], "model": a.name,
                    "prompt_version": PROMPT_VERSION, "prompt": "score_only",
                    "score": sum((k + 1) * q for k, q in enumerate(row)), "digit_probs": row,
                    "human_mos": it.get("human_mos"), "image_path": it["image_path"],
                    "adapter": a.adapter, "base_model": a.model, "base_revision": a.revision, "error": None,
                }) + "\n")
            print(f"{min(i + a.batch, len(items))}/{len(items)}", flush=True)
    experiment.log_run(a.exp, {"model": a.name, "started_at": started, "finished_at": experiment.now(),
                               "adapter": a.adapter, "n_items": len(items), "ok": len(items)})
    print(f"-> {out.relative_to(ROOT)}; now run: judge report --manifest {a.manifest} --exp {a.exp}")


if __name__ == "__main__":
    main()
