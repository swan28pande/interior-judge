# Pairwise results: `google/gemini-3.8-flash` on `sa-bench_test_pairs_s100_n100_g1`

Accuracy = share of pairs where the judge picked the image humans rated higher. Chance = 0.50.
'from 1-5 scores' judges the same pairs using the model's separate 1-5 scores (a tie counts as 0.5).

## Accuracy

| group      |   pairwise (A vs B) |   from 1-5 scores |
|:-----------|--------------------:|------------------:|
| ALL        |               0.82  |             0.755 |
| distortion |               0.76  |             0.68  |
| harmony    |               0.92  |             0.92  |
| layout     |               0.8   |             0.7   |
| lighting   |               0.8   |             0.72  |
| gap 1      |               0.75  |             0.714 |
| gap 2      |               0.75  |             0.75  |
| gap 3      |               0.958 |             0.75  |
| gap 4+     |               0.833 |             0.812 |

## Number of pairs

| group      |   pairwise (A vs B) |   from 1-5 scores |
|:-----------|--------------------:|------------------:|
| ALL        |                 100 |               100 |
| distortion |                  25 |                25 |
| harmony    |                  25 |                25 |
| layout     |                  25 |                25 |
| lighting   |                  25 |                25 |
| gap 1      |                  28 |                28 |
| gap 2      |                  24 |                24 |
| gap 3      |                  24 |                24 |
| gap 4+     |                  24 |                24 |

## Position bias

- Judge picked **A** in 49% of answered pairs (humans' better image was A in 55%).
- Pairs answered: 100 / 100
- Ties in the 1-5 scores on these pairs: 35%
