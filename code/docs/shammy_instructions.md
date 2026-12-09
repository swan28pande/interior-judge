# interior-judge: instructions for Shammy (benchmark + RoomRank-4B training)

As of 2026-12-05 · Swanand. Repo copy of the shared Claude doc; if the two differ, ask Swanand which is current.

## Overview

You own Stream 1: the frontier-VLM benchmark, all evaluation, and since 2026-12-01 the RoomRank-4B training on Colab. The data side is ready: cleaned human ratings, a frozen test split, photo twins, training files with soft labels, and LoRA training and evaluation scripts. What remains is running the experiments.

**Already done (by Swanand):** E1 on 4 frontier models, E2 human reliability and ceiling, E2 Gemini on real photos, photo twins, the score-only training data, and the LoRA scripts with literature-based hyperparameters.

**Your work, in this order:**

1. Colab setup and the 5-step smoke test (Part B). It unblocks everything else on the GPU.
2. Zero-shot Qwen3-VL-4B baseline (Part C). This is the number training has to beat.
3. Learning-rate and rank search on a 3,000-image subset (Part D).
4. Main LoRA run on SA-BENCH train, then evaluation on the SA-BENCH test set and the 30 real test photos (Part E).
5. Real-photo LoRA stage for E4 (Part F).
6. Remaining frontier tasks, run on your laptop alongside the GPU work (Part A): the evidence-first prompt, pairwise judging in both orders, calibration, the photo-twins test, and more judges on the real photos.

The full RoomRank method (pairwise training, twin-invariance loss, anchor-bank scoring) comes after these. It needs the pair data, which Swanand is building.

## Setup

### On your laptop (frontier API runs)

```bash
git clone <repo> cps && cd cps/code   # the code lives in code/
uv sync
cp .env.example .env      # then fill in OPENROUTER_API_KEY (Swanand's key, shared privately)
git pull --rebase         # always, before you start and before editing TASKS.md
```

Keys in `.env` (never commit this file):

| Key | Needed for | Where to get it |
| --- | --- | --- |
| `OPENROUTER_API_KEY` | every `judge run` | Swanand's OpenRouter key: ask him privately, never paste it in chat or commit it; about $10 of credit covers everything in Part A |
| `HF_TOKEN` | optional; faster Hugging Face downloads | huggingface.co, Settings, Access tokens |
| `SUPABASE_KEY` | only to refresh the ratings from the rating app | ask Swanand privately; never paste it in chat or commit it |

You don't need `SUPABASE_KEY` to work: the cleaned ratings are already committed in `data/real_interiors/ratings/ratings_long.csv`.

### Files git doesn't hold: rebuild them once per machine

`data/` is gitignored except the real photos and their ratings. These commands recreate everything else:

```bash
uv run judge prepare --n-per-level 10                       # sa-bench_test: the 200 E1 images
uv run judge prepare --n-per-level 0 --name sa-bench_test_full   # all 3,541 SA-BENCH test images (for comparison with the paper)
uv run judge prepare-custom data/real_interiors/ratings/ratings_long.csv --name real-v1 \
    --image-root data/real_interiors --score-col score_z    # real-v1: 146 photos x 4 items, z-MOS labels
uv run judge make-twins                                      # twins-real-v1: 1,898 photo twins (~3 min, 390 MB)
uv run judge build-sft                                       # training files in data/sft/score_only/
```

Run the same commands on Colab (with `judge` instead of `uv run judge`, see Part B). They are deterministic, so everyone gets identical files.

## Ground rules

These come from `CLAUDE.md` and from decisions already made. Breaking the first two would invalidate results.

1. **Never train on the real test photos.** The 30 photos in `data/real_interiors/splits/test_v1.txt`, and their 390 twins, are test-only. `judge build-sft` and the training script check this, so don't edit around those checks.
2. **Never tune on a test set.** Choose learning rate, rank, epochs and checkpoints by validation SRCC only (5% of SA-BENCH training images, held out by the script). Look at the SA-BENCH test and real test numbers once, for the final models.
3. **One judge model at a time** for API runs, and **ask Swanand before any paid run** over about $2 or any long GPU run. Costs are listed with each command below.
4. **Every run goes in an experiment folder:** `--exp <name>` on `judge run`, `judge report` and `eval_score_lora.py`. Folder names follow `E<n>_<what>_<version>`, for example `E3_score_lora_sabench_v1`. Each folder gets a short `README.md` (question, setup, commands, results table, what it means) and a row in `experiments/README.md`.
5. **One rubric wording.** Prompts come only from `src/interior_judge/prompts.py`. The real-photo items use the rating app's exact words (`REAL_RUBRIC`). If you change any wording, bump `PROMPT_VERSION`.
6. **One metrics module.** All SRCC, PLCC, QWK and MAE numbers come from `src/interior_judge/metrics.py`.
7. **`TASKS.md` is the task list.** Pull first, tick a task in the same commit as the work (`- [x] <task>: Shammy, YYYY-MM-DD` + the key number and folder), and never untick someone else's task.
8. **Never commit** `.env`, API keys, model checkpoints or the SA-BENCH images. Checkpoints go to your Drive or a private Hugging Face repo. The repo must stay private, because it contains Unsplash photos.

