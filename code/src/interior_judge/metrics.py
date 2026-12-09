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


def _version(exp: str | None) -> str:
    """An experiment's own prompt version (e.g. evidence-v1); PROMPT_VERSION otherwise."""
    if exp:
        from .experiment import prompt_version
        return prompt_version(exp) or PROMPT_VERSION
    return PROMPT_VERSION


def load_results(manifest: str, exp: str | None = None) -> pd.DataFrame:
    recs = []
    version = _version(exp)
    for f in sorted(_raw_dir(manifest, exp).glob("*.jsonl")):
        for line in f.read_text().splitlines():
            r = json.loads(line)
            if r.get("prompt_version") == version:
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


def fisher_ci(r: float, n: int, level: float = 0.95) -> tuple[float, float]:
    """Confidence interval for a correlation via Fisher z (approximate for Spearman)."""
    if n is None or n < 4 or r is None or not np.isfinite(r):
        return float("nan"), float("nan")
    r = float(np.clip(r, -0.999999, 0.999999))
    z, se = np.arctanh(r), 1 / np.sqrt(n - 3)
    q = stats.norm.ppf(0.5 + level / 2)
    return float(np.tanh(z - q * se)), float(np.tanh(z + q * se))


def photo_source(image_path: str) -> str:
    """Real photos: Unsplash (professional) or Open Images (snapshots); '_us_' marks Unsplash."""
    return "unsplash" if "_us_" in Path(image_path).name else "openimages"


