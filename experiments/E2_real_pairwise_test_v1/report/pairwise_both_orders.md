# Pairwise in both orders: `real-v1_test_pairs_s0_n100_g1`

Each pair is shown as A-B and as B-A. acc_ab / acc_ba: accuracy in each order; acc_mean: over all answers; acc_both_orders: right both times; order_consistency: the same image won both times; share_A: how often the judge said 'A' (0.5 = no position bias). 4B models are scored from their 1-5 ratings (tie = 0.5), so they are order-consistent by construction.

| judge                   | how                                |   n_pairs |   acc_ab |   acc_ba |   acc_mean |   acc_both_orders |   order_consistency |   share_A |
|:------------------------|:-----------------------------------|----------:|---------:|---------:|-----------:|------------------:|--------------------:|----------:|
| google/gemini-3.8-flash | pairwise, both orders              |       100 |     0.93 |     0.96 |      0.945 |              0.91 |                0.93 |     0.525 |
| google/gemini-3.8-flash | from ratings (E2_real_frontier_v1) |       100 |     0.78 |     0.78 |      0.78  |              0.78 |                1    |   nan     |

## Accuracy over both orders, by dimension

| judge                   |   color_combination |   layout_function |   overall |   photo_quality |
|:------------------------|--------------------:|------------------:|----------:|----------------:|
| google/gemini-3.8-flash |                0.94 |              0.83 |      0.84 |            0.84 |