## Where results stand

On real photos the best frontier judge already matches one extra lay rater, but it sits well below the human ceiling. On SA-BENCH, zero-shot judges are far below a fine-tuned 4B model.

| Experiment | Folder | Key result |
| --- | --- | --- |
| E1: 4 frontier models, 200 stratified SA-BENCH test images, score-only prompt | `E1_sabench_frontier_stratified` | SRCC: Gemini 3.8 Flash 0.44, GPT-6 Luna 0.36, Qwen3.8 Flash 0.31, Claude Haiku 5.5 0.28. Lighting is near 0 for all. Scores bunch at 3–4. |
| Human reliability, real photos (20 raters after removing 3 careless ones, z-scored) | `E2_human_ceiling_real_v4` | Split-half 0.78–0.82. One rater vs the rest: about 0.52 (overall). |
| E2: Gemini 3.8 Flash on 146 real photos, 4 items | `E2_real_frontier_v1` | SRCC overall 0.59, colour 0.58, layout 0.58, photo quality 0.64. Holds within each photo source. |
| Photo twins of the real photos | `E2_photo_twins_real_v1` | 1,898 twins, 13 variants. Data only, the judge test isn't run yet. |
| Reference: SA-IQA paper, Qwen3-VL-4B fully fine-tuned on SA-BENCH | (external, arXiv 2512.05098, Table 5) | SRCC 0.849 on the full SA-BENCH test set. Their LoRA run (9B): 0.617. |

**Bars to compare against:**

- **SA-BENCH:** 0.849 is the fine-tuned 4B number to approach.
- **Real photos:** about 0.52 means "as good as one extra lay rater", and about 0.8 is the human ceiling.

**Known data problem:** photo source alone predicts the real-photo overall score with SRCC 0.59. Unsplash (professional photos) averages 4.25 and Open Images (snapshots) 3.48. So always also report SRCC within each source; the image path contains `_us_` for Unsplash. The photo-twins test checks this directly.

## Task format: rating first, pairwise second

Every judge, frontier or 4B, is tested both ways. A plain 1–5 rating is the main task, and a choice between two images is the second test.

| | Rating (main) | Pairwise: which room is better? (second) |
| --- | --- | --- |
| Why | Our human data is ratings; SA-BENCH and SA-IQA report rating SRCC, so numbers are comparable; one call per image | Closest to how humans judge (MLLM-as-a-Judge); gives frontier models their best shot; exposes position bias |
| Labels | Human MOS / z-MOS | Pairs built from the existing ratings: humans rated A at least 1 point above B. No new human data |
| Metrics | SRCC, PLCC, MAE, QWK | Accuracy in each order, accuracy over both orders, order consistency, share of "first image" wins |
| Frontier models | `judge run` (E1, E2, A5) | `judge pairwise --both-orders` (A2), on SA-BENCH and on the real photos |
| 4B model | Trained and tested on ratings (Parts C–F) | Not trained on pairs. Its answer for a pair is whichever image it rated higher, so it is order-consistent by construction |

**The comparison we want to make:** frontier models judge better in pairs than through ratings (pilot: Gemini 82% vs 75.5% on the same pairs), but may flip when the images are swapped. The 4B, compared through its ratings, is consistent by construction; the question is whether it is also as accurate. Always score the 4B on the same pairs as the frontier models.

## Part A: remaining frontier tasks (laptop, OpenRouter)

Five API tasks finish E1 and E2. Together they cost about $12 with Gemini 3.8 Flash, or under $3 if the twins test uses GPT-6 Luna. Three of them need small code additions first, described in each step.

