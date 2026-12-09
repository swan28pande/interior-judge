from __future__ import annotations

import argparse
import asyncio
import json
from pathlib import Path

from dotenv import load_dotenv

from . import PROJECT_ROOT


def main() -> None:
    load_dotenv(PROJECT_ROOT / ".env")
    p = argparse.ArgumentParser(prog="judge", description="LLM-as-judge for interior design images")
    sub = p.add_subparsers(dest="cmd", required=True)

    pp = sub.add_parser("prepare", help="download and sample SA-BENCH into a manifest")
    pp.add_argument("--dimensions", default="all", help="comma list or 'all' (distortion,harmony,layout,lighting)")
    pp.add_argument("--split", default="test", choices=["test", "train", "full"])
    pp.add_argument("--n-per-level", type=int, default=10,
                    help="images per human score level 1-5, per dimension (0 = everything)")
    pp.add_argument("--sampling", default="stratified", choices=["stratified", "random"])
    pp.add_argument("--seed", type=int, default=0)
    pp.add_argument("--name", help="manifest name (default sa-bench_<split>); e.g. sa-bench_test_full with --n-per-level 0")

    pc = sub.add_parser("prepare-custom", help="build a manifest from your own ratings CSV")
    pc.add_argument("ratings_csv", type=Path)
    pc.add_argument("--name", required=True)
    pc.add_argument("--image-root", type=Path)
    pc.add_argument("--score-col", default="score", help="ratings column for human_mos, e.g. score_z")

    pr = sub.add_parser("run", help="query judge models")
    pr.add_argument("--manifest", default="sa-bench_test")
    g = pr.add_mutually_exclusive_group()
    g.add_argument("--preset", default="free", help="preset in configs/models.yaml")
    g.add_argument("--models", nargs="+", help="explicit OpenRouter model ids")
    pr.add_argument("--dimensions", default="all")
    pr.add_argument("--limit", type=int, help="N items balanced over dimension x human score level")
    pr.add_argument("--concurrency", type=int, default=8, help="parallel requests per paid model")
    pr.add_argument("--rpm", type=float, default=16, help="request pacing for :free models")
    pr.add_argument("--parallel-models", action="store_true", help="query all models at once (default: one at a time)")
    pr.add_argument("--exp", help="experiment name: write everything to experiments/<name>/ (see experiment.py)")
    pr.add_argument("--prompt", choices=["score", "evidence"], default="score",
                    help="score: reasoning + score (E1); evidence: observations first, then the score (A1)")

    pw = sub.add_parser("pairwise", help="A-vs-B comparisons, checked against human rankings")
    pw.add_argument("--manifest", default="sa-bench_test")
    pw.add_argument("--model", help="one OpenRouter model id (omit with --from-scores --report-only)")
    pw.add_argument("--subset", type=int, default=100,
                    help="build pairs from the same balanced N images as `run --limit N` (0 = all items)")
    pw.add_argument("--n-pairs", type=int, default=100)
    pw.add_argument("--min-gap", type=float, default=1.0, help="minimum human MOS difference for a pair")
    pw.add_argument("--rpm", type=float, default=16)
    pw.add_argument("--report-only", action="store_true")
    pw.add_argument("--both-orders", action="store_true", help="show every pair as A-B and B-A (position bias)")
    pw.add_argument("--exp", help="write raw answers and the report to experiments/<name>/")
    pw.add_argument("--test-split-only", action="store_true", help="real photos: pairs only within the 30 test photos")
    pw.add_argument("--from-scores", nargs="+", default=[], metavar="EXP:NAME",
                    help="also score these saved ratings on the same pairs, e.g. E4_real_test_v1:score-lora-sabench")

    rp = sub.add_parser("report", help="compute agreement metrics")
    rp.add_argument("--manifest", default="sa-bench_test")
    rp.add_argument("--exp", help="report on experiments/<name>/raw, write to experiments/<name>/report")

    sub.add_parser("export-ratings", help="pull real-photo ratings from Supabase (anonymised)")

    pl = sub.add_parser("reliability", help="human rating reliability and ceiling for the real photos")
    pl.add_argument("--exp", default="E2_human_ceiling_real_v1")
    pl.add_argument("--score-col", default="score", help="score (raw) or score_z (per-rater z-scored)")

    ps = sub.add_parser("make-real-split", help="freeze the held-out real-photo test split")
    ps.add_argument("--n-test", type=int, default=30)
    ps.add_argument("--seed", type=int, default=0)
    ps.add_argument("--version", default="v1")

    pt = sub.add_parser("make-twins", help="photo twins of the real photos (same room, photo changed)")
    pt.add_argument("--name", default="twins-real-v1")
    pt.add_argument("--source-manifest", default="real-v1", help="labels and images to twin")

    pf = sub.add_parser("build-sft", help="score-only SFT data with soft labels (real train split, SA-BENCH train)")
    pf.add_argument("--source", choices=["real", "sa-bench", "all"], default="all")

    sub.add_parser("download-sa-bench", help="download all SA-BENCH images (~18k; run on Colab, several GB)")

    pcal = sub.add_parser("calibrate", help="A3: isotonic calibration fit on one experiment, applied to another")
    pcal.add_argument("--fit-exp", required=True, help="experiment on NON-test images, e.g. E1_sabench_calibration_v1")
    pcal.add_argument("--fit-model", required=True)
    pcal.add_argument("--apply-exp", required=True, help="experiment with the test predictions")
    pcal.add_argument("--apply-model", help="default: same as --fit-model")

    ptw = sub.add_parser("twin-report", help="A4: photo-twins test (does the design score follow the photo?)")
    ptw.add_argument("--exp", required=True)

    pm = sub.add_parser("models", help="list OpenRouter vision models")
    pm.add_argument("--free", action="store_true")

    a = p.parse_args()

    if a.cmd == "prepare":
        from .data import DIMENSIONS, prepare_sa_bench
        dims = DIMENSIONS if a.dimensions == "all" else a.dimensions.split(",")
        path = prepare_sa_bench(dims, a.split, a.n_per_level, a.sampling, a.seed, name=a.name)
        print(f"Manifest: {path.relative_to(PROJECT_ROOT)}")

    elif a.cmd == "prepare-custom":
        from .data import prepare_custom
        print(f"Manifest: {prepare_custom(a.ratings_csv, a.name, a.image_root, a.score_col)}")

    elif a.cmd == "run":
        from .data import load_manifest
        from .run import load_models, run
        items = load_manifest(a.manifest)
        if a.dimensions != "all":
            keep = set(a.dimensions.split(","))
            items = [it for it in items if it["dimension"] in keep]
        if a.limit:
            from .data import balanced_subset
            items = balanced_subset(items, a.limit)
        specs = load_models(None if a.models else a.preset, a.models)
        print(f"{len(items)} items x {len(specs)} models")
        if a.exp:
            from .experiment import init as _init
            _init(a.exp, a.manifest, items, a.prompt)  # freezes the prompt variant in config.json
        asyncio.run(run(a.manifest, items, specs, a.concurrency, a.rpm, a.parallel_models, a.exp, a.prompt))

    elif a.cmd == "pairwise":
        from .data import balanced_subset, load_manifest
        from .pairwise import (both_orders, both_orders_report, build_pairs, pairs_path, pairwise_report,
                               run_pairs)
        items = load_manifest(a.manifest)
        if a.test_split_only:
            test = set((PROJECT_ROOT / "data/real_interiors/splits/test_v1.txt").read_text().split())
            items = [it for it in items if "images/" + Path(it["image_path"]).name in test]
        items = balanced_subset(items, a.subset) if a.subset else items
        name = f"{a.manifest}{'_test' if a.test_split_only else ''}_pairs_s{a.subset}_n{a.n_pairs}_g{a.min_gap:g}"
        path = pairs_path(name)
        if path.exists():
            pairs = [json.loads(l) for l in path.read_text().splitlines()]
        else:
            pairs = build_pairs(items, a.n_pairs, a.min_gap)
            path.write_text("".join(json.dumps(p) + "\n" for p in pairs))
        print(f"{len(pairs)} pairs ({path.relative_to(PROJECT_ROOT)})")
        if a.exp:
            from .experiment import exp_dir, init
            init(a.exp, a.manifest, items)
            (exp_dir(a.exp) / "pairs.jsonl").write_text(path.read_text())
        if not a.model and not a.from_scores:
            raise SystemExit("give --model, or --from-scores with --report-only")
        if a.model and not a.report_only:
            asyncio.run(run_pairs(a.manifest, both_orders(pairs) if a.both_orders else pairs, a.model, a.rpm, exp=a.exp))
        if a.both_orders or a.from_scores:
            fs = [tuple(x.split(":", 1)) for x in a.from_scores]
            models = [a.model] if a.model else []
            if a.exp:  # every model already judged in this folder goes in the same table
                from .experiment import exp_dir
                for f in sorted((exp_dir(a.exp) / "raw" / "pairwise").glob("*.jsonl")):
                    first = f.read_text().split("\n", 1)[0]
                    m = json.loads(first).get("model") if first else None
                    if m and m not in models:
                        models.append(m)
            print(both_orders_report(a.manifest, name, pairs, models, fs, a.exp).read_text())
        else:
            print(pairwise_report(a.manifest, name, pairs, a.model, items).read_text())

    elif a.cmd == "report":
        from .data import load_manifest
        from .metrics import write_report
        items = load_manifest(a.manifest)
        if a.exp:
            from .experiment import exp_dir
            items = [json.loads(l) for l in (exp_dir(a.exp) / "manifest.jsonl").read_text().splitlines()]
        path = write_report(a.manifest, items, a.exp)
        print(path.read_text())

    elif a.cmd == "export-ratings":
        from .ratings_db import RATINGS_DIR, export_ratings
        out = export_ratings()
        print(f"{out.relative_to(PROJECT_ROOT)}\n{(RATINGS_DIR / 'snapshot.json').read_text()}")

    elif a.cmd == "reliability":
        import pandas as pd
        from .experiment import exp_dir, now
        from .metrics import rating_reliability
        from .ratings_db import RATINGS_DIR
        src = RATINGS_DIR / "ratings_long.csv"
        long = pd.read_csv(src)
        table, corr = rating_reliability(long.assign(score=long[a.score_col]))
        d = exp_dir(a.exp)
        d.mkdir(parents=True, exist_ok=True)
        table.to_csv(d / "reliability.csv", index=False)
        corr.to_csv(d / "item_correlations.csv")
        snap = json.loads((RATINGS_DIR / "snapshot.json").read_text())
        md = "\n".join([
            f"# Human reliability: real photos ({a.exp})", "",
            f"Computed {now()} from `{src.relative_to(PROJECT_ROOT)}`, column `{a.score_col}` (export {snap['exported_at']}: "
            f"{snap['n_ratings']} ratings, {snap['n_images']} images, {snap['n_raters']} raters).", "",
            "## Reliability per item", "", table.round(3).T.to_markdown(), "",
            "## Spearman correlation of image-mean scores between items", "", corr.round(2).to_markdown(), "",
        ])
        (d / "report.md").write_text(md)
        print(md)

    elif a.cmd == "make-real-split":
        from .data import make_real_split
        from .ratings_db import RATINGS_DIR, REAL_DIR
        info = make_real_split(RATINGS_DIR / "ratings_long.csv", REAL_DIR / "splits", a.n_test, a.seed, a.version)
        print(json.dumps(info, indent=2))

    elif a.cmd == "make-twins":
        from .data import load_manifest, _write_manifest
        from .ratings_db import REAL_DIR
        from .twins import VARIANTS, make_twins
        src_items = load_manifest(a.source_manifest)
        images = sorted({PROJECT_ROOT / it["image_path"] for it in src_items})
        test = set((REAL_DIR / "splits" / "test_v1.txt").read_text().split())
        test_names = {Path(t).name for t in test}
        out_dir = PROJECT_ROOT / "data" / "twins" / a.name
        rows = make_twins(images, out_dir, test_names)
        by_img = {}
        for r in rows:
            by_img.setdefault(r["source_image"], []).append(r)
        items = []
        for it in src_items:  # one item per (source item, variant): labels are the original's
            for r in by_img[Path(it["image_path"]).name]:
                items.append({
                    **it,
                    "item_id": f"{a.name}/{it['dimension']}/{r['variant']}/{r['source_image']}",
                    "dataset": a.name,
                    "image_path": str(Path(r["twin_path"]).relative_to(PROJECT_ROOT)),
                    "meta": {**it["meta"], "source_item": it["item_id"], "variant": r["variant"],
                             "expected_photo_quality": r["expected_photo_quality"], "split": r["split"]},
                })
        path = _write_manifest(a.name, items)
        print(f"{len(rows)} twins ({len(images)} photos x {len(VARIANTS)} variants) -> "
              f"{out_dir.relative_to(PROJECT_ROOT)}\n{len(items)} items -> {path.relative_to(PROJECT_ROOT)}")

    elif a.cmd == "build-sft":
        import collections
        from .ratings_db import RATINGS_DIR, REAL_DIR
        from .sft import build_real, build_sa_bench, write
        if a.source in ("real", "all"):
            recs = build_real(RATINGS_DIR / "ratings_long.csv", REAL_DIR / "splits" / "test_v1.txt", REAL_DIR)
            out = write(recs, "real_train")
            print(f"real: {len(recs)} records ({len({r['image'] for r in recs})} photos) -> "
                  f"{out.relative_to(PROJECT_ROOT)}; targets {dict(sorted(collections.Counter(r['target'] for r in recs).items()))}")
        if a.source in ("sa-bench", "all"):
            recs, missing = build_sa_bench(PROJECT_ROOT / "data" / "sa-bench")
            out = write(recs, "sa-bench_train")
            print(f"sa-bench: {len(recs)} records -> {out.relative_to(PROJECT_ROOT)}; "
                  f"{missing} train images not downloaded yet")

    elif a.cmd == "download-sa-bench":
        from huggingface_hub import snapshot_download
        from .data import SA_BENCH_REPO
        root = PROJECT_ROOT / "data" / "sa-bench"
        snapshot_download(SA_BENCH_REPO, repo_type="dataset", local_dir=root,
                          allow_patterns=["images/*", "annotations/*"], max_workers=16)
        print(f"SA-BENCH images and annotations in {root.relative_to(PROJECT_ROOT)}; next: judge build-sft")

    elif a.cmd == "calibrate":
        from .metrics import calibration_report
        print(calibration_report(a.fit_exp, a.fit_model, a.apply_exp, a.apply_model).read_text())

    elif a.cmd == "twin-report":
        from .metrics import twin_report
        print(twin_report(a.exp).read_text())

    elif a.cmd == "models":
        from .client import list_models
        for m in list_models(free_only=a.free):
            price = "FREE" if m["free"] else f"${m['prompt_usd_per_mtok']:.2f}/${m['completion_usd_per_mtok']:.2f} per Mtok"
            print(f"{m['id']:<60} {price}")


if __name__ == "__main__":
    main()
