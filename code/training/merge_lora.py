"""Merge a LoRA checkpoint into the base model (for serving with vLLM).

    python training/merge_lora.py --adapter checkpoints/score-lora-sabench/best --out merged/score-lora-sabench
"""

import argparse

import torch
from peft import PeftModel
from transformers import AutoModelForImageTextToText, AutoProcessor

ap = argparse.ArgumentParser()
ap.add_argument("--adapter", required=True)
ap.add_argument("--model", default="Qwen/Qwen3-VL-4B-Instruct")
ap.add_argument("--revision", default="main")
ap.add_argument("--out", required=True)
a = ap.parse_args()
base = AutoModelForImageTextToText.from_pretrained(a.model, revision=a.revision, torch_dtype=torch.bfloat16)
merged = PeftModel.from_pretrained(base, a.adapter).merge_and_unload()
merged.save_pretrained(a.out, safe_serialization=True)
AutoProcessor.from_pretrained(a.adapter).save_pretrained(a.out)
print(f"merged -> {a.out}")