| Task | Code needed | Cost (Gemini 3.8 Flash) | Folder |
| --- | --- | --- | --- |
| A1. Evidence-first vs score-only prompt | new prompt variant | ~$0.60 | `E1_sabench_evidence_v1` |
| A2. Pairwise in both orders | `--both-orders`, `--exp` on `judge pairwise` | ~$0.50 (200 calls) | `E1_sabench_pairwise_v1` |
| A3. Isotonic calibration of 1–5 scores | calibration function in `metrics.py` | ~$0.41 (calibration set) | `E1_sabench_calibration_v1` |
| A4. Photo-twins test (does the design score follow the photo?) | twin analysis in `metrics.py` | ~$8 (or ~$0.90 with GPT-6 Luna) | `E2_twins_<model>_v1` |
| A5. More judges on the real photos | none | ~$0.10–0.25 each | `E2_real_frontier_v1` (same folder) |

### A1. Evidence-first prompt

The score-only prompt asks for a one-sentence reason and the score. The evidence-first prompt makes the model first list concrete observations about the one item it is judging (for layout: furniture placement, walkways, scale), and only then give the score.

1. In `prompts.py`, add `build_evidence_prompt(dimension)` that reuses `DIMENSIONS[dimension]` and `scale_for(dimension)`. Ask for JSON `{"observations": ["...", "...", "..."], "reasoning": "...", "score": <1-5>}`. `parse_response` already finds `score` inside JSON.
2. In `run.py`, add `--prompt {score,evidence}` and store the variant in each record as `prompt_version: "evidence-v1"`. Note that `metrics.load_results` keeps only `PROMPT_VERSION`, so let it accept the experiment's own version.
3. Run it on the same 200 images and compare with E1's 0.44:

```bash
uv run judge run --models google/gemini-3.8-flash --prompt evidence --exp E1_sabench_evidence_v1
uv run judge report --exp E1_sabench_evidence_v1
```

### A2. Pairwise in both orders

`judge pairwise` exists, but it shows each pair in one random order and writes to `results/`, not to an experiment folder. Position bias is measured by showing every pair twice, as A–B and as B–A.

1. In `pairwise.py`, add `--both-orders`: duplicate each pair with the images swapped (`pair_id` + `_ab` / `_ba`).
2. Report three numbers: accuracy in each order, accuracy over both, and **order consistency** (the share of pairs where the same image wins both times). Also report the share of times "A" wins, which shows position bias.
3. Add `--exp` so results land in `experiments/E1_sabench_pairwise_v1/`, as for `judge run`.

```bash
uv run judge pairwise --model google/gemini-3.8-flash --subset 100 --n-pairs 100 --both-orders --exp E1_sabench_pairwise_v1
```

The 2026-11 pilot (one order only) got 82% pairwise accuracy, against 75.5% for the same pairs compared through the 1–5 scores.

Run the same on the real photos too (`--manifest real-v1`, pairs from z-MOS with `--min-gap 1.0`). For the real test photos, build pairs only within the 30 test photos, so trained 4B models can be scored on the same pairs.

For every 4B model, score the same pairs from its saved ratings: add a `--from-scores <experiment>` option to `judge pairwise` that reads `raw/<name>.jsonl` instead of calling a model. Report it next to the frontier rows as "4B (from ratings)".

### A3. Isotonic calibration

Calibration maps the judge's 1–5 scores onto the human scale (Gemini never says 1 or 5). It can't change SRCC much, but it should improve MAE and QWK. Fit it on images that are **not** in the test set:

```bash
uv run judge prepare --split train --n-per-level 10 --name sa-bench_train_cal   # 200 stratified training images
uv run judge run --manifest sa-bench_train_cal --models google/gemini-3.8-flash --exp E1_sabench_calibration_v1
```

Then add `calibrate_isotonic(fit_pred, fit_mos, apply_pred)` to `metrics.py` (`scipy.optimize.isotonic_regression`, increasing), fit one map per dimension on the calibration run, and apply it to the E1 test predictions. Report MAE, QWK, exact and ±1 accuracy before and after. The same function later calibrates RoomRank.

### A4. Photo-twins test

Each twin is the same room with only the photo changed (exposure, blur, noise, JPEG, low-res, colour cast, tilt, crop, `amateurize`, `enhance`). A judge that rates the design should give twins the same overall score; its photo-quality score should move. This needs approval from Swanand, since the Gemini run costs about $8.

```bash
uv run judge run --manifest twins-real-v1 --dimensions overall,photo_quality \
    --models google/gemini-3.8-flash --exp E2_twins_gemini_v1      # 3,796 requests
```

Then add `twin_report()` to `metrics.py`. For each variant and item it should give: the mean score change against `identity`, the share of photos whose score changed, and SRCC between identity and twin scores. Two checks matter most:

