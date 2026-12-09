# Human reliability: real photos (E2_human_ceiling_real_v1)

Computed 2026-12-05T04:30:59+00:00 from `data/real_interiors/ratings/ratings_long.csv` (export 2026-12-05T04:30:46+00:00: 1861 ratings, 146 images, 23 raters).

## Reliability per item

|                           | 0                 | 1               | 2       | 3             |
|:--------------------------|:------------------|:----------------|:--------|:--------------|
| dimension                 | color_combination | layout_function | overall | photo_quality |
| n_images                  | 146               | 146             | 146     | 146           |
| n_raters                  | 23                | 23              | 23      | 23            |
| ratings_per_image         | 12.747            | 12.747          | 12.747  | 12.747        |
| mean                      | 3.779             | 3.907           | 3.939   | 4.034         |
| sd_of_image_means         | 0.516             | 0.477           | 0.509   | 0.48          |
| icc1                      | 0.134             | 0.13            | 0.146   | 0.152         |
| icc1k                     | 0.663             | 0.656           | 0.686   | 0.696         |
| k0                        | 12.746            | 12.746          | 12.746  | 12.746        |
| split_half_r              | 0.488             | 0.484           | 0.513   | 0.528         |
| split_half_sb             | 0.656             | 0.652           | 0.678   | 0.692         |
| split_half_srcc           | 0.48              | 0.444           | 0.48    | 0.486         |
| split_half_srcc_sb        | 0.649             | 0.615           | 0.649   | 0.655         |
| rater_vs_rest_srcc_median | 0.463             | 0.441           | 0.482   | 0.451         |
| rater_vs_rest_srcc_mean   | 0.408             | 0.377           | 0.425   | 0.372         |
| rater_vs_rest_n_raters    | 20                | 20              | 20      | 20            |
| raters_needed_for_0.8     | 25.925            | 26.778          | 23.376  | 22.267        |

## Spearman correlation of image-mean scores between items

| dimension         |   color_combination |   layout_function |   overall |   photo_quality |
|:------------------|--------------------:|------------------:|----------:|----------------:|
| color_combination |                1    |              0.79 |      0.87 |            0.83 |
| layout_function   |                0.79 |              1    |      0.89 |            0.82 |
| overall           |                0.87 |              0.89 |      1    |            0.85 |
| photo_quality     |                0.83 |              0.82 |      0.85 |            1    |
