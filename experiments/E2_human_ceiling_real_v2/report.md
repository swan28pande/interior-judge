# Human reliability: real photos (E2_human_ceiling_real_v2)

Computed 2026-12-05T04:48:03+00:00 from `data/real_interiors/ratings/ratings_long.csv` (export 2026-12-05T04:47:51+00:00: 1715 ratings, 146 images, 22 raters).

## Reliability per item

|                           | 0                 | 1               | 2       | 3             |
|:--------------------------|:------------------|:----------------|:--------|:--------------|
| dimension                 | color_combination | layout_function | overall | photo_quality |
| n_images                  | 146               | 146             | 146     | 146           |
| n_raters                  | 22                | 22              | 22      | 22            |
| ratings_per_image         | 11.747            | 11.747          | 11.747  | 11.747        |
| mean                      | 3.72              | 3.847           | 3.877   | 3.999         |
| sd_of_image_means         | 0.56              | 0.517           | 0.55    | 0.521         |
| icc1                      | 0.158             | 0.155           | 0.172   | 0.175         |
| icc1k                     | 0.688             | 0.684           | 0.709   | 0.714         |
| k0                        | 11.746            | 11.746          | 11.746  | 11.746        |
| split_half_r              | 0.513             | 0.508           | 0.535   | 0.547         |
| split_half_sb             | 0.678             | 0.674           | 0.697   | 0.707         |
| split_half_srcc           | 0.506             | 0.464           | 0.498   | 0.51          |
| split_half_srcc_sb        | 0.672             | 0.634           | 0.665   | 0.675         |
| rater_vs_rest_srcc_median | 0.474             | 0.461           | 0.487   | 0.463         |
| rater_vs_rest_srcc_mean   | 0.434             | 0.406           | 0.447   | 0.405         |
| rater_vs_rest_n_raters    | 19                | 19              | 19      | 19            |
| raters_needed_for_0.8     | 21.321            | 21.747          | 19.302  | 18.837        |

## Spearman correlation of image-mean scores between items

| dimension         |   color_combination |   layout_function |   overall |   photo_quality |
|:------------------|--------------------:|------------------:|----------:|----------------:|
| color_combination |                1    |              0.79 |      0.87 |            0.84 |
| layout_function   |                0.79 |              1    |      0.9  |            0.83 |
| overall           |                0.87 |              0.9  |      1    |            0.86 |
| photo_quality     |                0.84 |              0.83 |      0.86 |            1    |
