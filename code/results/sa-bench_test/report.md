# Results: `sa-bench_test` (prompt v1)

SRCC = Spearman correlation with the human MOS (the main metric). QWK = quadratic-weighted kappa.
The HUMAN row is one annotator against the mean of the others, which is a rough ceiling.

## Spearman (SRCC) by dimension

| model                             |     ALL |   distortion |   harmony |   layout |   lighting |
|:----------------------------------|--------:|-------------:|----------:|---------:|-----------:|
| HUMAN (rater1 vs rest)            | nan     |        1     |     0.931 |    0.898 |      0.866 |
| google/gemini-3.8-flash           |   0.493 |        0.423 |     0.761 |    0.496 |      0.41  |
| google/gemma-4-31b-it:free        |   0.682 |      nan     |     1     |  nan     |    nan     |
| nvidia/nemotron-3.5-super-vl:free |   0.205 |      nan     |     0.61  |    0.145 |      0.209 |

## All metrics

| model                                              | dimension   |   n |   srcc |   plcc |   krcc |    qwk |   mae |   exact_acc |   within1_acc |   pred_mean |   pred_std |
|:---------------------------------------------------|:------------|----:|-------:|-------:|-------:|-------:|------:|------------:|--------------:|------------:|-----------:|
| dots-studio/dots-3-note-preview:free               | distortion  |   3 |        |        |        |  0     | 2.667 |       0     |         0     |       3.667 |      0.471 |
| dots-studio/dots-3-note-preview:free               | ALL         |   3 |        |        |        |  0     | 2.667 |       0     |         0     |       3.667 |      0.471 |
| google/gemini-3.8-flash                            | distortion  |  25 |  0.423 |  0.422 |  0.372 |  0.377 | 1     |       0.28  |         0.8   |       3.04  |      0.871 |
| google/gemini-3.8-flash                            | harmony     |  25 |  0.761 |  0.777 |  0.656 |  0.603 | 0.744 |       0.36  |         0.88  |       3.2   |      0.693 |
| google/gemini-3.8-flash                            | layout      |  25 |  0.496 |  0.493 |  0.424 |  0.355 | 0.992 |       0.36  |         0.68  |       2.76  |      0.65  |
| google/gemini-3.8-flash                            | lighting    |  25 |  0.41  |  0.424 |  0.348 |  0.323 | 0.94  |       0.4   |         0.64  |       2.84  |      0.674 |
| google/gemini-3.8-flash                            | ALL         | 100 |  0.493 |  0.5   |  0.41  |  0.414 | 0.919 |       0.35  |         0.75  |       2.96  |      0.747 |
| google/gemma-4-31b-it:free                         | distortion  |   1 |        |        |        |        | 0     |       1     |         1     |       1     |      0     |
| google/gemma-4-31b-it:free                         | harmony     |   3 |  1     |  0.996 |  1     |  1     | 0.2   |       1     |         1     |       2.667 |      1.7   |
| google/gemma-4-31b-it:free                         | layout      |   1 |        |        |        |        | 0     |       1     |         1     |       1     |      0     |
| google/gemma-4-31b-it:free                         | lighting    |   2 |        |        |        | -0.286 | 1.5   |       0.5   |         0.5   |       1.5   |      0.5   |
| google/gemma-4-31b-it:free                         | ALL         |   7 |  0.682 |  0.692 |  0.63  |  0.696 | 0.514 |       0.857 |         0.857 |       1.857 |      1.355 |
| nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free | distortion  |   3 |        |        |        |  0     | 4     |       0     |         0     |       5     |      0     |
| nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free | ALL         |   3 |        |        |        |  0     | 4     |       0     |         0     |       5     |      0     |
| nvidia/nemotron-3.5-super-vl:free                  | distortion  |  11 |        |        |        |  0     | 2.364 |       0.273 |         0.273 |       5     |      0     |
| nvidia/nemotron-3.5-super-vl:free                  | harmony     |  13 |  0.61  |  0.616 |  0.537 |  0.28  | 1.569 |       0.154 |         0.462 |       4.538 |      0.929 |
| nvidia/nemotron-3.5-super-vl:free                  | layout      |  12 |  0.145 |  0.13  |  0.125 |  0.036 | 1.583 |       0.167 |         0.583 |       4.5   |      0.5   |
| nvidia/nemotron-3.5-super-vl:free                  | lighting    |  12 |  0.209 |  0.207 |  0.186 |  0.043 | 1.75  |       0.25  |         0.5   |       4.667 |      0.471 |
| nvidia/nemotron-3.5-super-vl:free                  | ALL         |  48 |  0.205 |  0.254 |  0.178 |  0.078 | 1.8   |       0.208 |         0.458 |       4.667 |      0.624 |
| HUMAN (rater1 vs rest)                             | distortion  |  21 |  1     |  1     |  1     |  1     | 0     |       1     |         1     |       2.857 |      1.552 |
| HUMAN (rater1 vs rest)                             | harmony     |  30 |  0.931 |  0.931 |  0.85  |  0.879 | 0.333 |       0.667 |         1     |       3.3   |      1.269 |
| HUMAN (rater1 vs rest)                             | layout      |  44 |  0.898 |  0.901 |  0.791 |  0.868 | 0.443 |       0.523 |         0.977 |       3.205 |      1.455 |
| HUMAN (rater1 vs rest)                             | lighting    |  33 |  0.866 |  0.866 |  0.817 |  0.838 | 0.303 |       0.697 |         1     |       2.03  |      0.87  |

## Coverage (parsed answers / items)

| model                                              |   ALL |   distortion |   harmony |   layout |   lighting |
|:---------------------------------------------------|------:|-------------:|----------:|---------:|-----------:|
| dots-studio/dots-3-note-preview:free               |     3 |            3 |         0 |        0 |          0 |
| google/gemini-3.8-flash                            |   100 |           25 |        25 |       25 |         25 |
| google/gemma-4-26b-a4b-it:free                     |     0 |            0 |         0 |        0 |          0 |
| google/gemma-4-31b-it:free                         |     7 |            1 |         3 |        1 |          2 |
| nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free |     3 |            3 |         0 |        0 |          0 |
| nvidia/nemotron-3.5-super-vl:free                  |    48 |           11 |        13 |       12 |         12 |
