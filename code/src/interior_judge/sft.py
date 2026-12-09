"""Score-only SFT data: image + rubric prompt -> one digit, with soft labels.

Each record is a chat example (the messages format used by HF TRL and Qwen-VL chat templates):

    {"id", "source", "split", "dimension", "image",          # image path relative to the repo
     "messages": [system, user(image + score-only prompt), assistant("4")],
     "target": 4,                  # round(MOS), the hard target digit
     "mos": 3.8,                   # human mean (z-MOS for real photos)
     "soft_label": [p1..p5],       # spread of human ratings over 1..5, sums to 1
     "n_raters": 9}

Soft labels: every rater's score is split between its two neighbouring integers by linear
interpolation (3.6 -> 40% "3", 60% "4"; an integer score is one-hot), then averaged over raters.
The expected value of the soft label equals the mean rating after clipping each rating to
1-5 (z-scored ratings can fall slightly outside; the `mos` field is the unclipped mean), so training on it and reading the
expected score from the token probabilities at inference is consistent. For real photos the
raters' z-scored ratings (`score_z`) are used, so soft labels and z-MOS agree. When an image has
no individual ratings (common in SA-BENCH), the MOS itself is interpolated.

Real photos in the held-out test split are never written (CLAUDE.md).
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from . import DATA_DIR, PROJECT_ROOT
from .prompts import SYSTEM, build_score_only_prompt

SFT_DIR = DATA_DIR / "sft" / "score_only"
SA_BENCH_FILES = {"distortion": "distortion_2k", "harmony": "harmony_7k",
                  "layout": "layout_6k", "lighting": "lighting_3k"}


def soft_label(scores: list[float]) -> list[float]:
    p = np.zeros(5)
    for s in scores:
        s = float(np.clip(s, 1, 5))
        lo = int(np.floor(s))
        frac = s - lo
        p[lo - 1] += 1 - frac
        if frac > 0:
            p[lo] += frac
    p /= p.sum()
    return [round(float(x), 4) for x in p]


def record(rid: str, source: str, split: str, dim: str, image: str, mos: float,
           scores: list[float]) -> dict:
    target = int(np.clip(round(mos), 1, 5))
    return {
        "id": rid, "source": source, "split": split, "dimension": dim, "image": image,
        "messages": [
            {"role": "system", "content": [{"type": "text", "text": SYSTEM}]},
            {"role": "user", "content": [{"type": "image", "image": image},
                                         {"type": "text", "text": build_score_only_prompt(dim)}]},
            {"role": "assistant", "content": [{"type": "text", "text": str(target)}]},
        ],
        "target": target, "mos": round(float(mos), 4),
        "soft_label": soft_label(scores if scores else [mos]), "n_raters": len(scores),
    }


def build_real(ratings_csv: Path, test_list: Path, image_root: Path) -> list[dict]:
    df = pd.read_csv(ratings_csv)
    test = set(test_list.read_text().split())
    recs = []
    for (img, dim), g in df.groupby(["image_path", "dimension"]):
        if img in test:
            continue
        path = image_root / img
        recs.append(record(f"real/{dim}/{Path(img).name}", "real", "train", dim,
                           str(path.relative_to(PROJECT_ROOT)),
                           g["score_z"].mean(), g["score_z"].tolist()))
    leaked = {r["image"] for r in recs} & {str((image_root / t).relative_to(PROJECT_ROOT)) for t in test}
    assert not leaked, f"test images in training data: {sorted(leaked)[:3]}"
    return recs


def build_sa_bench(root: Path) -> tuple[list[dict], int]:
    """SA-BENCH train = full minus test. Only images present on disk are written; returns the
    number of images that are missing (download them first)."""
    recs, missing = [], 0
    for dim, stem in SA_BENCH_FILES.items():
        full = pd.read_csv(root / "annotations" / f"{stem}_full.csv")
        test = set(pd.read_csv(root / "annotations" / f"{stem}_test.csv")["id"])
        train = full[~full["id"].isin(test)]
        rater_cols = [c for c in full.columns if c.startswith(f"{dim}_score_") and c[-1].isdigit()]
        for _, row in train.iterrows():
            path = root / "images" / dim / "images" / f"{row['id']}.jpg"
            if not path.exists():
                missing += 1
                continue
            scores = [float(row[c]) for c in rater_cols if pd.notna(row[c])]
            recs.append(record(f"sa-bench/{dim}/{row['id']}", "sa-bench", "train", dim,
                               str(path.relative_to(PROJECT_ROOT)),
                               float(row[f"{dim}_score_mos"]), scores))
    return recs, missing


def write(recs: list[dict], name: str) -> Path:
    SFT_DIR.mkdir(parents=True, exist_ok=True)
    out = SFT_DIR / f"{name}.jsonl"
    out.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in recs))
    return out
