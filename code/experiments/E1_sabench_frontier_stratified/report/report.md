# Results: `E1_sabench_frontier_stratified` (manifest `sa-bench_test`, prompt v1)

SRCC = Spearman correlation with the human MOS (the main metric). QWK = quadratic-weighted kappa.
The HUMAN row is one annotator against the mean of the others, which is a rough ceiling.

## Spearman (SRCC) by dimension

| model                      |     ALL |   distortion |   harmony |   layout |   lighting |
|:---------------------------|--------:|-------------:|----------:|---------:|-----------:|
| HUMAN (rater1 vs rest)     | nan     |        1     |     0.931 |    0.898 |      0.866 |
| anthropic/claude-haiku-5.5 |   0.278 |        0.384 |     0.586 |    0.337 |     -0.016 |
| google/gemini-3.8-flash    |   0.438 |        0.512 |     0.617 |    0.569 |      0.14  |
| openai/gpt-6-luna          |   0.362 |        0.422 |     0.612 |    0.371 |      0.21  |
| qwen/qwen3.8-flash         |   0.309 |        0.401 |     0.604 |    0.346 |     -0.051 |

## All metrics

| model                      | dimension   |   n |   srcc |   plcc |   krcc |    qwk |   mae |   exact_acc |   within1_acc |   pred_mean |   pred_std |
|:---------------------------|:------------|----:|-------:|-------:|-------:|-------:|------:|------------:|--------------:|------------:|-----------:|
| anthropic/claude-haiku-5.5 | distortion  |  50 |  0.384 |  0.389 |  0.342 |  0.317 | 1.065 |       0.28  |         0.74  |       3.38  |      0.797 |
| anthropic/claude-haiku-5.5 | harmony     |  50 |  0.586 |  0.598 |  0.497 |  0.295 | 1.272 |       0.26  |         0.62  |       4.08  |      0.595 |
| anthropic/claude-haiku-5.5 | layout      |  50 |  0.337 |  0.345 |  0.281 |  0.206 | 1.116 |       0.2   |         0.7   |       3.44  |      0.571 |
| anthropic/claude-haiku-5.5 | lighting    |  50 | -0.016 |  0.011 | -0.016 | -0.045 | 1.32  |       0.16  |         0.54  |       3.24  |      0.55  |
| anthropic/claude-haiku-5.5 | ALL         | 200 |  0.278 |  0.307 |  0.234 |  0.21  | 1.193 |       0.225 |         0.65  |       3.535 |      0.713 |
| google/gemini-3.8-flash    | distortion  |  50 |  0.512 |  0.498 |  0.441 |  0.435 | 0.925 |       0.34  |         0.8   |       3.2   |      0.849 |
| google/gemini-3.8-flash    | harmony     |  50 |  0.617 |  0.637 |  0.534 |  0.459 | 0.904 |       0.28  |         0.8   |       3.24  |      0.618 |
| google/gemini-3.8-flash    | layout      |  50 |  0.569 |  0.556 |  0.473 |  0.328 | 1.02  |       0.28  |         0.72  |       2.72  |      0.492 |
| google/gemini-3.8-flash    | lighting    |  50 |  0.14  |  0.144 |  0.118 |  0.064 | 1.22  |       0.16  |         0.58  |       2.92  |      0.392 |
| google/gemini-3.8-flash    | ALL         | 200 |  0.438 |  0.439 |  0.363 |  0.332 | 1.017 |       0.265 |         0.725 |       3.02  |      0.648 |
| openai/gpt-6-luna          | distortion  |  50 |  0.422 |  0.394 |  0.366 |  0.209 | 1.465 |       0.22  |         0.54  |       4.26  |      0.795 |
| openai/gpt-6-luna          | harmony     |  50 |  0.612 |  0.598 |  0.537 |  0.277 | 1.212 |       0.28  |         0.62  |       4.06  |      0.58  |
| openai/gpt-6-luna          | layout      |  50 |  0.371 |  0.36  |  0.309 |  0.197 | 1.164 |       0.2   |         0.66  |       3.6   |      0.529 |
| openai/gpt-6-luna          | lighting    |  50 |  0.21  |  0.215 |  0.183 |  0.033 | 1.46  |       0.2   |         0.56  |       3.94  |      0.237 |
| openai/gpt-6-luna          | ALL         | 200 |  0.362 |  0.359 |  0.306 |  0.182 | 1.325 |       0.225 |         0.595 |       3.965 |      0.619 |
| qwen/qwen3.8-flash         | distortion  |  50 |  0.401 |  0.325 |  0.333 |  0.252 | 1.455 |       0.24  |         0.58  |       4.04  |      1.232 |
| qwen/qwen3.8-flash         | harmony     |  49 |  0.604 |  0.608 |  0.523 |  0.409 | 1.012 |       0.327 |         0.755 |       3.776 |      0.789 |
| qwen/qwen3.8-flash         | layout      |  50 |  0.346 |  0.365 |  0.279 |  0.289 | 1.124 |       0.22  |         0.74  |       3.48  |      0.9   |
| qwen/qwen3.8-flash         | lighting    |  49 | -0.051 | -0.072 | -0.04  | -0.053 | 1.449 |       0.143 |         0.51  |       3.49  |      0.61  |
| qwen/qwen3.8-flash         | ALL         | 198 |  0.309 |  0.308 |  0.252 |  0.238 | 1.26  |       0.232 |         0.646 |       3.697 |      0.942 |
| HUMAN (rater1 vs rest)     | distortion  |  21 |  1     |  1     |  1     |  1     | 0     |       1     |         1     |       2.857 |      1.552 |
| HUMAN (rater1 vs rest)     | harmony     |  30 |  0.931 |  0.931 |  0.85  |  0.879 | 0.333 |       0.667 |         1     |       3.3   |      1.269 |
| HUMAN (rater1 vs rest)     | layout      |  44 |  0.898 |  0.901 |  0.791 |  0.868 | 0.443 |       0.523 |         0.977 |       3.205 |      1.455 |
| HUMAN (rater1 vs rest)     | lighting    |  33 |  0.866 |  0.866 |  0.817 |  0.838 | 0.303 |       0.697 |         1     |       2.03  |      0.87  |

## Coverage (parsed answers / items)

| model                      |   ALL |   distortion |   harmony |   layout |   lighting |
|:---------------------------|------:|-------------:|----------:|---------:|-----------:|
| anthropic/claude-haiku-5.5 |   200 |           50 |        50 |       50 |         50 |
| google/gemini-3.8-flash    |   200 |           50 |        50 |       50 |         50 |
| openai/gpt-6-luna          |   200 |           50 |        50 |       50 |         50 |
| qwen/qwen3.8-flash         |   198 |           50 |        49 |       50 |         49 |
