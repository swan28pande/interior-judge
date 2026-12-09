# E2 (human side): reliability on the real photos, v4 (cleaned + z-scored): current reference

Same raters as [v3](../E2_human_ceiling_real_v3/README.md): r09, r10 and r13 are excluded. Ratings are **z-scored per rater** before averaging, so generous and harsh raters count the same.

**Method** (`data.zscore_ratings`): for each item and rater, `z = (score − rater mean) / rater SD`. Then map back to 1–5 with that item's pooled mean and SD. Each rater's mean and SD are shrunk toward the pooled values with weight n/(n+20), so raters with few ratings are only lightly adjusted. The export's `score_z` column holds the result; `score` stays raw.

**Run:** `uv run judge export-ratings && uv run judge reliability --exp E2_human_ceiling_real_v4 --score-col score_z`. Data: 1,423 ratings, 146 photos, 20 raters, 9–11 per photo.

| Item | Split-half v1 (raw, all) → v3 (cleaned) → **v4 (cleaned + z)** | ICC(1,k) v4 | One rater vs rest, SRCC median v4 |
|---|---|---|---|
| Overall design | 0.68 → 0.76 → **0.82** | 0.83 | 0.52 |
| Colour combination | 0.66 → 0.74 → **0.81** | 0.82 | 0.52 |
| Layout and function | 0.65 → 0.75 → **0.78** | 0.79 | 0.49 |
| Photo quality | 0.69 → 0.78 → **0.81** | 0.82 | 0.51 |

- **The 0.8 reliability target is met** for overall, colour and photo quality without new raters. Layout is just below (0.78).
- **The photo ranking barely changes:** Spearman between z-MOS and raw MOS is 0.99 for every item. Z-scoring removes scale-use noise without changing what people preferred.
- z-MOS runs from 1.6 to 5.0. It can go slightly beyond 1–5 because it's a rescaled z-score; judges are evaluated with SRCC, so this doesn't matter.
- **Labels:** the `real-v1` manifest uses z-MOS as `human_mos` (build with `--score-col score_z`); the raw mean is in `meta.raw_mos`. Report raw-MOS results alongside, as a robustness check.

**Judge bars on real photos (overall):** ≈ 0.52 means "as good as one extra lay rater"; ≈ 0.82 is the split-half ceiling.
