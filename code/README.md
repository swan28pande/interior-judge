# interior-judge

**Question:** can today's vision LLMs judge interior design images the way people do?

## Plan

| Phase | Data | Goal |
|---|---|---|
| 1 (now) | [SA-BENCH](https://huggingface.co/datasets/AliHome3D/SA-BENCH) (CVPRW 2026): AI-generated interiors, each rated 1-5 by 2-5 humans on **distortion, harmony, layout, lighting** | How well do free and flagship VLMs on OpenRouter agree with human MOS? |
| 2 | Your own photos of real interiors, rated 1-5 by real people | The same comparison on real designs |
| 3 | Phase 1+2 judgments, rationales, and human labels | Fine-tune a small VLM into a specialist interior-design judge |

## Setup

```bash
uv sync
cp .env.example .env        # add OPENROUTER_API_KEY (and HF_TOKEN if you have one)
```

## Phase 1: SA-BENCH

```bash
# 1. Sample the test split: 10 images per human score level (1-5) per dimension = 200 images
uv run judge prepare --n-per-level 10            # --sampling random to keep the natural distribution

# 2. Ask the models (presets are in configs/models.yaml: free | cheap | flagship)
uv run judge run --preset free --limit 3         # smoke test
uv run judge run --models nvidia/nemotron-3.5-super-vl:free   # one model, full run; resumable
uv run judge run --preset free                   # every model in the preset, one after another
uv run judge run --models anthropic/claude-opus-5.5 google/gemini-4-argon

# 3. Score agreement
uv run judge report                              # -> results/sa-bench_test/report.md, metrics.csv

# Experiments: add --exp <name> to run and report to keep everything (prompts, manifest, full API
# responses, timings, retries, cost, logs) in experiments/<name>/. See src/interior_judge/experiment.py.
uv run judge run --models google/gemini-3.8-flash --exp E1_sabench_frontier_stratified
uv run judge report --exp E1_sabench_frontier_stratified

uv run judge models --free                       # current free vision models on OpenRouter
```

**Free-tier limits.** OpenRouter `:free` models allow about 20 requests/min and **50 requests/day per account**.
After a one-time purchase of $10 or more in credits, the limit becomes 1,000/day. Free models are also often
throttled upstream (HTTP 429). The runner paces requests, retries, and stops cleanly when the daily quota is
used up. Results are appended to `results/raw/<manifest>/<model>.jsonl`, so you can run the same command
again later and it continues where it stopped. Failed items are retried on the next run.

## Metrics

- **SRCC** (Spearman correlation with the human mean score) is the headline metric, as in the image-quality literature.
- PLCC, Kendall τ, **QWK** (quadratic-weighted kappa), MAE, exact accuracy and ±1 accuracy.
- `pred_std`: a judge that gives everything a 4 can still have a low MAE. A low std means it isn't discriminating.
- **HUMAN row:** annotator 1 compared with the mean of the other annotators. This is a realistic ceiling. A model near it is judging about as well as one more person would.

Stratified sampling (equal numbers per score level) covers the full score range, so it tends to produce
higher correlations than the natural distribution. Use the same sampling setting for every model you compare.

## Phase 2: your own dataset

Put the photos in a folder and collect ratings in a long-format CSV, one row per rater per image:

```csv
image_path,rater_id,score,dimension
living_01.jpg,r01,4,overall
living_01.jpg,r02,5,overall
```

`dimension` is optional and defaults to `overall`. A dedicated design-quality prompt is in `src/interior_judge/prompts.py`.
You can also collect per-dimension ratings (layout, harmony, lighting...) using the same names as SA-BENCH.

```bash
uv run judge prepare-custom my_ratings/ratings.csv --name real-v1
uv run judge run --manifest real-v1 --preset flagship
uv run judge report --manifest real-v1
```

The real-photo ratings live in the Supabase rating app (source code: [shammykr/image-rating](https://github.com/shammykr/image-rating)). Set `SUPABASE_KEY` in `.env`, then:

```bash
uv run judge export-ratings      # -> data/real_interiors/ratings/ratings_long.csv (anonymised rater ids)
uv run judge reliability --exp E2_human_ceiling_real_v4 --score-col score_z   # ICC, split-half, rater-vs-rest
uv run judge make-twins          # photo twins (same room, photo changed) -> data/twins/twins-real-v1/ + manifest
uv run judge make-real-split     # frozen held-out test split -> data/real_interiors/splits/ (refuses to overwrite)
uv run judge prepare-custom data/real_interiors/ratings/ratings_long.csv --name real-v1 --image-root data/real_interiors --score-col score_z
```

The export drops raters listed in `data/real_interiors/ratings/exclusions.json` and adds `score_z` (per-rater z-scored, 1-5 scale). Use z-MOS as the human label; keep raw MOS as a check.

Tips for collecting ratings: use at least 3 raters per image (otherwise there's no human ceiling to compare against),
show images in random order, give raters written anchors for each score level, and include a few repeated
images so you can measure how consistent each rater is.

## Phase 3: fine-tuning (to do)

- Training targets: human MOS, optionally with distilled rationales from the best judge in phases 1-2.
- Candidate base models: small open VLMs (Qwen-VL / Gemma / InternVL families). SA-BENCH ships prompt-style
  JSONL files (`annotations/*_prompt4.jsonl`), and the authors released [SA-IQA](https://github.com/AlibabaResearch/SA-IQA) as a baseline to beat.
- Always evaluate on a held-out split of *real* images, not only SA-BENCH.

## Layout

```
configs/models.yaml        model presets
src/interior_judge/
  data.py                  SA-BENCH + custom-CSV adapters -> data/manifests/*.jsonl
  prompts.py               rubric prompts (PROMPT_VERSION) + response parsing
  client.py                OpenRouter client (retries, pacing, image encoding)
  run.py                   resumable runner
  metrics.py               SRCC/PLCC/QWK/... + human ceiling, report
  cli.py                   `judge` command
```