- **Design drift:** the overall-score change for the photo-only variants (`exposure_*`, `blur`, `noise`, `jpeg`, `lowres`, `wb_*`). Ideally it's 0.
- **Source flip:** does `amateurize` on Unsplash photos and `enhance` on Open Images photos close the 0.8-point gap between the sources? If the overall score follows, the judge is rating the photograph.

Background and the variant list: `experiments/E2_photo_twins_real_v1/README.md`.

### A5. More judges on the real photos

These use the same folder as Gemini, so the report compares them side by side. Run them one at a time:

```bash
for m in openai/gpt-6-luna anthropic/claude-haiku-5.5 qwen/qwen3.8-flash; do
  uv run judge run --manifest real-v1 --models $m --exp E2_real_frontier_v1
done
uv run judge report --manifest real-v1 --exp E2_real_frontier_v1
```

Add the within-source SRCC to the README, as for Gemini. The `HUMAN (rater1 vs rest)` row in `report.md` uses only one rater per photo, so it's noisy; use the one-rater-vs-rest numbers from `E2_human_ceiling_real_v4`.

## Part B: Colab setup and smoke test

Use an **L4 (24 GB) or A100** runtime. Both need Colab Pro. A free T4 has no bf16, so the script falls back to fp16, which is slow and less stable; use it only for the smoke test if nothing else is available. Keep checkpoints on Google Drive, because Colab's disk is wiped when the session ends.

### B0. GPU budget (check before training)

The whole GPU plan needs roughly 20 hours on an L4, about 40 Colab compute units. Colab Pro gives about 100 units a month. All times below are estimates at about 40 s per optimiser step; the smoke test (B3) gives the real speed, so redo this table with it.

First check what you have: in Colab, Runtime, then "Change runtime type". If L4 or A100 is offered, you have paid compute. A Google AI Pro subscription may or may not include Colab Pro, depending on the country.

| Step | Approx. time on an L4 |
| --- | --- |
| Smoke test + zero-shot evaluation (B3, C) | 1–2 h |
| Hyperparameter search, 7 runs × ~140 steps (D) | ~10 h |
| Main SA-BENCH run, ~630 steps (E) | ~7 h |
| Real-photo stage + evaluations (F) | 2–3 h |
| **Total** | **~20 h (~40 units)** |

Use an **L4, not an A100**. The A100 uses units about 6× faster and isn't needed for a 4B model with LoRA.

**If the budget doesn't fit, cut in this order:**

1. Smaller images: `--max-side 768`, about 2× faster with a small expected quality loss. Use the same value for training and evaluation.
2. A smaller search: learning rate only (3 runs), skipping the 4 single changes in D2.
3. 2 epochs instead of 3 for the main run: `--epochs 2`.
4. A backup GPU: Kaggle gives about 30 free GPU hours a week. Its T4s have no bf16, so training is slower and less stable.

Colab disconnects after a few idle hours or about 24 h in total. Keep `--out` on Drive; then the same command plus `--resume` continues the run (Part E).

### B1. Start a session (every time)

```python
# Cell 1: Drive for checkpoints
from google.colab import drive
drive.mount('/content/drive')
```

```bash
# Cell 2: code + dependencies (the repo is private: use a GitHub personal access token with read access)
!git clone https://<github-token>@github.com/swan28pande/interior-judge.git /content/cps
%cd /content/cps/code
!pip install -q -e . -r training/requirements.txt
!nvidia-smi
```

Check that `transformers` is 4.57 or newer (`pip show transformers`), since older versions don't know Qwen3-VL. Setting `HF_TOKEN` as a Colab secret makes downloads faster, but isn't required.

### B2. Data (first session; afterwards copy it from Drive)

```bash
!judge download-sa-bench          # all SA-BENCH images + annotations, several GB
!judge build-sft                  # sa-bench_train.jsonl (14,227) + real_train.jsonl (464)
!judge prepare --n-per-level 10   # sa-bench_test (200, the E1 images)
!judge prepare --n-per-level 0 --name sa-bench_test_full
!judge prepare-custom data/real_interiors/ratings/ratings_long.csv --name real-v1 --image-root data/real_interiors --score-col score_z
!mkdir -p /content/drive/MyDrive/interior-judge/data
!cp -r data/sa-bench data/sft data/manifests /content/drive/MyDrive/interior-judge/data/
```

In later sessions, copy `data/` back from Drive instead of downloading again. Run everything from the repo root: the training files store image paths relative to it.

### B3. Smoke test (5 steps, about 10 minutes)

```bash
!python training/train_score_lora.py --train data/sft/score_only/real_train.jsonl \
    --out /content/smoke --max-steps 5 --eval-every 5
```