def within_source(manifest: str, items: list[dict], exp: str | None = None) -> pd.DataFrame:
    """SRCC per photo source (real photos): source alone predicts the overall score, so a judge must
    also rank photos well *within* each source."""
    human = pd.DataFrame(items)[["item_id", "dimension", "human_mos", "image_path"]]
    human["source"] = human["image_path"].map(photo_source)
    res = load_results(manifest, exp)
    rows = []
    for model, g in res.groupby("model"):
        m = human.merge(g[["item_id", "score"]], on="item_id").dropna(subset=["score"])
        for (dim, src), gd in list(m.groupby(["dimension", "source"])) + [(("ALL", s), d) for s, d in m.groupby("source")]:
            a = agreement(gd["score"], gd["human_mos"])
            lo, hi = fisher_ci(a["srcc"], a["n"])
            rows.append({"model": model, "dimension": dim, "source": src, "n": a["n"], "srcc": a["srcc"],
                         "ci_low": lo, "ci_high": hi})
    return pd.DataFrame(rows)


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
    ci = table[table["model"] != "HUMAN (rater1 vs rest)"].copy()
    ci["srcc_95ci"] = [("{:.3f} [{:.2f}, {:.2f}]".format(r, *fisher_ci(r, n)) if pd.notna(r) else "")
                       for r, n in zip(ci["srcc"], ci["n"])]
    ci_table = ci.pivot_table(index="model", columns="dimension", values="srcc_95ci", aggfunc="first")
    spread = []
    res = load_results(manifest, exp)
    for model, g in res.dropna(subset=["score"]).groupby("model"):
        r = np.clip(np.rint(g["score"].astype(float)), 1, 5).astype(int)
        spread.append({"model": model, **{str(k): float((r == k).mean()) for k in range(1, 6)}})
    real = any("real_interiors" in str(it.get("image_path", "")) or "twins" in str(it.get("image_path", ""))
               for it in items)
    extra = []
    if real:
        ws = within_source(manifest, items, exp)
        if len(ws):
            ws["srcc_95ci"] = ["{:.3f} [{:.2f}, {:.2f}] (n={})".format(r, lo, hi, n) if pd.notna(r) else ""
                               for r, lo, hi, n in zip(ws["srcc"], ws["ci_low"], ws["ci_high"], ws["n"])]
            ws.to_csv(out_dir / "within_source.csv", index=False)
            extra = ["## SRCC within each photo source (95% CI)", "",
                     "Photo source alone predicts the overall score, so check the ranking inside each source too.", "",
                     ws.pivot_table(index=["model", "source"], columns="dimension", values="srcc_95ci",
                                    aggfunc="first").to_markdown(), ""]
    lines = [
        (f"# Results: `{exp}` (manifest `{manifest}`, prompt {_version(exp)})" if exp
         else f"# Results: `{manifest}` (prompt {PROMPT_VERSION})"), "",
        "SRCC = Spearman correlation with the human MOS (the main metric). QWK = quadratic-weighted kappa.",
        "The HUMAN row is one annotator against the mean of the others, which is a rough ceiling.", "",
        "## Spearman (SRCC) by dimension", "", srcc.round(3).to_markdown(), "",
        "## All metrics", "", fmt.to_markdown(index=False), "",
        "## SRCC with 95% confidence interval (Fisher z)", "", ci_table.to_markdown(), "",
        *extra,
        "## Score spread (share of rounded scores 1-5, all dimensions)", "",
        (pd.DataFrame(spread).set_index("model").round(3).to_markdown() if spread else ""), "",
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


# ---------------------------------------------------------------------------------------------
# A3: isotonic calibration of 1-5 scores onto the human scale (fit on non-test images only).

def calibrate_isotonic(fit_pred, fit_mos, apply_pred) -> np.ndarray:
    """Monotone (increasing) map from judge score to human MOS, fit on (fit_pred, fit_mos) and
    applied to apply_pred. Between fitted points the map is linear; outside it is held flat."""
    from scipy.optimize import isotonic_regression
    x, y = np.asarray(fit_pred, float), np.asarray(fit_mos, float)
    xs = np.unique(x)
    ys = np.array([y[x == v].mean() for v in xs])
    w = np.array([(x == v).sum() for v in xs], float)
    fitted = isotonic_regression(ys, weights=w, increasing=True).x
    return np.interp(np.asarray(apply_pred, float), xs, fitted)


def _scores(exp: str, model: str) -> pd.DataFrame:
    from .experiment import exp_dir
    items = [json.loads(l) for l in (exp_dir(exp) / "manifest.jsonl").read_text().splitlines()]
    res = load_results("", exp)
    res = res[(res["model"] == model) & res["score"].notna()]
    if res.empty:
        raise SystemExit(f"no scores for model {model!r} in experiments/{exp}/raw")
    return pd.DataFrame(items)[["item_id", "dimension", "human_mos"]].merge(res[["item_id", "score"]], on="item_id")


def calibration_report(fit_exp: str, fit_model: str, apply_exp: str, apply_model: str | None = None) -> Path:
    """One isotonic map per dimension, fit on fit_exp and applied to apply_exp. Writes
    experiments/<fit_exp>/report/calibration_<model>.md with the metrics before and after."""
    from .experiment import exp_dir
    apply_model = apply_model or fit_model
    fit, app = _scores(fit_exp, fit_model), _scores(apply_exp, apply_model)
    rows = []
    for dim, g in app.groupby("dimension"):
        f = fit[fit["dimension"] == dim]
        if len(f) < 5:
            continue
        cal = calibrate_isotonic(f["score"], f["human_mos"], g["score"])
        for label, pred in (("before", g["score"]), ("after", cal)):
            rows.append({"dimension": dim, "when": label, **agreement(pred, g["human_mos"])})
    allb = app.copy()
    allb["cal"] = np.nan
    for dim, g in app.groupby("dimension"):
        f = fit[fit["dimension"] == dim]
        if len(f) >= 5:
            allb.loc[g.index, "cal"] = calibrate_isotonic(f["score"], f["human_mos"], g["score"])
    ok = allb.dropna(subset=["cal"])
    rows += [{"dimension": "ALL", "when": "before", **agreement(ok["score"], ok["human_mos"])},
             {"dimension": "ALL", "when": "after", **agreement(ok["cal"], ok["human_mos"])}]
    t = pd.DataFrame(rows)
    cols = ["dimension", "when", "n", "srcc", "plcc", "mae", "qwk", "exact_acc", "within1_acc", "pred_mean", "pred_std"]
    out = exp_dir(fit_exp) / "report"
    out.mkdir(parents=True, exist_ok=True)
    slug = apply_model.replace("/", "__").replace(":", "_")
    t[cols].to_csv(out / f"calibration_{slug}.csv", index=False)
    md = "\n".join([
        f"# Isotonic calibration: `{apply_model}` on `{apply_exp}`", "",
        f"Maps fit per dimension on `{fit_exp}` (`{fit_model}`, {len(fit)} items, not test images), "
        "then applied to the test predictions. SRCC can barely change; MAE, QWK and accuracy should improve.", "",
        t[cols].round(3).to_markdown(index=False), "",
    ])
    path = out / f"calibration_{slug}.md"
    path.write_text(md)
    return path


# ---------------------------------------------------------------------------------------------
# A4: photo twins. Same room, only the photograph changed: the design score should not move.

PHOTO_ONLY_PREFIXES = ("exposure", "blur", "noise", "jpeg", "lowres", "wb_")


def twin_report(exp: str) -> Path:
    """Per variant and item: mean score change against `identity`, share of photos whose score
    changed, and SRCC between identity and twin scores. Plus the source-flip check."""
    from .experiment import exp_dir
    d = exp_dir(exp)
    items = {it["item_id"]: it for it in map(json.loads, (d / "manifest.jsonl").read_text().splitlines())}
    res = load_results("", exp)
    res = res[res["score"].notna()]
    out_md = [f"# Photo-twins test: `{exp}`", "",
              "Each twin is the same room with only the photograph changed. A judge that rates the design should "
              "keep the overall score; the photo-quality score should move.", ""]
    rows, flips = [], []
    for model, g in res.groupby("model"):
        df = pd.DataFrame([{**items[i]["meta"], "dimension": items[i]["dimension"], "score": s,
                            "image_path": items[i]["image_path"]}
                           for i, s in zip(g["item_id"], g["score"]) if i in items])
        df["source"] = df["image_path"].map(lambda p: photo_source(p.replace("_identity", "")))
        ident = df[df["variant"] == "identity"].set_index(["source_item"])["score"]
        for (variant, dim), gv in df[df["variant"] != "identity"].groupby(["variant", "dimension"]):
            base = ident.reindex(gv["source_item"]).to_numpy()
            ok = ~np.isnan(base)
            delta = gv["score"].to_numpy()[ok] - base[ok]
            srcc = stats.spearmanr(base[ok], gv["score"].to_numpy()[ok]).statistic if ok.sum() > 2 else np.nan
            rows.append({"model": model, "variant": variant, "dimension": dim, "n": int(ok.sum()),
                         "mean_delta": float(delta.mean()) if len(delta) else np.nan,
                         "share_changed": float((np.abs(delta) > 0.25).mean()) if len(delta) else np.nan,
                         "srcc_vs_identity": srcc,
                         "photo_only": variant.startswith(PHOTO_ONLY_PREFIXES)})
        for variant, src in (("amateurize", "unsplash"), ("enhance", "openimages")):
            for dim in sorted(df["dimension"].unique()):
                base = df[(df["variant"] == "identity") & (df["dimension"] == dim)]
                tw = df[(df["variant"] == variant) & (df["dimension"] == dim) & (df["source"] == src)]
                other = "openimages" if src == "unsplash" else "unsplash"
                flips.append({"model": model, "dimension": dim, "variant": f"{variant} on {src}",
                              "identity mean (same source)": base[base["source"] == src]["score"].mean(),
                              "twin mean": tw["score"].mean(),
                              "identity mean (other source)": base[base["source"] == other]["score"].mean()})
    t = pd.DataFrame(rows)
    t.to_csv(d / "report" / "twins.csv", index=False)
    if len(t):
        drift = t[t["photo_only"]].groupby(["model", "dimension"])["mean_delta"].agg(["mean", lambda x: x.abs().max()])
        drift.columns = ["mean change", "largest |change|"]
        out_md += ["## Design drift (photo-only variants; ideally 0 for the design items)", "",
                   drift.round(3).to_markdown(), "",
                   "## Mean score change against identity, per variant", "",
                   t.pivot_table(index=["model", "variant"], columns="dimension", values="mean_delta").round(3).to_markdown(), "",
                   "## Share of photos whose score changed (|change| > 0.25)", "",
                   t.pivot_table(index=["model", "variant"], columns="dimension", values="share_changed").round(3).to_markdown(), "",
                   "## SRCC between identity and twin scores", "",
                   t.pivot_table(index=["model", "variant"], columns="dimension", values="srcc_vs_identity").round(3).to_markdown(), ""]
    if flips:
        out_md += ["## Source flip: does changing only the photo close the gap between the sources?", "",
                   "If the overall score of amateurized Unsplash photos drops toward the Open Images mean "
                   "(or enhanced Open Images rises toward Unsplash), the judge is rating the photograph.", "",
                   pd.DataFrame(flips).round(3).to_markdown(index=False), ""]
    path = d / "report" / "twins.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(out_md))
    return path
