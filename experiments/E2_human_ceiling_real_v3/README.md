# E2 (human side): reliability on the real photos, v3 (r09, r10, r13 excluded)

Same analysis as [v1](../E2_human_ceiling_real_v1/README.md) and [v2](../E2_human_ceiling_real_v2/README.md). Three careless raters are excluded. Each one was both very fast and at about zero agreement with the other raters:

| Rater | Photos | Time | Median per photo (4 items) | SRCC with rest |
|---|---|---|---|---|
| r13 | 146 | 7 min | 2.6 s | 0.02 |
| r10 | 146 | 13.5 min | 3.9 s | 0.01 |
| r09 | 146 | 12 min | 4.5 s | 0.04 |

**Rule:** median time per photo < 5 s **and** SRCC with the other raters < 0.1. Decided 2026-12-04 by Swanand. Recorded in `data/real_interiors/ratings/exclusions.json` (hashed user ids). Supabase is unchanged.

**Data:** 1,423 ratings, 146 photos, 20 raters, 9–11 ratings per photo (mean 9.7). Run: `uv run judge export-ratings && uv run judge reliability --exp E2_human_ceiling_real_v3`.

| Item | Split-half v1 → v2 → v3 | One rater vs rest, SRCC median (v1 → v3) | Raters per photo needed for 0.8 (v1 → v3) |
|---|---|---|---|
| Overall design | 0.68 → 0.70 → **0.76** | 0.48 → **0.51** | 23 → 12 |
| Colour combination | 0.66 → 0.68 → **0.74** | 0.46 → **0.51** | 26 → 13 |
| Layout and function | 0.65 → 0.67 → **0.75** | 0.44 → **0.49** | 27 → 13 |
| Photo quality | 0.69 → 0.71 → **0.78** | 0.45 → **0.51** | 22 → 11 |

Fewer but cleaner ratings give clearly higher reliability. Only 2–3 more raters per photo would reach 0.8. **This is the current human reference for E2 and the labels for training.** Full numbers: `report.md`, `reliability.csv`, `item_correlations.csv`.

**Not applied yet:** dropping the copied sub-item scores of r04, r19 and r23 (same score on all 4 items for over 80% of photos), and per-rater z-scoring (estimated split-half about 0.82 for overall with both).
