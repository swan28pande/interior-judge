# E2 (human side): reliability and human ceiling on the real photos, v1

**Question:** how much do lay raters agree on the real interior photos? What score must a judge reach to count as "one more human rater"?
**Data:** Supabase rating app export of 2026-12-05 (`data/real_interiors/ratings/`): 1,861 ratings of 146 photos by 23 raters (12–14 ratings per photo, 10 raters rated all 146), collected 2026-12-01 to 12-02. Rater ids are anonymised (r01…).
**Run:** 2026-12-04, by Swanand. `uv run judge export-ratings && uv run judge reliability`. Code: `metrics.py` (`rating_reliability`).

## Results

| Item | Mean (1–5) | SD of image means | ICC(1,1) one rater | ICC(1,k) mean of ~12.7 | Split-half (Spearman-Brown) | One rater vs rest, SRCC (median) | Raters needed for 0.8 |
|---|---|---|---|---|---|---|---|
| Overall design | 3.94 | 0.51 | 0.146 | 0.686 | 0.678 | **0.48** | 23 |
| Colour combination | 3.78 | 0.52 | 0.134 | 0.663 | 0.656 | 0.46 | 26 |
| Layout and function | 3.91 | 0.48 | 0.130 | 0.656 | 0.652 | 0.44 | 27 |
| Photo quality | 4.03 | 0.48 | 0.152 | 0.696 | 0.692 | 0.45 | 22 |

Spearman correlation between items, using the image mean scores:

| | colour | layout | overall | photo |
|---|---|---|---|---|
| colour combination | 1 | 0.79 | 0.87 | 0.83 |
| layout and function | 0.79 | 1 | 0.89 | 0.82 |
| overall | 0.87 | 0.89 | 1 | 0.85 |
| photo quality | 0.83 | 0.82 | 0.85 | 1 |

Full numbers: `report.md`, `reliability.csv`, `item_correlations.csv`.

## What it means

- **Below the 0.8 reliability target.** With ~12.7 raters per image, the mean scores reach split-half reliability 0.65–0.69. Reaching 0.8 needs about **22–27 raters per image**, roughly twice the current number.
- **The human bar is much lower than on SA-BENCH.** A single lay rater agrees with the rest at SRCC ≈ 0.45–0.48. SA-BENCH's designer raters reach 0.87–0.93. On real photos, a judge at SRCC ≈ 0.48 on overall already performs like one more lay rater. Judges should be compared with this bar, and with the split-half ceiling (≈ 0.65), not with SA-BENCH's.
- **Restricted range is part of the cause.** Most photos look good (mean ≈ 3.9; SD of image means ≈ 0.5), so raters have small differences to rank. Adding clearly weaker interiors would raise reliability more cheaply than adding raters.
- **Photo quality goes with design (0.85 with overall).** People partly judge the photo, or better rooms are photographed better. Either way, the photo-twin test (E2) is needed to separate the two.
- **Overall is close to redundant with layout (0.89) and colour (0.87)**, above the 0.85 line we set when choosing the items. That's expected for a summary item. Colour and layout are still distinct from each other (0.79).

## Held-out test split (frozen)

`data/real_interiors/splits/test_v1.txt`: 30 images, stratified by room type (bathroom 5, bedroom 7, dining 6, kitchen 6, living 6) and spread over the overall-score range. Overall mean 3.96 (range 3.0–4.8), against 3.93 (2.4–4.9) for the 116 training images. Method and seed: `split_v1.json`. `judge make-real-split` refuses to overwrite it. **Never train on these images.**

## Next

- More raters per image (≈ 25), or add weaker interiors to widen the range, then re-export and rerun `judge reliability --exp E2_human_ceiling_real_v2`.
- E2 judge runs need `prompts.py` entries for `color_combination`, `layout_function` and `photo_quality`, worded exactly as the rating app shows them. Today only `overall` exists.
