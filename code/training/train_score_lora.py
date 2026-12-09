"""Score-only LoRA SFT for Qwen3-VL-4B (Colab GPU).

Input: JSONL from `judge build-sft` (one record per image x rubric item, with a soft label over
the scores 1..5). The model sees the system prompt + image + score-only prompt and must put its
next-token probability on the digits "1".."5". Loss: cross-entropy between the soft label and
the softmax over those five digit tokens (`--loss hard` uses the rounded MOS instead).

At evaluation the score is the expected value sum_k k * P(k | digits), which is continuous and
ranks better than the argmax digit. SRCC/PLCC come from interior_judge.metrics (CLAUDE.md).

LoRA: rank 64 / alpha 128 on every linear layer of the language model; the vision encoder and
the vision-language merger stay frozen (as in SA-IQA's 0.849 Qwen3-VL-4B run and Qwen's own LoRA
recipe; --train-merger trains the merger too). Defaults and their sources: training/README.md.

Example (Colab, after `pip install -e . -r training/requirements.txt` and `judge build-sft`):
    python training/train_score_lora.py --train data/sft/score_only/sa-bench_train.jsonl \
        --out checkpoints/score-lora-sabench --epochs 2
Quick check that everything runs (a few steps, tiny eval):
    python training/train_score_lora.py --train data/sft/score_only/real_train.jsonl \
        --out /tmp/smoke --max-steps 5 --val-frac 0.05
"""

from __future__ import annotations

import argparse
import json
import math
import random
import re
import time
from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F
from peft import LoraConfig, get_peft_model
from PIL import Image
from torch.utils.data import DataLoader
from transformers import AutoModelForImageTextToText, AutoProcessor, get_cosine_schedule_with_warmup

from interior_judge.metrics import agreement

ROOT = Path(__file__).resolve().parents[1]
DIGITS = ["1", "2", "3", "4", "5"]
LM_LINEAR = ["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"]


def load_records(paths: list[str]) -> list[dict]:
    recs = []
    for p in paths:
        recs += [json.loads(l) for l in Path(p).read_text().splitlines() if l.strip()]
    return recs


def split_by_image(recs: list[dict], val_frac: float, seed: int) -> tuple[list[dict], list[dict]]:
    """Validation images are held out with all their rubric items, so no image is in both."""
    images = sorted({r["image"] for r in recs})
    random.Random(seed).shuffle(images)
    val_imgs = set(images[: int(round(len(images) * val_frac))])
    return [r for r in recs if r["image"] not in val_imgs], [r for r in recs if r["image"] in val_imgs]


def load_image(path: str, max_side: int) -> Image.Image:
    """Same preprocessing as the judge pipeline: RGB, longest side <= max_side."""
    img = Image.open(ROOT / path).convert("RGB")
    img.thumbnail((max_side, max_side))
    return img


class Collator:
    def __init__(self, processor, max_side: int):
        self.processor, self.max_side = processor, max_side

    def __call__(self, batch: list[dict]) -> dict:
        texts, images = [], []
        for r in batch:
            prompt_msgs = r["messages"][:-1]  # system + user; the answer is the next token
            texts.append(self.processor.apply_chat_template(prompt_msgs, tokenize=False,
                                                            add_generation_prompt=True))
            images.append(load_image(r["image"], self.max_side))
        enc = self.processor(text=texts, images=images, padding=True, return_tensors="pt")
        enc["soft"] = torch.tensor([r["soft_label"] for r in batch], dtype=torch.float32)
        enc["target"] = torch.tensor([r["target"] - 1 for r in batch], dtype=torch.long)
        enc["mos"] = torch.tensor([r["mos"] for r in batch], dtype=torch.float32)
        return enc


def digit_logits(model, batch: dict, digit_ids: torch.Tensor) -> torch.Tensor:
    inputs = {k: v for k, v in batch.items() if k not in ("soft", "target", "mos")}
    try:  # left padding: the last position predicts the answer; keep only its logits
        out = model(**inputs, logits_to_keep=1)
    except TypeError:  # older transformers
        out = model(**inputs)
    return out.logits[:, -1, :].float()[:, digit_ids]


