# Results: `E1_sabench_evidence_v1` (manifest `sa-bench_test`, prompt evidence-v1)

SRCC = Spearman correlation with the human MOS (the main metric). QWK = quadratic-weighted kappa.
The HUMAN row is one annotator against the mean of the others, which is a rough ceiling.

## Spearman (SRCC) by dimension

| model                   |     ALL |   distortion |   harmony |   layout |   lighting |
|:------------------------|--------:|-------------:|----------:|---------:|-----------:|
| HUMAN (rater1 vs rest)  | nan     |        1     |     0.931 |    0.898 |      0.866 |
| google/gemini-3.8-flash |   0.458 |        0.435 |     0.645 |    0.623 |      0.216 |

## All metrics

| model                   | dimension   |   n |   srcc |   plcc |   krcc |   qwk |   mae |   exact_acc |   within1_acc |   pred_mean |   pred_std |
|:------------------------|:------------|----:|-------:|-------:|-------:|------:|------:|------------:|--------------:|------------:|-----------:|
| google/gemini-3.8-flash | distortion  |  50 |  0.435 |  0.424 |  0.38  | 0.36  | 1.025 |       0.26  |         0.82  |       3.3   |      0.831 |
| google/gemini-3.8-flash | harmony     |  50 |  0.645 |  0.635 |  0.526 | 0.588 | 0.912 |       0.32  |         0.82  |       3.36  |      1.035 |
| google/gemini-3.8-flash | layout      |  50 |  0.623 |  0.586 |  0.508 | 0.489 | 0.912 |       0.34  |         0.78  |       2.78  |      0.855 |
| google/gemini-3.8-flash | lighting    |  50 |  0.216 |  0.176 |  0.174 | 0.128 | 1.26  |       0.16  |         0.58  |       3.02  |      0.648 |
| google/gemini-3.8-flash | ALL         | 200 |  0.458 |  0.454 |  0.371 | 0.405 | 1.027 |       0.27  |         0.75  |       3.115 |      0.884 |
| HUMAN (rater1 vs rest)  | distortion  |  21 |  1     |  1     |  1     | 1     | 0     |       1     |         1     |       2.857 |      1.552 |
| HUMAN (rater1 vs rest)  | harmony     |  30 |  0.931 |  0.931 |  0.85  | 0.879 | 0.333 |       0.667 |         1     |       3.3   |      1.269 |
| HUMAN (rater1 vs rest)  | layout      |  44 |  0.898 |  0.901 |  0.791 | 0.868 | 0.443 |       0.523 |         0.977 |       3.205 |      1.455 |
| HUMAN (rater1 vs rest)  | lighting    |  33 |  0.866 |  0.866 |  0.817 | 0.838 | 0.303 |       0.697 |         1     |       2.03  |      0.87  |

## SRCC with 95% confidence interval (Fisher z)

| model                   | ALL                | distortion         | harmony            | layout             | lighting            |
|:------------------------|:-------------------|:-------------------|:-------------------|:-------------------|:--------------------|
| google/gemini-3.8-flash | 0.458 [0.34, 0.56] | 0.435 [0.18, 0.64] | 0.645 [0.45, 0.78] | 0.623 [0.42, 0.77] | 0.216 [-0.07, 0.47] |

## Score spread (share of rounded scores 1-5, all dimensions)

| model                   |     1 |    2 |     3 |     4 |     5 |
|:------------------------|------:|-----:|------:|------:|------:|
| google/gemini-3.8-flash | 0.015 | 0.23 | 0.445 | 0.245 | 0.065 |

## Coverage (parsed answers / items)

| model                   |   ALL |   distortion |   harmony |   layout |   lighting |
|:------------------------|------:|-------------:|----------:|---------:|-----------:|
| google/gemini-3.8-flash |   200 |           50 |        50 |       50 |         50 |
