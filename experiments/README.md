# Experiments

One folder per experiment, created by `judge run --exp <name>`. Each holds its config, exact manifest, full per-request records, logs, report and a hand-written README with results. Folder layout: `src/interior_judge/experiment.py`.

| Folder | Experiment | Date | Headline |
|---|---|---|---|
| [E1_sabench_frontier_stratified](E1_sabench_frontier_stratified/README.md) | E1: 4 cheap frontier VLMs, 200 stratified SA-BENCH test images, score-only prompt | 2026-12-01 | Best SRCC 0.438 (Gemini 3.8 Flash); lighting ≈ 0 for all models |
| [E2_human_ceiling_real_v1](E2_human_ceiling_real_v1/README.md) | E2 (human side): reliability and human ceiling on the 146 real photos, 23 raters | 2026-12-04 | Split-half 0.65–0.69; one rater vs rest SRCC ≈ 0.46; ~25 raters/photo needed for 0.8 |
| [E2_human_ceiling_real_v2](E2_human_ceiling_real_v2/README.md) | Same, careless rater r13 excluded (22 raters) | 2026-12-04 | Split-half 0.67–0.71 |
| [E2_human_ceiling_real_v3](E2_human_ceiling_real_v3/README.md) | Same, careless raters r09, r10, r13 excluded (20 raters) | 2026-12-04 | Split-half 0.74–0.78; one rater vs rest SRCC ≈ 0.51 |
| [E2_human_ceiling_real_v4](E2_human_ceiling_real_v4/README.md) | Same 20 raters, per-rater z-scored. **Current reference** | 2026-12-04 | Split-half 0.78–0.82; 0.8 target met on 3 of 4 items |
| [E2_photo_twins_real_v1](E2_photo_twins_real_v1/README.md) | E2: photo twins of the 146 real photos (13 variants), data only | 2026-12-05 | 1,898 twins; checks pass; judge test not run yet |
| [E2_real_frontier_v1](E2_real_frontier_v1/README.md) | E2: Gemini 3.8 Flash on the 146 real photos, 4 items, app wording | 2026-12-05 | Overall SRCC 0.59 (one rater 0.52, ceiling 0.82); holds within each photo source |

The earlier pilot (Gemini 3.8 Flash on 100 images, plus pairwise) is in `results/sa-bench_test/`.
