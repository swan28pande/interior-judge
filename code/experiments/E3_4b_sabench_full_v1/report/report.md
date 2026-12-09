# Results: `E3_4b_sabench_full_v1` (manifest `sa-bench_test_full`, prompt v1)

SRCC = Spearman correlation with the human MOS (the main metric). QWK = quadratic-weighted kappa.
The HUMAN row is one annotator against the mean of the others, which is a rough ceiling.

## Spearman (SRCC) by dimension

| model                  |     ALL |   distortion |   harmony |   layout |   lighting |
|:-----------------------|--------:|-------------:|----------:|---------:|-----------:|
| HUMAN (rater1 vs rest) | nan     |        1     |     0.838 |    0.82  |      0.631 |
| qwen3-vl-4b-zeroshot   |   0.244 |        0.199 |     0.574 |   -0.02  |     -0.056 |
| score-lora-sabench     |   0.826 |        0.484 |     0.875 |    0.777 |      0.67  |

## All metrics

| model                  | dimension   |    n |   srcc |   plcc |   krcc |    qwk |   mae |   exact_acc |   within1_acc |   pred_mean |   pred_std |
|:-----------------------|:------------|-----:|-------:|-------:|-------:|-------:|------:|------------:|--------------:|------------:|-----------:|
| qwen3-vl-4b-zeroshot   | distortion  |  446 |  0.199 |  0.067 |  0.153 |  0.001 | 1.52  |       0.087 |         0.572 |       4.996 |      0.04  |
| qwen3-vl-4b-zeroshot   | harmony     | 1348 |  0.574 |  0.442 |  0.423 |  0.084 | 2.181 |       0.024 |         0.304 |       4.728 |      0.535 |
| qwen3-vl-4b-zeroshot   | layout      | 1098 | -0.02  |  0.016 | -0.015 | -0.001 | 1.214 |       0.309 |         0.656 |       4.804 |      0.3   |
| qwen3-vl-4b-zeroshot   | lighting    |  649 | -0.056 | -0.067 | -0.039 | -0.005 | 1.552 |       0.149 |         0.513 |       4.331 |      0.381 |
| qwen3-vl-4b-zeroshot   | ALL         | 3541 |  0.244 |  0.275 |  0.169 |  0.069 | 1.683 |       0.143 |         0.485 |       4.713 |      0.451 |
| score-lora-sabench     | distortion  |  446 |  0.484 |  0.516 |  0.384 |  0.463 | 0.6   |       0.534 |         0.93  |       3.571 |      0.555 |
| score-lora-sabench     | harmony     | 1348 |  0.875 |  0.876 |  0.71  |  0.831 | 0.419 |       0.636 |         0.981 |       2.543 |      1.026 |
| score-lora-sabench     | layout      | 1098 |  0.777 |  0.787 |  0.6   |  0.739 | 0.515 |       0.542 |         0.948 |       3.677 |      0.944 |
| score-lora-sabench     | lighting    |  649 |  0.67  |  0.669 |  0.53  |  0.584 | 0.509 |       0.529 |         0.963 |       2.865 |      0.715 |
| score-lora-sabench     | ALL         | 3541 |  0.826 |  0.832 |  0.661 |  0.791 | 0.488 |       0.574 |         0.961 |       3.083 |      1.034 |
| HUMAN (rater1 vs rest) | distortion  |  255 |  1     |  1     |  1     |  1     | 0     |       1     |         1     |       3.514 |      0.872 |
| HUMAN (rater1 vs rest) | harmony     |  767 |  0.838 |  0.865 |  0.736 |  0.832 | 0.442 |       0.606 |         0.982 |       3.06  |      1.238 |
| HUMAN (rater1 vs rest) | layout      |  929 |  0.82  |  0.848 |  0.719 |  0.81  | 0.399 |       0.651 |         0.99  |       3.978 |      1.045 |
| HUMAN (rater1 vs rest) | lighting    |  475 |  0.631 |  0.64  |  0.584 |  0.633 | 0.421 |       0.579 |         1     |       2.528 |      0.711 |

## Coverage (parsed answers / items)

| model                |   ALL |   distortion |   harmony |   layout |   lighting |
|:---------------------|------:|-------------:|----------:|---------:|-----------:|
| qwen3-vl-4b-zeroshot |  3541 |          446 |      1348 |     1098 |        649 |
| score-lora-sabench   |  3541 |          446 |      1348 |     1098 |        649 |
