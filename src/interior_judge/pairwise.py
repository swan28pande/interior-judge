"""Pairwise mode: show the judge two images of the same dimension and ask which is better.
The ground truth is the image with the higher human MOS. Only pairs with a clear human
gap (>= min_gap) are used, so the "right answer" is not itself noise."""

from __future__ import annotations

import asyncio
import json
import random
import re
from collections import defaultdict
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd
from tqdm.asyncio import tqdm

from . import DATA_DIR, PROJECT_ROOT, RESULTS_DIR
from .client import DailyLimitError, OpenRouter, Pacer
from .prompts import DIMENSIONS, PROMPT_VERSION, SYSTEM

PAIR_PROMPT_VERSION = "pair-v1"


def build_pair_prompt(dimension: str) -> str:
    return (
        f"You are shown two interior images, Image A and Image B. Compare them on ONE dimension.\n\n"
        f"{DIMENSIONS[dimension]}\n\n"
        "Which image is better on this dimension? You must choose one, even if they are close.\n"
        "Look carefully at both images first. Then reply with ONLY a JSON object, no markdown:\n"
        '{"reasoning": "<one or two sentences>", "winner": "A" or "B"}'
    )


def parse_winner(text: str | None) -> tuple[str | None, str | None]:
    if not text:
        return None, None
    for m in re.finditer(r"\{.*?\}", text, re.S):
        try:
            obj = json.loads(m.group(0))
        except json.JSONDecodeError:
            continue
        w = str(obj.get("winner", "")).strip().upper().removeprefix("IMAGE ").strip()
        if w in ("A", "B"):
            return w, obj.get("reasoning")
    for pat in (r'"winner"\s*:\s*"?(?:image\s*)?([AB])\b', r"\bimage\s+([AB])\s+is\s+better", r"\bwinner\W+(?:image\s*)?([AB])\b"):
        found = re.findall(pat, text, re.I)
        if found:
            return found[-1].upper(), None
    return None, None


def pairs_path(name: str) -> Path:
    return DATA_DIR / "manifests" / f"{name}.jsonl"


