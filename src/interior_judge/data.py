"""Dataset adapters.

Every adapter produces a *manifest*: a JSONL file of items with a common schema, so the
runner and metrics never care where the images came from.

    {
      "item_id":      "sa-bench/harmony/harmony_6462",
      "dataset":      "sa-bench",
      "dimension":    "harmony",          # what the humans rated ("overall" for custom sets)
      "image_path":   "data/sa-bench/images/harmony/images/harmony_6462.jpg",
      "human_mos":    2.0,                 # mean opinion score, 1-5
      "human_scores": [2, 2, 1, 3, 2],     # individual raters (may be empty)
      "meta":         {...}
    }
"""

from __future__ import annotations

import json
import random
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd
from huggingface_hub import hf_hub_download
from tqdm import tqdm

from . import DATA_DIR, PROJECT_ROOT

SA_BENCH_REPO = "AliHome3D/SA-BENCH"
SA_BENCH_FILES = {
    "distortion": "distortion_2k",
    "harmony": "harmony_7k",
    "layout": "layout_6k",
    "lighting": "lighting_3k",
}
DIMENSIONS = list(SA_BENCH_FILES)


def manifest_path(name: str) -> Path:
    return DATA_DIR / "manifests" / f"{name}.jsonl"


def load_manifest(name: str) -> list[dict]:
    path = manifest_path(name)
    if not path.exists():
        raise FileNotFoundError(f"No manifest {path}. Run `judge prepare` first.")
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def _write_manifest(name: str, items: list[dict]) -> Path:
    path = manifest_path(name)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(it) + "\n" for it in items))
    return path


def _sample(df: pd.DataFrame, n_per_level: int, sampling: str, seed: int) -> pd.DataFrame:
    """stratified: up to n_per_level images per integer MOS level (1..5), which gives the
    judge the full quality range to rank. random: 5*n_per_level images at the natural
    label distribution. 0 means take everything."""
    if n_per_level <= 0:
        return df
    rng = random.Random(seed)
    if sampling == "random":
        idx = rng.sample(list(df.index), min(len(df), 5 * n_per_level))
        return df.loc[idx]
    picked = []
    for _, group in df.groupby("mos_int"):
        idx = list(group.index)
        rng.shuffle(idx)
        picked.extend(idx[:n_per_level])
    return df.loc[picked]


def prepare_sa_bench(
    dimensions: list[str],
    split: str = "test",
    n_per_level: int = 10,
    sampling: str = "stratified",
    seed: int = 0,
    workers: int = 8,
    name: str | None = None,
) -> Path:
    root = DATA_DIR / "sa-bench"
    items: list[dict] = []
    for dim in dimensions:
        csv = hf_hub_download(
            SA_BENCH_REPO, f"annotations/{SA_BENCH_FILES[dim]}_{split}.csv",
            repo_type="dataset", local_dir=root,
        )
        df = pd.read_csv(csv)
        df = df.rename(columns={f"{dim}_score_mos": "mos", f"{dim}_score_mos_int": "mos_int"})
        rater_cols = [c for c in df.columns if c.startswith(f"{dim}_score_") and c[-1].isdigit()]
        sub = _sample(df, n_per_level, sampling, seed)
        for _, row in sub.iterrows():
            scores = [int(row[c]) for c in rater_cols if pd.notna(row[c])]
            items.append({
                "item_id": f"sa-bench/{dim}/{row['id']}",
                "dataset": "sa-bench",
                "dimension": dim,
                "image_path": f"images/{dim}/images/{row['id']}.jpg",  # relative to repo; fixed below
                "human_mos": float(row["mos"]),
                "human_scores": scores,
                "meta": {
                    "split": split,
                    "mos_int": int(row["mos_int"]),
                    "gen_model": row.get("model") if pd.notna(row.get("model")) else None,
                },
            })

    def fetch(it: dict) -> None:
        local = hf_hub_download(SA_BENCH_REPO, it["image_path"], repo_type="dataset", local_dir=root)
        it["image_path"] = str(Path(local).relative_to(PROJECT_ROOT))

    with ThreadPoolExecutor(workers) as ex:
        list(tqdm(ex.map(fetch, items), total=len(items), desc="Downloading images"))

    counts = defaultdict(int)
    for it in items:
        counts[it["dimension"]] += 1
    print("Items per dimension:", dict(counts))
    return _write_manifest(name or f"sa-bench_{split}", items)