@torch.no_grad()
def evaluate(model, loader, digit_ids, device, by_dim: list[str]) -> dict:
    model.eval()
    preds, mos = [], []
    for batch in loader:
        batch = {k: v.to(device) for k, v in batch.items()}
        p = F.softmax(digit_logits(model, batch, digit_ids), -1)
        preds += (p * torch.arange(1, 6, device=device)).sum(-1).tolist()
        mos += batch["mos"].tolist()
    model.train()
    res = {"ALL": agreement(preds, mos)}
    dims = np.array(by_dim)
    for d in sorted(set(by_dim)):
        idx = np.where(dims == d)[0]
        res[d] = agreement(np.array(preds)[idx], np.array(mos)[idx])
    return {k: {m: (None if isinstance(v, float) and math.isnan(v) else v) for m, v in r.items()}
            for k, r in res.items()}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--train", nargs="+", required=True)
    ap.add_argument("--val", nargs="*", help="separate validation JSONL; default: --val-frac of train images")
    ap.add_argument("--val-frac", type=float, default=0.05)
    ap.add_argument("--model", default="Qwen/Qwen3-VL-4B-Instruct")
    ap.add_argument("--revision", default="main", help="pin a Hugging Face revision for reproducibility")
    ap.add_argument("--out", required=True)
    ap.add_argument("--rank", type=int, default=64)
    ap.add_argument("--alpha", type=int, default=128)
    ap.add_argument("--dropout", type=float, default=0.05)
    ap.add_argument("--train-merger", action="store_true", help="also train the vision-language merger fully")
    ap.add_argument("--init-adapter", help="continue training this LoRA checkpoint (e.g. the SA-BENCH model) instead of a new one")
    ap.add_argument("--lr", type=float, default=1e-4)
    ap.add_argument("--epochs", type=float, default=3)
    ap.add_argument("--max-steps", type=int, default=0)
    ap.add_argument("--batch", type=int, default=4)
    ap.add_argument("--grad-accum", type=int, default=16, help="effective batch = batch x grad-accum (default 64)")
    ap.add_argument("--warmup", type=float, default=0.03)
    ap.add_argument("--loss", choices=["soft", "hard"], default="soft")
    ap.add_argument("--max-side", type=int, default=1024)
    ap.add_argument("--eval-every", type=int, default=50, help="optimizer steps")
    ap.add_argument("--subset", type=int, default=0, help="train on N random training images (hyperparameter search)")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--resume", action="store_true",
                    help="continue an interrupted run from <out>/last (adapter, optimizer, schedule, step)")
    a = ap.parse_args()

    torch.manual_seed(a.seed)
    random.seed(a.seed)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    device = "cuda"
    dtype = torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16

    recs = load_records(a.train)
    if a.val:
        train, val = recs, load_records(a.val)
    else:
        train, val = split_by_image(recs, a.val_frac, a.seed)
    if a.subset:
        keep = sorted({r["image"] for r in train})
        random.Random(a.seed).shuffle(keep)
        keep = set(keep[: a.subset])
        train = [r for r in train if r["image"] in keep]
    leak = {r["image"] for r in train} & {r["image"] for r in val}
    assert not leak, f"{len(leak)} images in both train and val"
    assert all(r.get("split") == "train" for r in train), "non-train records in --train"

    processor = AutoProcessor.from_pretrained(a.model, revision=a.revision)
    processor.tokenizer.padding_side = "left"
    digit_ids = []
    for d in DIGITS:
        ids = processor.tokenizer.encode(d, add_special_tokens=False)
        assert len(ids) == 1, f"digit {d!r} is not a single token: {ids}"
        digit_ids.append(ids[0])
    digit_ids = torch.tensor(digit_ids, device=device)

    model = AutoModelForImageTextToText.from_pretrained(a.model, revision=a.revision, torch_dtype=dtype,
                                                        attn_implementation="sdpa").to(device)
    model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False})
    model.enable_input_require_grads()

    names = [n for n, _ in model.named_modules()]
    # Language-model linear layers only (the vision tower has its own qkv/proj names and stays frozen).
    target = rf".*language_model.*\.({'|'.join(LM_LINEAR)})$"
    n_target = sum(bool(re.fullmatch(target, n)) for n in names)
    assert n_target > 0, "no language-model linear layers matched; check module names"
    merger = sorted({n.split(".")[-1] for n in names if n.endswith("merger")})
    cfg = LoraConfig(r=a.rank, lora_alpha=a.alpha, lora_dropout=a.dropout, target_modules=target,
                     modules_to_save=(merger or None) if a.train_merger else None)
    state_path = out / "last" / "trainer_state.pt"
    if a.resume:
        assert state_path.exists(), f"nothing to resume: {state_path} missing"
    start_adapter = str(out / "last") if a.resume else a.init_adapter
    if start_adapter:  # resume, or second stage: same adapter trained further (its own LoRA config is kept)
        from peft import PeftModel
        model = PeftModel.from_pretrained(model, start_adapter, is_trainable=True)
    else:
        model = get_peft_model(model, cfg)
    model.print_trainable_parameters()
    print(f"LoRA on {n_target} language-model linear layers; merger trained: {bool(merger) and a.train_merger}")

    coll = Collator(processor, a.max_side)
    tl = DataLoader(train, batch_size=a.batch, shuffle=True, collate_fn=coll, num_workers=2, drop_last=True)
    vl = DataLoader(val, batch_size=a.batch * 2, shuffle=False, collate_fn=coll, num_workers=2)
    steps = a.max_steps or math.ceil(len(tl) * a.epochs / a.grad_accum)
    opt = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad], lr=a.lr, weight_decay=0.0)
    sched = get_cosine_schedule_with_warmup(opt, int(steps * a.warmup), steps)

    run = {"args": vars(a), "n_train": len(train), "n_val": len(val), "steps": steps, "log": []}
    print(f"train {len(train)} records, val {len(val)}, {steps} optimizer steps")
    step, micro, best, t0 = 0, 0, -1.0, time.time()
    if a.resume:
        st = torch.load(state_path, map_location=device, weights_only=False)
        opt.load_state_dict(st["opt"])
        sched.load_state_dict(st["sched"])
        step, best, run["log"] = st["step"], st["best"], st["log"]
        run["resumed_at"] = run.get("resumed_at", []) + [step]
        torch.manual_seed(a.seed + step)  # new shuffle order for the remaining steps
        print(f"resumed at step {step}/{steps}, best val SRCC so far {best:.3f}")

    def save_last() -> None:
        """Resumable checkpoint: adapter + optimizer + schedule + step (written at every eval)."""
        model.save_pretrained(out / "last")
        processor.save_pretrained(out / "last")
        torch.save({"step": step, "best": best, "log": run["log"], "opt": opt.state_dict(),
                    "sched": sched.state_dict()}, state_path)

    model.train()
    while step < steps:
        for batch in tl:
            batch = {k: v.to(device) for k, v in batch.items()}
            logits = digit_logits(model, batch, digit_ids)
            if a.loss == "soft":
                loss = -(batch["soft"] * F.log_softmax(logits, -1)).sum(-1).mean()
            else:
                loss = F.cross_entropy(logits, batch["target"])
            (loss / a.grad_accum).backward()
            micro += 1
            if micro % a.grad_accum:
                continue
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            opt.step()
            sched.step()
            opt.zero_grad(set_to_none=True)
            step += 1
            if step % 10 == 0:
                print(f"step {step}/{steps} loss {loss.item():.4f} lr {sched.get_last_lr()[0]:.2e} "
                      f"{(time.time() - t0) / 60:.1f} min", flush=True)
            if step % a.eval_every == 0 or step == steps:
                ev = evaluate(model, vl, digit_ids, device, [r["dimension"] for r in val])
                run["log"].append({"step": step, "loss": loss.item(), "val": ev})
                srcc = ev["ALL"]["srcc"] if ev["ALL"].get("srcc") is not None else -1.0
                print(f"[eval step {step}] val SRCC {srcc:.3f} PLCC {ev['ALL'].get('plcc') or float('nan'):.3f}", flush=True)
                if srcc > best:
                    best = srcc
                    model.save_pretrained(out / "best")
                    processor.save_pretrained(out / "best")
                save_last()
                (out / "run.json").write_text(json.dumps(run, indent=2, default=str))
            if step >= steps:
                break
    save_last()
    run["best_val_srcc"] = best
    (out / "run.json").write_text(json.dumps(run, indent=2, default=str))
    print(f"done: best val SRCC {best:.3f} -> {out / 'best'}")


if __name__ == "__main__":
    main()
