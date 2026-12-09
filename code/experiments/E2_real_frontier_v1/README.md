# E2: Gemini 3.8 Flash on the real photos, v1

**Question:** does the best E1 judge rank real interior photos as well as lay people do?
**Run:** 2026-12-05, by Swanand. Commit `e8498d0`. Cost **$1.17**, 584 requests, 584 parsed, no errors.
**Setup:** all 146 real photos × 4 rubric items (manifest `real-v1`). Prompts use the rating app's exact wording (`REAL_RUBRIC`; check `config.json`). Labels are z-MOS from 20 cleaned raters ([human v4](../E2_human_ceiling_real_v4/README.md)). Temperature 0. All 146 photos are used because a zero-shot judge isn't trained, so it can't leak the test split.

## Results (SRCC with human z-MOS, 95% CI)

| Item | Gemini, all 146 | One lay rater vs rest | Human ceiling (split-half) | Gemini within Open Images (78) | Gemini within Unsplash (68) |
|---|---|---|---|---|---|
| Overall design | **0.59** [0.46, 0.69] | 0.52 | 0.82 | 0.46 (humans 0.44) | 0.44 (humans 0.32) |
| Colour combination | **0.58** [0.45, 0.68] | 0.52 | 0.81 | 0.44 (humans 0.43) | 0.31 (humans 0.31) |
| Layout and function | **0.58** [0.45, 0.68] | 0.49 | 0.78 | 0.56 (humans 0.43) | 0.35 (humans 0.29) |
| Photo quality | **0.64** [0.53, 0.73] | 0.51 | 0.81 | 0.53 (humans 0.38) | 0.52 (humans 0.34) |

"Humans" in the within-source columns is the one-rater-vs-rest SRCC (median) computed inside that source. Against raw MOS instead of z-MOS, the SRCCs barely change (0.56–0.64). On the 30-photo test split: overall 0.48, colour 0.57, layout 0.48, photo 0.51 (CIs about ±0.3, see below).

The `HUMAN (rater1 vs rest)` row in `report/report.md` uses only the first rater listed for each photo, so it's noisy. Use the rater-vs-rest medians above.

## What it means

- **Gemini 3.8 Flash already matches or beats one extra lay rater on every item**, overall 0.59 against 0.52. It's still well below the human ceiling (≈ 0.8).
- **It isn't only the photo source.** Knowing the source alone gives SRCC 0.59 on overall, the same as Gemini. But within each source Gemini still matches or beats a single rater (0.46 vs 0.44 within Open Images; 0.44 vs 0.32 within Unsplash). Gemini's overall score correlates 0.40 with "is Unsplash", less than humans' 0.59.
- **The ranking is fine, the scale isn't.** Overall scores are 2 (33), 3 (98), 4 (15): no 1s or 5s, centred about one point below the humans (z-MOS mean ≈ 3.9). Same squeeze as on SA-BENCH. Ranking metrics are fine; absolute scores need calibration.
- **Photo quality is the easiest item for the judge** (0.64), as expected: it's the most visual.
- The 30-photo test split is too small to rank judges: an SRCC of 0.5 there has a 95% CI of about 0.15–0.74. Report all 146 for zero-shot judges, and the test split only for trained models.

## Next

- The photo-twins test on this judge (`twins-real-v1`, overall + photo quality, about $8 with Gemini) shows directly how much its design score follows the photo.
- More judges (GPT-6 Luna, Haiku 5.5, Qwen3.8 Flash ≈ $0.15–0.30 each).
