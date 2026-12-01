# E1: frontier VLMs on SA-BENCH (stratified 200, score-only prompt v1)

**Question:** how well do cheap frontier VLMs score AI-generated interiors on SA-BENCH's four dimensions, compared with human MOS?
**Run:** 2026-12-01, by Swanand. Commit `8f9b992`. Total cost **$0.61** (OpenRouter).

## Setup

- **Images:** 200 from the SA-BENCH test split, stratified with seed 0. Per dimension (distortion, harmony, layout, lighting), 10 random images at each human MOS level 1–5. Each image belongs to one dimension and is judged only on that dimension. The exact items are in `manifest.jsonl`.
- **Human labels:** all 200 have a MOS. 128 also have the individual rater scores (74 with 5 raters, 54 with 2), so the HUMAN ceiling row uses only those 128.
- **Stratified sampling raises SRCC** compared with SA-BENCH's natural distribution. Compare models with each other here, not with the paper's zero-shot numbers.
- **Prompt:** v1 score-only. The model returns JSON `{"reasoning", "score"}` on a 1–5 scale. The full text is in `config.json`.
- **Request settings:** temperature 0, max_tokens 2048, image downscaled to a longest side of 1024 px (JPEG q90). One model at a time; up to 8 requests in parallel within a model.

## Commands

```bash
uv run judge run --models google/gemini-3.8-flash     --exp E1_sabench_frontier_stratified
uv run judge run --models anthropic/claude-haiku-5.5  --exp E1_sabench_frontier_stratified
uv run judge run --models openai/gpt-6-luna           --exp E1_sabench_frontier_stratified
uv run judge run --models qwen/qwen3.8-flash          --exp E1_sabench_frontier_stratified
uv run judge report --exp E1_sabench_frontier_stratified
```

## Results (SRCC with human MOS)

| Model | ALL | distortion | harmony | layout | lighting | Parsed | Mean pred (std) | Median / p95 latency | Cost |
|---|---|---|---|---|---|---|---|---|---|
| Gemini 3.8 Flash | **0.438** | **0.512** | **0.617** | **0.569** | 0.140 | 200/200 | 3.02 (0.65) | 4.9 s / 7.5 s | $0.410 |
| GPT-6 Luna | 0.362 | 0.422 | 0.612 | 0.371 | **0.210** | 200/200 | 3.97 (0.62) | 3.1 s / 4.1 s | $0.046 |
| Qwen3.8 Flash | 0.309 | 0.401 | 0.604 | 0.346 | −0.051 | 198/200 | 3.70 (0.94) | 9.9 s / 20.3 s | $0.094 |
| Claude Haiku 5.5 | 0.278 | 0.384 | 0.586 | 0.337 | −0.016 | 200/200 | 3.54 (0.71) | 2.4 s / 3.3 s | $0.058 |
| HUMAN (rater 1 vs rest) | – | 1.000* | 0.931 | 0.898 | 0.866 | | | | |

Full metrics (PLCC, KRCC, QWK, MAE, accuracy) are in `report/report.md` and `report/metrics.csv`.

## Observations

- **Gemini 3.8 Flash is best on 3 of 4 dimensions.** It's also the most expensive by far: $0.002 per image, about 9× GPT-6 Luna.
- **Lighting is near zero for every model** (−0.05 to 0.21), even though the human ceiling is 0.87. This matches SA-BENCH's report that lighting and layout are the hardest dimensions.
- **Harmony is the easiest** (0.59–0.62 for all four models).
- **Scores bunch up, as the literature describes.** Gemini never gives a 1 or a 5 (all 200 scores are 2–4). GPT-6 Luna gives a 4 to 69% of images (mean 3.97 against a stratified human mean of about 3). Haiku puts 89% of its scores on 3 or 4.
- **Gemini on 200 images vs the pilot's 100:** SRCC 0.438 here, 0.493 in the pilot (`results/sa-bench_test`). The extra 100 images make the estimate more reliable, so use 0.438.
- **Qwen format failures:** 2 replies were bare digits (`3`, `4`) instead of JSON. They count as unparsed and are left out of Qwen's metrics.
- \*The distortion HUMAN value of 1.000 comes from only 21 images with ≥2 raters, where the raters agreed exactly. Treat it as unreliable.
- No retries or API errors in any run.

## Files

| Path | Contents |
|---|---|
| `config.json` | Prompt version, system and user prompts, scale, manifest sha256, git commit |
| `manifest.jsonl` | The 200 items, with human MOS and rater scores |
| `runs.jsonl` | One line per invocation: start and end time, command, commit, ok/unparsed/error, cost |
| `raw/<model>.jsonl` | One line per image: score, reply, model reasoning, full API response, latency, wall time, attempts, retry errors, timestamps, provider, generation id, tokens, cost, request settings, image sha256 |
| `logs/<model>.log` | Console output |
| `report/` | `report.md`, `metrics.csv`, `coverage.csv` |

`runs.jsonl` shows `"dirty": true` because the new `experiments/` folder was untracked while the runs went. No tracked code had changed since `8f9b992`. That check now ignores untracked files.

## Next

The best setup (Gemini 3.8 Flash) goes on to the other E1 tasks: the evidence-first prompt, pairwise in both orders, and isotonic calibration.
