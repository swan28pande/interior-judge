# E2 (human side): reliability on the real photos, v2 (r13 excluded)

Same analysis as [v1](../E2_human_ceiling_real_v1/README.md), but rater **r13** is excluded:
146 photos rated in 7 minutes (median 2.6 s per photo for all 4 items) and SRCC 0.02 with the other raters.
Decided 2026-12-04 by Swanand. Recorded in `data/real_interiors/ratings/exclusions.json` (hashed user id). The ratings stay in Supabase; only our export drops them.

Data: 1,715 ratings, 146 photos, 22 raters, ~11.7 ratings per photo. Run: `uv run judge export-ratings && uv run judge reliability --exp E2_human_ceiling_real_v2`.

| Item | Split-half (v1 → v2) | One rater vs rest, SRCC median (v1 → v2) |
|---|---|---|
| Overall design | 0.678 → **0.697** | 0.48 → 0.49 |
| Colour combination | 0.656 → **0.678** | 0.46 → 0.47 |
| Layout and function | 0.652 → **0.674** | 0.44 → 0.46 |
| Photo quality | 0.692 → **0.707** | 0.45 → 0.46 |

Removing one careless rater raises reliability even with fewer ratings per photo. Full numbers: `report.md`, `reliability.csv`.

Not applied yet (proposed, see v1 discussion): excluding r09 and r10 (also fast, ~0 agreement), dropping copied sub-item scores of r04/r19/r23, and per-rater z-scoring.
