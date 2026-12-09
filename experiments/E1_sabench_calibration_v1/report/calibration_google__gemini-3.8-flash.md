# Isotonic calibration: `google/gemini-3.8-flash` on `E1_sabench_frontier_stratified`

Maps fit per dimension on `E1_sabench_calibration_v1` (`google/gemini-3.8-flash`, 200 items, not test images), then applied to the test predictions. SRCC can barely change; MAE, QWK and accuracy should improve.

| dimension   | when   |   n |   srcc |   plcc |   mae |   qwk |   exact_acc |   within1_acc |   pred_mean |   pred_std |
|:------------|:-------|----:|-------:|-------:|------:|------:|------------:|--------------:|------------:|-----------:|
| distortion  | before |  50 |  0.512 |  0.498 | 0.925 | 0.435 |       0.34  |         0.8   |       3.2   |      0.849 |
| distortion  | after  |  50 |  0.512 |  0.514 | 0.954 | 0.435 |       0.34  |         0.8   |       2.973 |      0.78  |
| harmony     | before |  50 |  0.617 |  0.637 | 0.904 | 0.459 |       0.28  |         0.8   |       3.24  |      0.618 |
| harmony     | after  |  50 |  0.617 |  0.616 | 0.912 | 0.558 |       0.38  |         0.82  |       2.769 |      0.791 |
| layout      | before |  50 |  0.569 |  0.556 | 1.02  | 0.328 |       0.28  |         0.72  |       2.72  |      0.492 |
| layout      | after  |  50 |  0.569 |  0.541 | 0.991 | 0.319 |       0.28  |         0.7   |       3.06  |      0.593 |
| lighting    | before |  50 |  0.14  |  0.144 | 1.22  | 0.064 |       0.16  |         0.58  |       2.92  |      0.392 |
| lighting    | after  |  50 |  0.151 |  0.163 | 1.229 | 0.062 |       0.14  |         0.6   |       2.709 |      0.154 |
| ALL         | before | 200 |  0.438 |  0.439 | 1.017 | 0.332 |       0.265 |         0.725 |       3.02  |      0.648 |
| ALL         | after  | 200 |  0.484 |  0.478 | 1.022 | 0.37  |       0.285 |         0.73  |       2.878 |      0.651 |
