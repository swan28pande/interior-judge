# Pairwise in both orders: `sa-bench_test_pairs_s100_n100_g1`

Each pair is shown as A-B and as B-A. acc_ab / acc_ba: accuracy in each order; acc_mean: over all answers; acc_both_orders: right both times; order_consistency: the same image won both times; share_A: how often the judge said 'A' (0.5 = no position bias). 4B models are scored from their 1-5 ratings (tie = 0.5), so they are order-consistent by construction.

| judge                   | how                                           |   n_pairs |   acc_ab |   acc_ba |   acc_mean |   acc_both_orders |   order_consistency |   share_A |
|:------------------------|:----------------------------------------------|----------:|---------:|---------:|-----------:|------------------:|--------------------:|----------:|
| google/gemini-3.8-flash | pairwise, both orders                         |       100 |    0.83  |    0.81  |      0.82  |             0.79  |                0.94 |      0.51 |
| google/gemini-3.8-flash | from ratings (E1_sabench_frontier_stratified) |       100 |    0.695 |    0.695 |      0.695 |             0.695 |                1    |    nan    |

## Accuracy over both orders, by dimension

| judge                   |   distortion |   harmony |   layout |   lighting |
|:------------------------|-------------:|----------:|---------:|-----------:|
| google/gemini-3.8-flash |         0.73 |      0.87 |     0.75 |       0.68 |
