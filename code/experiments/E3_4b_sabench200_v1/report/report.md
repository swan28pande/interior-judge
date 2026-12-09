# Results: `E3_4b_sabench200_v1` (manifest `sa-bench_test`, prompt v1)

SRCC = Spearman correlation with the human MOS (the main metric). QWK = quadratic-weighted kappa.
The HUMAN row is one annotator against the mean of the others, which is a rough ceiling.

## Spearman (SRCC) by dimension

| model                   |     ALL |   distortion |   harmony |   layout |   lighting |
|:------------------------|--------:|-------------:|----------:|---------:|-----------:|
| HUMAN (rater1 vs rest)  | nan     |        1     |     0.931 |    0.898 |      0.866 |
| qwen3-vl-4b-zeroshot    |   0.178 |        0.368 |     0.698 |    0.09  |     -0.149 |
| score-lora-sabench      |   0.765 |        0.617 |     0.902 |    0.829 |      0.796 |
| score-lora-sabench-real |   0.702 |        0.518 |     0.877 |    0.769 |      0.671 |

## All metrics

| model                   | dimension   |   n |   srcc |   plcc |   krcc |    qwk |   mae |   exact_acc |   within1_acc |   pred_mean |   pred_std |
|:------------------------|:------------|----:|-------:|-------:|-------:|-------:|------:|------------:|--------------:|------------:|-----------:|
| qwen3-vl-4b-zeroshot    | distortion  |  50 |  0.368 |  0.146 |  0.288 |  0     | 1.992 |       0.2   |         0.4   |       4.987 |      0.064 |
| qwen3-vl-4b-zeroshot    | harmony     |  50 |  0.698 |  0.389 |  0.528 |  0.079 | 1.842 |       0.2   |         0.44  |       4.818 |      0.423 |
| qwen3-vl-4b-zeroshot    | layout      |  50 |  0.09  |  0.014 |  0.059 | -0.03  | 1.842 |       0.14  |         0.42  |       4.757 |      0.317 |
| qwen3-vl-4b-zeroshot    | lighting    |  50 | -0.149 | -0.139 | -0.101 | -0.025 | 1.736 |       0.16  |         0.5   |       4.316 |      0.358 |
| qwen3-vl-4b-zeroshot    | ALL         | 200 |  0.178 |  0.097 |  0.129 |  0.012 | 1.853 |       0.175 |         0.44  |       4.719 |      0.405 |
| score-lora-sabench      | distortion  |  50 |  0.617 |  0.56  |  0.491 |  0.493 | 0.97  |       0.26  |         0.8   |       3.35  |      0.811 |
| score-lora-sabench      | harmony     |  50 |  0.902 |  0.912 |  0.747 |  0.824 | 0.476 |       0.58  |         0.96  |       2.826 |      0.998 |
| score-lora-sabench      | layout      |  50 |  0.829 |  0.836 |  0.663 |  0.74  | 0.669 |       0.4   |         0.9   |       3.34  |      1.061 |
| score-lora-sabench      | lighting    |  50 |  0.796 |  0.803 |  0.648 |  0.658 | 0.74  |       0.32  |         0.94  |       2.847 |      0.768 |
| score-lora-sabench      | ALL         | 200 |  0.765 |  0.756 |  0.598 |  0.686 | 0.714 |       0.39  |         0.9   |       3.091 |      0.952 |
| score-lora-sabench-real | distortion  |  50 |  0.518 |  0.498 |  0.401 |  0.348 | 1.106 |       0.2   |         0.7   |       3.453 |      0.61  |
| score-lora-sabench-real | harmony     |  50 |  0.877 |  0.848 |  0.715 |  0.6   | 0.745 |       0.34  |         0.88  |       3.411 |      0.794 |
| score-lora-sabench-real | layout      |  50 |  0.769 |  0.776 |  0.598 |  0.43  | 0.986 |       0.24  |         0.74  |       3.611 |      0.544 |
| score-lora-sabench-real | lighting    |  50 |  0.671 |  0.649 |  0.5   |  0.247 | 1.133 |       0.22  |         0.72  |       3.682 |      0.574 |
| score-lora-sabench-real | ALL         | 200 |  0.702 |  0.677 |  0.543 |  0.403 | 0.993 |       0.25  |         0.76  |       3.539 |      0.648 |
| HUMAN (rater1 vs rest)  | distortion  |  21 |  1     |  1     |  1     |  1     | 0     |       1     |         1     |       2.857 |      1.552 |
| HUMAN (rater1 vs rest)  | harmony     |  30 |  0.931 |  0.931 |  0.85  |  0.879 | 0.333 |       0.667 |         1     |       3.3   |      1.269 |
| HUMAN (rater1 vs rest)  | layout      |  44 |  0.898 |  0.901 |  0.791 |  0.868 | 0.443 |       0.523 |         0.977 |       3.205 |      1.455 |
| HUMAN (rater1 vs rest)  | lighting    |  33 |  0.866 |  0.866 |  0.817 |  0.838 | 0.303 |       0.697 |         1     |       2.03  |      0.87  |

## Coverage (parsed answers / items)

| model                   |   ALL |   distortion |   harmony |   layout |   lighting |
|:------------------------|------:|-------------:|----------:|---------:|-----------:|
| qwen3-vl-4b-zeroshot    |   200 |           50 |        50 |       50 |         50 |
| score-lora-sabench      |   200 |           50 |        50 |       50 |         50 |
| score-lora-sabench-real |   200 |           50 |        50 |       50 |         50 |