The scripts have been syntax-checked but never run on a GPU, so check each of these:

- [ ] The model loads, and the digit check passes. It asserts that "1" to "5" are single tokens.
- [ ] It prints `LoRA on N language-model linear layers` with N > 0, plus the trainable-parameter count. If N is 0, the module names differ from `.*language_model.*\.(q_proj|...)` and the regex needs changing.
- [ ] The loss in `run.json` (`log[].loss`) is finite. Longer runs also print it every 10 steps. With soft labels it starts around 1.3–1.6 (the entropy of a spread of five scores).
- [ ] An eval line `val SRCC ...` appears, and `best/`, `last/` and `run.json` are written.
- [ ] Peak memory in `nvidia-smi` is below the GPU limit. If it isn't, use `--batch 2 --grad-accum 32`, which keeps the effective batch at 64.
- [ ] Note the seconds per step. That number sizes everything in Parts D and E.

Post the smoke-test output in the team chat. If anything fails, see Troubleshooting before changing hyperparameters.

## Part C: zero-shot Qwen3-VL-4B baseline

The untrained base model is the "before" number for every trained model. It's scored exactly the way trained models will be: the same score-only prompt, with the score read as the expected value over the probabilities of the digits 1–5. `--adapter none` loads the base model without LoRA.

```bash
# One folder per test set; every 4B model (zero-shot, each LoRA) is added to the same folders,
# so one `judge report` compares them side by side.

# SA-BENCH: the 200 E1 images (compare with the frontier judges) and the full test set (compare with the paper)
!python training/eval_score_lora.py --adapter none --manifest sa-bench_test \
    --exp E3_4b_sabench200_v1 --name qwen3-vl-4b-zeroshot
!python training/eval_score_lora.py --adapter none --manifest sa-bench_test_full \
    --exp E3_4b_sabench_full_v1 --name qwen3-vl-4b-zeroshot
!judge report --manifest sa-bench_test --exp E3_4b_sabench200_v1
!judge report --manifest sa-bench_test_full --exp E3_4b_sabench_full_v1

# Real photos: all 146 next to Gemini (no training, so no leakage), and the 30 test photos for E4
!python training/eval_score_lora.py --adapter none --manifest real-v1 \
    --exp E2_real_frontier_v1 --name qwen3-vl-4b-zeroshot
!python training/eval_score_lora.py --adapter none --manifest real-v1 --test-split-only \
    --exp E4_real_test_v1 --name qwen3-vl-4b-zeroshot
!judge report --manifest real-v1 --exp E2_real_frontier_v1
!judge report --manifest real-v1 --exp E4_real_test_v1
```

These are inference only, with no API cost. Expect minutes for the 200 and 146 images, and well under an hour for the 3,541.

**What to expect:** well below Gemini (0.44 on SA-BENCH, 0.59 on real photos), and probably squeezed toward 3–4. If SRCC is near 0 or negative, first check the digit probabilities in `raw/*.jsonl` (`digit_probs`). If they're almost all on one digit, the prompt or chat template is the problem, not the model.

Tick in `TASKS.md`: "Zero-shot Qwen3-VL-4B baseline on the 200 E1 images", with the SRCC and the folder.

## Part D: hyperparameter search (validation split only)

Most settings are fixed from the literature. The learning rate is the one no paper pins down for LoRA on this task, and the likely reason SA-IQA's LoRA run failed (it apparently reused the full fine-tuning rate, 2e-5). So search it first, then a few single changes at the best learning rate.

**Fixed defaults** (sources in `training/README.md`): LoRA rank 64, alpha 128, dropout 0.05, on all language-model linear layers; vision encoder and connector frozen; 3 epochs; effective batch 64 (4 × 16); warmup 3%; cosine; weight decay 0; gradient clipping 1.0; soft-label loss; images at most 1024 px on the long side.

**How the split works:** the script holds out 5% of SA-BENCH training images (about 710, seed 0) as validation, always the same ones. `--subset 3000` then trains on 3,000 of the remaining images. Each search run is about 140 optimiser steps (3,000 × 3 epochs ÷ 64).

### D1. Learning rate (3 runs)

```bash
!for lr in 5e-5 1e-4 2e-4; do \
  python training/train_score_lora.py --train data/sft/score_only/sa-bench_train.jsonl --subset 3000 \
    --lr $lr --out /content/drive/MyDrive/interior-judge/search/lr$lr; done
```

### D2. Single changes at the best learning rate (4 runs)

