"""Agreement metrics between judge scores and human ratings, plus a human-vs-human ceiling."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

from . import RESULTS_DIR
from .prompts import PROMPT_VERSION


def quadratic_weighted_kappa(a, b, k: int = 5) -> float:
    a = np.clip(np.rint(a).astype(int), 1, k) - 1
    b = np.clip(np.rint(b).astype(int), 1, k) - 1
    O = np.zeros((k, k))
    for i, j in zip(a, b):
        O[i, j] += 1
    W = np.array([[(i - j) ** 2 for j in range(k)] for i in range(k)]) / (k - 1) ** 2
    E = np.outer(O.sum(1), O.sum(0)) / O.sum()
    denom = (W * E).sum()
    return float(1 - (W * O).sum() / denom) if denom else float("nan")


def agreement(pred, human) -> dict:
    pred, human = np.asarray(pred, float), np.asarray(human, float)
    n = len(pred)
    out = {"n": n}
    if n < 3 or np.std(pred) == 0 or np.std(human) == 0:
        out.update(srcc=np.nan, plcc=np.nan, krcc=np.nan)
    else:
        out["srcc"] = stats.spearmanr(pred, human).statistic
        out["plcc"] = stats.pearsonr(pred, human).statistic
        out["krcc"] = stats.kendalltau(pred, human).statistic
    out["qwk"] = quadratic_weighted_kappa(pred, human) if n else np.nan
    out["mae"] = float(np.mean(np.abs(pred - human))) if n else np.nan
    out["exact_acc"] = float(np.mean(np.rint(pred) == np.rint(human))) if n else np.nan
    out["within1_acc"] = float(np.mean(np.abs(np.rint(pred) - np.rint(human)) <= 1)) if n else np.nan
    out["pred_mean"] = float(pred.mean()) if n else np.nan
    out["pred_std"] = float(pred.std()) if n else np.nan
    return out


def human_ceiling(items: list[dict]) -> pd.DataFrame:
    """Rater 1 against the mean of the remaining raters, on items with >= 2 raters.
    This is roughly the best agreement a judge can expect against a noisy MOS."""
    rows = []
    for dim in sorted({it["dimension"] for it in items}):
        pairs = [(it["human_scores"][0], np.mean(it["human_scores"][1:]))
                 for it in items if it["dimension"] == dim and len(it["human_scores"]) >= 2]
        if pairs:
            a, b = zip(*pairs)
            rows.append({"model": "HUMAN (rater1 vs rest)", "dimension": dim, **agreement(a, b)})
    return pd.DataFrame(rows)


def _raw_dir(manifest: str, exp: str | None) -> Path:
    if exp:
        from .experiment import exp_dir
        return exp_dir(exp) / "raw"
    return RESULTS_DIR / "raw" / manifest


def load_results(manifest: str, exp: str | None = None) -> pd.DataFrame:
    recs = []
    for f in sorted(_raw_dir(manifest, exp).glob("*.jsonl")):
        for line in f.read_text().splitlines():
            r = json.loads(line)
            if r.get("prompt_version") == PROMPT_VERSION:
                recs.append(r)
    if not recs:
        return pd.DataFrame(columns=["item_id", "model", "score"])
    df = pd.DataFrame(recs)
    # Keep the last *successful* answer per (model, item). Otherwise the last failed attempt.
    df["has_score"] = df["score"].notna()
    df = df.sort_values("has_score").groupby(["model", "item_id"], as_index=False).last()
    return df


def evaluate(manifest: str, items: list[dict], exp: str | None = None) -> tuple[pd.DataFrame, pd.DataFrame]:
    human = pd.DataFrame(items)[["item_id", "dimension", "human_mos"]]
    res = load_results(manifest, exp)
    rows, coverage = [], []
    for model, g in res.groupby("model"):
        merged = human.merge(g[["item_id", "score"]], on="item_id", how="left")
        for dim, gd in list(merged.groupby("dimension")) + [("ALL", merged)]:
            ok = gd.dropna(subset=["score"])
            coverage.append({"model": model, "dimension": dim, "answered": len(ok), "total": len(gd)})
            if len(ok):
                rows.append({"model": model, "dimension": dim, **agreement(ok["score"], ok["human_mos"])})
    table = pd.concat([pd.DataFrame(rows), human_ceiling(items)], ignore_index=True)
    return table, pd.DataFrame(coverage)


def write_report(manifest: str, items: list[dict], exp: str | None = None) -> Path:
    table, coverage = evaluate(manifest, items, exp)
    if exp:
        from .experiment import exp_dir
        out_dir = exp_dir(exp) / "report"
    else:
        out_dir = RESULTS_DIR / manifest
    out_dir.mkdir(parents=True, exist_ok=True)
    table.to_csv(out_dir / "metrics.csv", index=False)
    coverage.to_csv(out_dir / "coverage.csv", index=False)

    fmt = table.copy()
    for c in ["srcc", "plcc", "krcc", "qwk", "mae", "exact_acc", "within1_acc", "pred_mean", "pred_std"]:
        fmt[c] = fmt[c].map(lambda v: "" if pd.isna(v) else f"{v:.3f}")
    srcc = table.pivot_table(index="model", columns="dimension", values="srcc")
    lines = [
        (f"# Results: `{exp}` (manifest `{manifest}`, prompt {PROMPT_VERSION})" if exp
         else f"# Results: `{manifest}` (prompt {PROMPT_VERSION})"), "",
        "SRCC = Spearman correlation with the human MOS (the main metric). QWK = quadratic-weighted kappa.",
        "The HUMAN row is one annotator against the mean of the others, which is a rough ceiling.", "",
        "## Spearman (SRCC) by dimension", "", srcc.round(3).to_markdown(), "",
        "## All metrics", "", fmt.to_markdown(index=False), "",
        "## Coverage (parsed answers / items)", "",
        coverage.pivot_table(index="model", columns="dimension", values="answered").to_markdown(), "",
    ]
    path = out_dir / "report.md"
    path.write_text("\n".join(lines))
    return path


# ---------------------------------------------------------------------------------------------
# Human rating reliability (real-photo study). Input: long ratings with columns
# image_path, rater_id, score, dimension. Raters differ per image, so ICC is the one-way model.

def icc_oneway(df: pd.DataFrame) -> dict:
    """ICC(1,1) (one rater) and ICC(1,k) (mean of k raters) for unbalanced one-way data
    (Shrout & Fleiss 1979; k0 correction for unequal ratings per image)."""
    g = df.groupby("image_path")["score"]
    n_i, m_i = g.size(), g.mean()
    n, a, grand = len(df), len(n_i), df["score"].mean()
    msb = (n_i * (m_i - grand) ** 2).sum() / (a - 1)
    msw = ((df["score"] - df["image_path"].map(m_i)) ** 2).sum() / (n - a)
    k0 = (n - (n_i ** 2).sum() / n) / (a - 1)
    return {"icc1": (msb - msw) / (msb + (k0 - 1) * msw), "icc1k": (msb - msw) / msb, "k0": k0}


def split_half(df: pd.DataFrame, n_splits: int = 1000, seed: int = 0) -> dict:
    """Randomly split each image's raters into two halves, correlate the half means across
    images, and apply Spearman-Brown. Averaged over `n_splits` random splits."""
    rng = np.random.default_rng(seed)
    groups = [g["score"].to_numpy() for _, g in df.groupby("image_path")]
    pear, spear = [], []
    for _ in range(n_splits):
        a, b = [], []
        for s in groups:
            s = rng.permutation(s)
            h = len(s) // 2
            a.append(s[:h].mean())
            b.append(s[h:2 * h].mean())  # drop the odd rater so both halves have equal size
        pear.append(stats.pearsonr(a, b)[0])
        spear.append(stats.spearmanr(a, b)[0])
    sb = lambda r: 2 * r / (1 + r)
    return {"split_half_r": float(np.mean(pear)), "split_half_sb": sb(float(np.mean(pear))),
            "split_half_srcc": float(np.mean(spear)), "split_half_srcc_sb": sb(float(np.mean(spear)))}


def rater_vs_rest(df: pd.DataFrame, min_images: int = 20) -> dict:
    """SRCC of each rater with the mean of the other raters on the images they rated: how well
    one person agrees with the crowd. This is the 'one extra human rater' bar for judges."""
    means = df.groupby("image_path")["score"].agg(["sum", "count"])
    rows = []
    for rater, g in df.groupby("rater_id"):
        if len(g) < min_images:
            continue
        m = means.loc[g["image_path"]]
        rest = (m["sum"].to_numpy() - g["score"].to_numpy()) / (m["count"].to_numpy() - 1)
        rows.append(stats.spearmanr(g["score"], rest)[0])
    rows = np.array(rows, dtype=float)
    return {"rater_vs_rest_srcc_median": float(np.nanmedian(rows)),
            "rater_vs_rest_srcc_mean": float(np.nanmean(rows)),
            "rater_vs_rest_n_raters": int(np.isfinite(rows).sum())}


def rating_reliability(long: pd.DataFrame, target: float = 0.8) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Per-dimension reliability table, and the correlation matrix of image-mean scores."""
    rows = []
    for dim, d in long.groupby("dimension"):
        per_img = d.groupby("image_path").size()
        icc = icc_oneway(d)
        r1 = icc["icc1"]
        rows.append({
            "dimension": dim, "n_images": d["image_path"].nunique(), "n_raters": d["rater_id"].nunique(),
            "ratings_per_image": per_img.mean(), "mean": d["score"].mean(),
            "sd_of_image_means": d.groupby("image_path")["score"].mean().std(),
            **icc, **split_half(d), **rater_vs_rest(d),
            # Spearman-Brown prophecy from ICC(1,1): raters per image needed for reliability `target`.
            f"raters_needed_for_{target:g}": target * (1 - r1) / (r1 * (1 - target)) if r1 > 0 else float("nan"),
        })
    wide = long.groupby(["image_path", "dimension"])["score"].mean().unstack()
    return pd.DataFrame(rows), wide.corr("spearman")
