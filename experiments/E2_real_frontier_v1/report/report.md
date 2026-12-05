# Results: `E2_real_frontier_v1` (manifest `real-v1`, prompt v1)

SRCC = Spearman correlation with the human MOS (the main metric). QWK = quadratic-weighted kappa.
The HUMAN row is one annotator against the mean of the others, which is a rough ceiling.

## Spearman (SRCC) by dimension

| model                   |     ALL |   color_combination |   layout_function |   overall |   photo_quality |
|:------------------------|--------:|--------------------:|------------------:|----------:|----------------:|
| HUMAN (rater1 vs rest)  | nan     |               0.298 |             0.487 |     0.513 |           0.538 |
| google/gemini-3.8-flash |   0.532 |               0.578 |             0.576 |     0.589 |           0.644 |

## All metrics

| model                   | dimension         |   n |   srcc |   plcc |   krcc |   qwk |   mae |   exact_acc |   within1_acc |   pred_mean |   pred_std |
|:------------------------|:------------------|----:|-------:|-------:|-------:|------:|------:|------------:|--------------:|------------:|-----------:|
| google/gemini-3.8-flash | color_combination | 146 |  0.578 |  0.555 |  0.464 | 0.436 | 0.608 |       0.411 |         0.973 |       3.308 |      0.688 |
| google/gemini-3.8-flash | layout_function   | 146 |  0.576 |  0.564 |  0.474 | 0.289 | 0.71  |       0.363 |         0.918 |       3.185 |      0.619 |
| google/gemini-3.8-flash | overall           | 146 |  0.589 |  0.588 |  0.483 | 0.251 | 0.997 |       0.199 |         0.795 |       2.877 |      0.56  |
| google/gemini-3.8-flash | photo_quality     | 146 |  0.644 |  0.622 |  0.53  | 0.271 | 1.053 |       0.164 |         0.788 |       2.966 |      0.666 |
| google/gemini-3.8-flash | ALL               | 584 |  0.532 |  0.515 |  0.427 | 0.286 | 0.842 |       0.284 |         0.868 |       3.084 |      0.658 |
| HUMAN (rater1 vs rest)  | color_combination | 146 |  0.298 |  0.309 |  0.217 | 0.281 | 1.014 |       0.233 |         0.815 |       3.552 |      1.203 |
| HUMAN (rater1 vs rest)  | layout_function   | 146 |  0.487 |  0.516 |  0.376 | 0.369 | 0.777 |       0.404 |         0.897 |       3.764 |      1.125 |
| HUMAN (rater1 vs rest)  | overall           | 146 |  0.513 |  0.538 |  0.401 | 0.413 | 0.749 |       0.336 |         0.808 |       3.841 |      1.14  |
| HUMAN (rater1 vs rest)  | photo_quality     | 146 |  0.538 |  0.552 |  0.411 | 0.456 | 0.735 |       0.37  |         0.911 |       3.948 |      1.098 |

## Coverage (parsed answers / items)

| model                   |   ALL |   color_combination |   layout_function |   overall |   photo_quality |
|:------------------------|------:|--------------------:|------------------:|----------:|----------------:|
| google/gemini-3.8-flash |   584 |                 146 |               146 |       146 |             146 |
