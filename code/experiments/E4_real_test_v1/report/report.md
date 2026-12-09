# Results: `E4_real_test_v1` (manifest `real-v1`, prompt v1)

SRCC = Spearman correlation with the human MOS (the main metric). QWK = quadratic-weighted kappa.
The HUMAN row is one annotator against the mean of the others, which is a rough ceiling.

## Spearman (SRCC) by dimension

| model                   |     ALL |   color_combination |   layout_function |   overall |   photo_quality |
|:------------------------|--------:|--------------------:|------------------:|----------:|----------------:|
| HUMAN (rater1 vs rest)  | nan     |               0.09  |             0.45  |     0.452 |           0.505 |
| qwen3-vl-4b-zeroshot    |   0.746 |               0.726 |             0.772 |     0.729 |           0.814 |
| score-lora-sabench      |   0.453 |               0.498 |             0.132 |     0.498 |           0.706 |
| score-lora-sabench-real |   0.789 |               0.648 |             0.782 |     0.772 |           0.836 |

## All metrics

| model                   | dimension         |   n |   srcc |   plcc |   krcc |    qwk |   mae |   exact_acc |   within1_acc |   pred_mean |   pred_std |
|:------------------------|:------------------|----:|-------:|-------:|-------:|-------:|------:|------------:|--------------:|------------:|-----------:|
| qwen3-vl-4b-zeroshot    | color_combination |  30 |  0.726 |  0.761 |  0.568 |  0.302 | 0.995 |       0.133 |         0.933 |       4.673 |      0.441 |
| qwen3-vl-4b-zeroshot    | layout_function   |  30 |  0.772 |  0.639 |  0.591 |  0.254 | 0.749 |       0.433 |         0.9   |       4.606 |      0.587 |
| qwen3-vl-4b-zeroshot    | overall           |  30 |  0.729 |  0.607 |  0.485 |  0.358 | 0.705 |       0.533 |         0.9   |       4.588 |      0.562 |
| qwen3-vl-4b-zeroshot    | photo_quality     |  30 |  0.814 |  0.723 |  0.637 |  0.57  | 0.551 |       0.567 |         0.967 |       4.581 |      0.697 |
| qwen3-vl-4b-zeroshot    | ALL               | 120 |  0.746 |  0.648 |  0.554 |  0.357 | 0.75  |       0.417 |         0.925 |       4.612 |      0.58  |
| score-lora-sabench      | color_combination |  30 |  0.498 |  0.659 |  0.375 |  0.465 | 0.793 |       0.333 |         0.9   |       3.051 |      0.861 |
| score-lora-sabench      | layout_function   |  30 |  0.132 |  0.048 |  0.09  | -0.066 | 0.971 |       0.267 |         0.667 |       3.243 |      0.732 |
| score-lora-sabench      | overall           |  30 |  0.498 |  0.522 |  0.352 |  0.204 | 1.04  |       0.267 |         0.633 |       2.936 |      0.7   |
| score-lora-sabench      | photo_quality     |  30 |  0.706 |  0.703 |  0.503 |  0.26  | 0.828 |       0.3   |         0.867 |       3.268 |      0.518 |
| score-lora-sabench      | ALL               | 120 |  0.453 |  0.475 |  0.316 |  0.227 | 0.908 |       0.292 |         0.767 |       3.124 |      0.726 |
| score-lora-sabench-real | color_combination |  30 |  0.648 |  0.806 |  0.522 |  0.765 | 0.328 |       0.767 |         1     |       3.682 |      0.685 |
| score-lora-sabench-real | layout_function   |  30 |  0.782 |  0.72  |  0.595 |  0.351 | 0.379 |       0.467 |         1     |       3.735 |      0.539 |
| score-lora-sabench-real | overall           |  30 |  0.772 |  0.783 |  0.562 |  0.494 | 0.322 |       0.5   |         1     |       3.784 |      0.608 |
| score-lora-sabench-real | photo_quality     |  30 |  0.836 |  0.864 |  0.651 |  0.687 | 0.283 |       0.7   |         1     |       4.018 |      0.518 |
| score-lora-sabench-real | ALL               | 120 |  0.789 |  0.795 |  0.602 |  0.601 | 0.328 |       0.608 |         1     |       3.805 |      0.605 |
| HUMAN (rater1 vs rest)  | color_combination |  30 |  0.09  |  0.21  |  0.055 |  0.192 | 1.017 |       0.2   |         0.8   |       3.965 |      1.089 |
| HUMAN (rater1 vs rest)  | layout_function   |  30 |  0.45  |  0.502 |  0.365 |  0.323 | 0.68  |       0.533 |         0.867 |       3.863 |      0.988 |
| HUMAN (rater1 vs rest)  | overall           |  30 |  0.452 |  0.599 |  0.368 |  0.379 | 0.646 |       0.333 |         0.833 |       4.095 |      0.968 |
| HUMAN (rater1 vs rest)  | photo_quality     |  30 |  0.505 |  0.641 |  0.412 |  0.492 | 0.615 |       0.433 |         0.967 |       4.222 |      0.913 |

## Coverage (parsed answers / items)

| model                   |   ALL |   color_combination |   layout_function |   overall |   photo_quality |
|:------------------------|------:|--------------------:|------------------:|----------:|----------------:|
| qwen3-vl-4b-zeroshot    |   120 |                  30 |                30 |        30 |              30 |
| score-lora-sabench      |   120 |                  30 |                30 |        30 |              30 |
| score-lora-sabench-real |   120 |                  30 |                30 |        30 |              30 |