def prepare_custom(ratings_csv: Path, name: str, image_root: Path | None = None,
                   score_col: str = "score") -> Path:
    """Your own dataset (phase 2). Long-format CSV, one row per (image, rater):

        image_path,rater_id,score[,dimension]
        photos/livingroom_01.jpg,alice,4
        photos/livingroom_01.jpg,bob,5

    `image_path` is resolved relative to `image_root` (default: the CSV's folder).
    `dimension` defaults to "overall". Scores must be 1-5.
    `score_col` picks the column used for human_mos (e.g. score_z for z-scored ratings);
    the raw `score` mean is then kept in meta.raw_mos.
    """
    df = pd.read_csv(ratings_csv)
    missing = {"image_path", "rater_id", "score"} - set(df.columns)
    if missing:
        raise ValueError(f"{ratings_csv} is missing columns: {sorted(missing)}")
    if "dimension" not in df.columns:
        df["dimension"] = "overall"
    image_root = image_root or ratings_csv.parent
    items = []
    for (img, dim), g in df.groupby(["image_path", "dimension"]):
        path = (image_root / img).resolve()
        if not path.exists():
            raise FileNotFoundError(path)
        scores = [int(s) for s in g[score_col]] if score_col == "score" else \
                 [round(float(s), 4) for s in g[score_col]]
        try:
            shown = str(path.relative_to(PROJECT_ROOT))
        except ValueError:
            shown = str(path)
        items.append({
            "item_id": f"{name}/{dim}/{img}",
            "dataset": name,
            "dimension": dim,
            "image_path": shown,
            "human_mos": sum(scores) / len(scores),
            "human_scores": scores,
            "meta": {"raters": list(g["rater_id"].astype(str)), "score_col": score_col,
                     "raw_mos": float(g["score"].mean())},
        })
    print(f"{len(items)} items from {df['rater_id'].nunique()} raters")
    return _write_manifest(name, items)


def balanced_subset(items: list[dict], n: int, seed: int = 0) -> list[dict]:
    """Take n items spread evenly over (dimension, human score level), round-robin.
    The result is deterministic for a given seed, so scoring and pairwise runs use the same images."""
    groups: dict[tuple, list[dict]] = defaultdict(list)
    for it in items:
        groups[(it["dimension"], round(it["human_mos"]))].append(it)
    rng = random.Random(seed)
    keys = sorted(groups)
    for k in keys:
        groups[k].sort(key=lambda it: it["item_id"])
        rng.shuffle(groups[k])
    out: list[dict] = []
    while len(out) < n and any(groups[k] for k in keys):
        for k in keys:
            if groups[k] and len(out) < n:
                out.append(groups[k].pop())
    return out


def make_real_split(long_csv: Path, out_dir: Path, n_test: int = 30, seed: int = 0,
                    version: str = "v1") -> dict:
    """Choose the held-out real-photo test split once, and never overwrite it.

    Stratified by room type (proportional allocation, largest remainder) and spread over the
    overall-design score range: within each room type, images are sorted by mean overall score
    and picked at evenly spaced positions with a random offset."""
    test_path, train_path = out_dir / f"test_{version}.txt", out_dir / f"train_{version}.txt"
    if test_path.exists():
        raise SystemExit(f"{test_path} already exists. The test split is frozen; use a new version.")
    df = pd.read_csv(long_csv)
    img = (df[df["dimension"] == "overall"].groupby(["image_path", "room_type"])["score"]
           .mean().reset_index().sort_values(["room_type", "score", "image_path"]))
    sizes = img.groupby("room_type").size()
    quota = sizes / sizes.sum() * n_test
    alloc = quota.astype(int)
    for rt in (quota - alloc).sort_values(ascending=False).index[: n_test - alloc.sum()]:
        alloc[rt] += 1
    rng = random.Random(seed)
    test = []
    for rt, g in img.groupby("room_type"):
        paths, k = g["image_path"].tolist(), int(alloc[rt])
        step = len(paths) / k
        off = rng.random() * step
        test += [paths[int(off + i * step)] for i in range(k)]
    train = sorted(set(img["image_path"]) - set(test))
    out_dir.mkdir(parents=True, exist_ok=True)
    test_path.write_text("\n".join(sorted(test)) + "\n")
    train_path.write_text("\n".join(train) + "\n")
    info = {
        "version": version, "seed": seed, "n_test": len(test), "n_train": len(train),
        "method": make_real_split.__doc__.split("\n\n")[1].strip().replace("\n   ", ""),
        "test_per_room_type": {k: int(v) for k, v in alloc.items()},
        "ratings_file": str(long_csv.relative_to(PROJECT_ROOT)),
        "rule": "Never train on the test images (CLAUDE.md).",
    }
    (out_dir / f"split_{version}.json").write_text(json.dumps(info, indent=2) + "\n")
    return info


def zscore_ratings(long: pd.DataFrame, k: float = 20.0, col: str = "score") -> pd.Series:
    """Per-rater z-scores, mapped back to the 1-5 scale (ITU-R BT.500 / KonIQ-style z-MOS).

    For each dimension and rater: z = (score - rater mean) / rater SD, then
    score_z = z * SD_all + mean_all, where SD_all and mean_all are that dimension's pooled
    raw values. A rater with n ratings has their mean and SD shrunk toward the pooled values
    with weight n / (n + k), so raters with few ratings are only lightly adjusted. Returns
    a Series aligned with `long`. Averaging score_z per image gives the z-MOS."""
    out = pd.Series(index=long.index, dtype=float)
    for _, d in long.groupby("dimension"):
        g = d.groupby("rater_id")[col]
        m, s, n = g.transform("mean"), g.transform("std"), g.transform("size")
        gm, gs = d[col].mean(), d[col].std()
        w = n / (n + k)
        mu, sd = w * m + (1 - w) * gm, w * s.fillna(gs) + (1 - w) * gs
        out.loc[d.index] = (d[col] - mu) / sd * gs + gm
    return out