def build_pairs(items: list[dict], n_pairs: int, min_gap: float = 1.0, seed: int = 0) -> list[dict]:
    """n_pairs spread evenly over dimensions, and within each dimension over the size of the
    human gap (1, 2, 3, 4 points), so both easy and hard comparisons are covered."""
    rng = random.Random(seed)
    by_dim: dict[str, list[dict]] = defaultdict(list)
    for it in items:
        by_dim[it["dimension"]].append(it)
    dims = sorted(by_dim)
    quota = {d: n_pairs // len(dims) + (1 if i < n_pairs % len(dims) else 0) for i, d in enumerate(dims)}
    pairs = []
    for dim in dims:
        buckets: dict[int, list[tuple[dict, dict]]] = defaultdict(list)
        for x, y in combinations(sorted(by_dim[dim], key=lambda it: it["item_id"]), 2):
            gap = abs(x["human_mos"] - y["human_mos"])
            if gap >= min_gap:
                buckets[min(int(gap), 4)].append((x, y))
        for b in buckets.values():
            rng.shuffle(b)
        keys = sorted(buckets)
        uses: dict[str, int] = defaultdict(int)
        taken = 0
        while taken < quota[dim] and any(buckets[k] for k in keys):
            for k in keys:
                if taken >= quota[dim] or not buckets[k]:
                    continue
                # Prefer images that have been used least, so a few images don't dominate.
                b = buckets[k]
                j = min(range(len(b)), key=lambda i: uses[b[i][0]["item_id"]] + uses[b[i][1]["item_id"]])
                x, y = b.pop(j)
                uses[x["item_id"]] += 1
                uses[y["item_id"]] += 1
                if rng.random() < 0.5:
                    x, y = y, x
                better = "A" if x["human_mos"] > y["human_mos"] else "B"
                pairs.append({
                    "pair_id": f"{dim}/{x['item_id'].split('/')[-1]}__{y['item_id'].split('/')[-1]}",
                    "dimension": dim,
                    "a": x["item_id"], "b": y["item_id"],
                    "a_path": x["image_path"], "b_path": y["image_path"],
                    "a_mos": x["human_mos"], "b_mos": y["human_mos"],
                    "human_gap": abs(x["human_mos"] - y["human_mos"]),
                    "human_winner": better,
                })
                taken += 1
    return pairs


def raw_pair_path(manifest: str, model_id: str) -> Path:
    return RESULTS_DIR / "raw" / manifest / "pairwise" / (model_id.replace("/", "__").replace(":", "_") + ".jsonl")


async def run_pairs(manifest: str, pairs: list[dict], model: str, rpm: float = 16, concurrency: int = 8) -> None:
    out = raw_pair_path(manifest, model)
    out.parent.mkdir(parents=True, exist_ok=True)
    done = set()
    if out.exists():
        for line in out.read_text().splitlines():
            r = json.loads(line)
            if r.get("prompt_version") == PAIR_PROMPT_VERSION and r.get("winner"):
                done.add(r["pair_id"])
    todo = [p for p in pairs if p["pair_id"] not in done]
    if not todo:
        print(f"[{model}] all {len(pairs)} pairs done")
        return
    is_free = model.endswith(":free")
    pacer = Pacer(rpm if is_free else 0)
    sem = asyncio.Semaphore(1 if is_free else concurrency)
    stop = asyncio.Event()
    stats = {"ok": 0, "unparsed": 0, "error": 0}
    client = OpenRouter()

    async def one(p: dict) -> None:
        if stop.is_set():
            return
        async with sem:
            if stop.is_set():
                return
            try:
                res = await client.judge(
                    model, SYSTEM, build_pair_prompt(p["dimension"]),
                    [("Image A", PROJECT_ROOT / p["a_path"]), ("Image B", PROJECT_ROOT / p["b_path"])],
                    pacer=pacer, max_retries=3 if is_free else None,
                )
            except DailyLimitError as e:
                if not stop.is_set():
                    tqdm.write(f"[{model}] daily free quota exhausted; stopping. ({e})")
                stop.set()
                return
            winner, reasoning = parse_winner(res.get("content"))
            if winner is None and res.get("model_reasoning") and not res.get("content"):
                winner, reasoning = parse_winner(res["model_reasoning"])
            stats["error" if "error" in res else ("ok" if winner else "unparsed")] += 1
            rec = {"pair_id": p["pair_id"], "dimension": p["dimension"], "model": model,
                   "prompt_version": PAIR_PROMPT_VERSION, "winner": winner, "reasoning": reasoning,
                   **{k: res.get(k) for k in ("content", "finish_reason", "usage", "latency_s", "error")}}
            with out.open("a") as f:
                f.write(json.dumps(rec) + "\n")

    try:
        await tqdm.gather(*(one(p) for p in todo), desc=f"{model} pairs", total=len(todo))
    finally:
        await client.close()
    print(f"[{model}] {stats}  ->  {out.relative_to(PROJECT_ROOT)}")


def _acc_rows(df: pd.DataFrame, col: str, label: str) -> list[dict]:
    rows = []
    groups = [("ALL", df)] + list(df.groupby("dimension")) + [
        (f"gap {g}{'+' if g == 4 else ''}", gd) for g, gd in df.groupby(df["human_gap"].clip(upper=4).astype(int))]
    for name, g in groups:
        g = g.dropna(subset=[col])
        if len(g):
            rows.append({"method": label, "group": name, "n": len(g), "accuracy": g[col].mean()})
    return rows


def pairwise_report(manifest: str, pairs_name: str, pairs: list[dict], model: str, items: list[dict]) -> Path:
    f = raw_pair_path(manifest, model)
    recs = [json.loads(l) for l in f.read_text().splitlines()] if f.exists() else []
    recs = [r for r in recs if r.get("prompt_version") == PAIR_PROMPT_VERSION]
    ans = {}
    for r in recs:  # last successful answer wins
        if r.get("winner") or r["pair_id"] not in ans:
            ans[r["pair_id"]] = r
    df = pd.DataFrame(pairs)
    df["judge_winner"] = df["pair_id"].map(lambda p: ans.get(p, {}).get("winner"))
    df["pairwise_correct"] = np.where(df["judge_winner"].isna(), np.nan, (df["judge_winner"] == df["human_winner"]).astype(float))

    # Same pairs, judged indirectly from the model's own 1-5 scores (a tie counts as half right).
    from .run import raw_path
    scores = {}
    sp = raw_path(manifest, model)
    if sp.exists():
        for line in sp.read_text().splitlines():
            r = json.loads(line)
            if r.get("prompt_version") == PROMPT_VERSION and r.get("score") is not None:
                scores[r["item_id"]] = r["score"]

    def from_scores(row):
        sa, sb = scores.get(row["a"]), scores.get(row["b"])
        if sa is None or sb is None:
            return np.nan
        if sa == sb:
            return 0.5
        return float(("A" if sa > sb else "B") == row["human_winner"])
    df["score_correct"] = df.apply(from_scores, axis=1)
    df["score_tie"] = df.apply(lambda r: np.nan if pd.isna(r["score_correct"]) else float(r["score_correct"] == 0.5), axis=1)

    table = pd.DataFrame(_acc_rows(df, "pairwise_correct", "pairwise (A vs B)") + _acc_rows(df, "score_correct", "from 1-5 scores"))
    piv = table.pivot_table(index="group", columns="method", values="accuracy", sort=False)
    ns = table.pivot_table(index="group", columns="method", values="n", sort=False)
    answered = df["judge_winner"].notna()
    a_rate = (df.loc[answered, "judge_winner"] == "A").mean() if answered.any() else float("nan")
    human_a_rate = (df["human_winner"] == "A").mean()

    out_dir = RESULTS_DIR / manifest
    out_dir.mkdir(parents=True, exist_ok=True)
    df.to_csv(out_dir / f"pairwise_{model.replace('/', '__').replace(':', '_')}.csv", index=False)
    lines = [
        f"# Pairwise results: `{model}` on `{pairs_name}`", "",
        "Accuracy = share of pairs where the judge picked the image humans rated higher. Chance = 0.50.",
        "'from 1-5 scores' judges the same pairs using the model's separate 1-5 scores (a tie counts as 0.5).", "",
        "## Accuracy", "", piv.round(3).to_markdown(), "",
        "## Number of pairs", "", ns.to_markdown(), "",
        "## Position bias", "",
        f"- Judge picked **A** in {a_rate:.0%} of answered pairs (humans' better image was A in {human_a_rate:.0%}).",
        f"- Pairs answered: {int(answered.sum())} / {len(df)}",
        f"- Ties in the 1-5 scores on these pairs: {df['score_tie'].mean():.0%}" if df["score_tie"].notna().any() else "",
        "",
    ]
    path = out_dir / f"pairwise_report_{model.replace('/', '__').replace(':', '_')}.md"
    path.write_text("\n".join(lines))
    return path