| Run | Flag | Question it answers |
| --- | --- | --- |
| rank 16 | `--rank 16 --alpha 32` | Is 64 more capacity than needed? |
| rank 128 | `--rank 128 --alpha 256` | Is capacity what limits LoRA (SA-IQA's 0.617)? |
| train connector | `--train-merger` | Does adapting the image-to-text connector help? |
| hard labels | `--loss hard` | Do soft labels beat the rounded MOS? This is a claim in our method. |

One more is worth running if time allows: **rating words instead of digits** ("bad" to "excellent", as SA-IQA and Q-Align do; Q-Align found about 10% better out-of-distribution results). This needs an `--answer words` option in `prompts.build_score_only_prompt` and `sft.py` first; ask Swanand before building it.

### D3. Choose and record

```python
import json, glob
for f in sorted(glob.glob('/content/drive/MyDrive/interior-judge/search/*/run.json')):
    r = json.load(open(f)); a = r['args']
    print(f.split('/')[-2], a['lr'], a['rank'], a['train_merger'], a['loss'], round(r['best_val_srcc'], 3))
```

- Pick the highest best-validation SRCC.
- When two runs are within 0.01, prefer the smaller learning rate and rank (cheaper and more stable). Or rerun both with `--seed 1` to see if the gap is real.
- Copy every `run.json` into `experiments/E3_lora_search_v1/`, with a README table: run, settings, best validation SRCC, the step it was reached at. Commit that folder; it is the record of the search for the paper.

The search is about 7 runs of about 140 steps each. Multiply by your seconds per step from the smoke test, and tell Swanand before starting if the total is more than a few GPU hours.

## Part E: main LoRA run and evaluation

Train once on all of SA-BENCH train with the settings chosen in Part D, then evaluate once on each test set. The target is SRCC ≥ 0.80 on SA-BENCH (the proposal's success criterion); the fully fine-tuned 4B in the SA-IQA paper reached 0.849.

### E1. Train

```bash
!python training/train_score_lora.py --train data/sft/score_only/sa-bench_train.jsonl \
    --lr <best> [--rank ... --train-merger ...  only if Part D chose them] \
    --out /content/drive/MyDrive/interior-judge/checkpoints/score-lora-sabench
```

That's about 13,500 training images × 3 epochs ÷ 64, so about 630 optimiser steps, with validation every 50 steps. `best/` keeps the checkpoint with the highest validation SRCC, and `last/` the latest one. Evaluate `best/`.

**Checkpointing:** at every evaluation (every 50 steps) the script saves a resumable checkpoint in `<out>/last/`: the adapter, optimizer, learning-rate schedule and step. If Colab drops the session, rerun the exact same command with `--resume` added. It continues from the last saved step with the same schedule, so at most 50 steps are lost. `run.json` records `resumed_at`; mention it in the README.

### E2. Evaluate (each test set once)

```bash
CK=/content/drive/MyDrive/interior-judge/checkpoints/score-lora-sabench/best
!python training/eval_score_lora.py --adapter $CK --manifest sa-bench_test      --exp E3_4b_sabench200_v1   --name score-lora-sabench
!python training/eval_score_lora.py --adapter $CK --manifest sa-bench_test_full --exp E3_4b_sabench_full_v1 --name score-lora-sabench
!python training/eval_score_lora.py --adapter $CK --manifest real-v1                   --exp E2_real_frontier_v1 --name score-lora-sabench
!python training/eval_score_lora.py --adapter $CK --manifest real-v1 --test-split-only --exp E4_real_test_v1     --name score-lora-sabench
!judge report --manifest sa-bench_test_full --exp E3_4b_sabench_full_v1   # and the same for the other three folders
```

This model never saw real photos, so all 146 are fair to use: that row in `E2_real_frontier_v1` is the transfer result, next to Gemini and the zero-shot 4B. The 30-photo `E4_real_test_v1` result is the one to compare against the real-photo stage in Part F.

### E3. What to report

In each folder's README:

- SRCC and PLCC per dimension and overall, against zero-shot 4B, Gemini and (on the full SA-BENCH test) SA-IQA's 0.849;
- 95% confidence intervals on the 146 and 30 real photos (Fisher z, as in `E2_real_frontier_v1/README.md`);
- SRCC within each photo source on the real photos;
- the score spread (does the model use 1 and 5?) and MAE / QWK, with and without the isotonic calibration from A3.

Checkpoints stay on Drive. Optionally upload `best/` to a **private** Hugging Face repo (`huggingface-cli upload <you>/score-lora-sabench <CK> --private`). Never commit them. `training/merge_lora.py` is only needed if you later serve the model with vLLM (for example for pairwise prompts); score-only evaluation doesn't need it.

Tick in `TASKS.md`: "Score-SFT baseline", with the SA-BENCH SRCC and the folder. The score-only LoRA model is that baseline.

## Part F: real-photo stage (E4)

E4 asks whether a little real-photo training helps on real photos: does SA-BENCH + real beat SA-BENCH alone on the 30 held-out test photos? The training data is `real_train.jsonl`, with 464 records (116 photos × 4 items, z-MOS soft labels). The 30 test photos are excluded by `build-sft`.

### F1. Train (two variants)

```bash
CK=/content/drive/MyDrive/interior-judge/checkpoints/score-lora-sabench

# (a) Second stage: continue the SA-BENCH adapter on real photos (main variant)
!python training/train_score_lora.py --train data/sft/score_only/real_train.jsonl \
    --init-adapter $CK/best --lr <best/4> --epochs 3 --val-frac 0.15 --eval-every 2 \
    --batch 4 --grad-accum 4 --out $CK-real

# (b) Joint: SA-BENCH + real from scratch, same settings as Part E
!python training/train_score_lora.py --train data/sft/score_only/sa-bench_train.jsonl data/sft/score_only/real_train.jsonl \
    --lr <best> --out ${CK}-joint
```

Why these settings for (a):

- **Effective batch 16, not 64.** 116 photos at batch 64 would give only about 20 optimiser steps; batch 16 gives about 80.
- **Lower learning rate** (a quarter of the Part D best). This keeps the model from forgetting SA-BENCH on a small set.
- **15% validation (about 17 photos).** 5% would be 6 photos, too few to pick a checkpoint. Even 17 is noisy, so also keep `last/` and report both if they differ.

`--init-adapter` keeps the adapter's own rank and settings, so `--rank`, `--alpha` and `--train-merger` are ignored in (a).

### F2. Evaluate on the 30 test photos only

```bash
!python training/eval_score_lora.py --adapter $CK-real/best  --manifest real-v1 --test-split-only --exp E4_real_test_v1 --name score-lora-sabench-real
!python training/eval_score_lora.py --adapter $CK-joint/best --manifest real-v1 --test-split-only --exp E4_real_test_v1 --name score-lora-joint
!judge report --manifest real-v1 --exp E4_real_test_v1
# Did (a) forget SA-BENCH? Check it on the 200 images:
!python training/eval_score_lora.py --adapter $CK-real/best --manifest sa-bench_test --exp E3_4b_sabench200_v1 --name score-lora-sabench-real
```

Never evaluate these models on all 146 real photos: 116 of them are their training data.

### F3. Reading the result honestly

The `E4_real_test_v1` report should hold zero-shot 4B, SA-BENCH-only, (a), (b) and Gemini, which is about 0.48 overall on these 30. With 30 photos, an SRCC of 0.5 has a 95% interval of about 0.15–0.74. So differences under about 0.15 are not evidence either way. State that in the README rather than ranking the models.

The interval can be narrowed later with a paired bootstrap over the 30 photos (same photos, two models), or by repeating with 5-fold cross-validation over the 146 photos. Ask Swanand before the cross-validation, since it would mean using test photos for training in some folds and needs a separate note in the paper.

## Reporting, TASKS.md and commits

Every finished experiment is one commit that contains the experiment folder, the `experiments/README.md` row and the `TASKS.md` tick. Commit from your laptop or from Colab (`git config user.name "Shammy"` there first).

### What goes in an experiment folder

| File | Written by | Commit it? |
| --- | --- | --- |
| `config.json`, `manifest.jsonl`, `raw/*.jsonl`, `logs/runs.jsonl`, `report/` | `judge run` / `eval_score_lora.py` / `judge report` | yes |
| `run.json` of each training run (copied from Drive) | `train_score_lora.py` | yes, in a `training/` subfolder |
| `README.md`: question, setup (commit, model, checkpoint path, settings), commands, results table, what it means, next | you | yes |
| checkpoints (`best/`, `last/`), images | – | **no**: Drive or a private Hugging Face repo |

Use `E2_real_frontier_v1/README.md` as the model for a README: lead with the numbers, give confidence intervals, and say what the result means in a few bullets.

### Which TASKS.md lines are yours to tick

| Line in `TASKS.md` | Ticked by |
| --- | --- |
| E1: score-only vs evidence-first prompt | A1 |
| E1: pairwise in both orders | A2 |
| E1: isotonic calibration | A3 |
| Photo twins … E2 photo-vs-design test (Stream 2 line, in progress) | A4. Add your result to the note; tick only when the judge test is done |
| Colab setup | B3 smoke test passes. Replace the note: evaluation runs through `eval_score_lora.py`, not a vLLM server |
| Zero-shot Qwen3-VL-4B baseline on the 200 E1 images | C |
| Score-SFT baseline | E |
| E4: SA-BENCH-only vs SA-BENCH + real models | F |
| E4: score every RoomRank checkpoint with the same metrics | leave open until RoomRank exists; add a progress note |

Format, for example:

```markdown
- [x] Zero-shot Qwen3-VL-4B baseline on the 200 E1 images: Shammy, 2026-12-08. SRCC 0.xx (ALL). experiments/E3_4b_sabench200_v1/
```

Pull first (`git pull --rebase`). For partial work, leave `[ ]` and add `(in progress: ..., Shammy)`.

### Hand-offs

- After A1 and A2, "Hand the best prompt and frontier rationales to Swanand" means: name the best prompt in the E1 README, and point to the `raw/*.jsonl` file whose `reasoning` fields Swanand can use.
- Post each headline number in the team chat when it lands. Post the smoke-test and zero-shot results the same day, since they decide whether the plan holds.

## Troubleshooting

| Symptom | Likely cause | Fix |
| --- | --- | --- |
| `KeyError` / unknown model type `qwen3_vl` | `transformers` older than 4.57 | `pip install -U "transformers>=4.57"`, then restart the runtime |
| `no language-model linear layers matched` | module names differ in this transformers version | `print([n for n,_ in model.named_modules()][:80])`, then change the regex in `train_score_lora.py` (keep it on the language model only) |
| `digit '1' is not a single token` | different tokenizer | shouldn't happen with Qwen3-VL; tell Swanand, the readout needs changing |
| CUDA out of memory | images too large, or batch too large | `--batch 2 --grad-accum 32` (same effective batch), then `--max-side 768`; note any change in the README |
| Loss is `nan` | fp16 on a T4 | use an L4 or A100 (bf16); if you're stuck on a T4, lower the learning rate by 2× |
| Validation SRCC stuck near 0, loss flat | learning rate too low, or LoRA not active | check that trainable parameters are above 0 in the log; try the next learning rate up |
| Validation SRCC rises then falls | overfitting | expected; `best/` already keeps the peak. Report the step it was reached at |
| Predictions all about 3.5 | model hasn't learned the scale yet | normal early on; if it persists at the end, check the soft labels (`soft_label` sums to 1, varies across images) |
| `test images in training data` assertion | the split or ratings changed | don't bypass it. `git pull` and rerun `judge build-sft`; if it persists, tell Swanand |
| `FileNotFoundError` for an image | run from outside the repo root, or SA-BENCH not downloaded | `%cd /content/cps/code`; `judge download-sa-bench`; rerun `judge build-sft` (it skips missing images) |
| `config.json differs` from `judge run --exp` | prompt or manifest changed since the folder was made | intended: one folder = one frozen setup. Start a `_v2` folder |
| OpenRouter 429 / empty replies | rate limit | rerun the same command: runs are resumable, and done items are skipped |
| Colab disconnects mid-run | session limit | rerun the same command with `--resume` (needs `--out` on Drive); it continues from the last 50-step checkpoint |

For anything not listed: save the full traceback, the command and `pip freeze | grep -E "torch|transformers|peft"`, and send them to Swanand.

## Checklist

Tick these off here as you go. `TASKS.md` stays the official record.

**GPU (Colab)**

- [ ] B1–B2: Colab runs, data built and copied to Drive
- [ ] B3: smoke test passes; seconds per step posted in the chat
- [ ] C: zero-shot 4B on sa-bench_test, sa-bench_test_full, real-v1 (all 146) and the 30 test photos
- [ ] D1: learning-rate search (5e-5, 1e-4, 2e-4)
- [ ] D2: rank 16, rank 128, train connector, hard labels
- [ ] D3: `E3_lora_search_v1` committed with the choice
- [ ] E: main LoRA run, evaluated on all four test sets, README written
- [ ] F: real-photo stage (a) and joint (b), evaluated on the 30 test photos, forgetting checked

**API (laptop)**

- [ ] A1: evidence-first prompt
- [ ] A2: pairwise in both orders
- [ ] A3: isotonic calibration
- [ ] A4: photo-twins test (approval from Swanand first)
- [ ] A5: GPT-6 Luna, Haiku 5.5, Qwen3.8 Flash on the real photos

**After each one:** README, `experiments/README.md` row, `TASKS.md` tick, commit, push, number in the chat.
