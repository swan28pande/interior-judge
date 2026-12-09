# Human reliability: real photos (E2_human_ceiling_real_v3)

Computed 2026-12-05T04:50:51+00:00 from `data/real_interiors/ratings/ratings_long.csv` (export 2026-12-05T04:50:42+00:00: 1423 ratings, 146 images, 20 raters).

## Reliability per item

|                           | 0                 | 1               | 2       | 3             |
|:--------------------------|:------------------|:----------------|:--------|:--------------|
| dimension                 | color_combination | layout_function | overall | photo_quality |
| n_images                  | 146               | 146             | 146     | 146           |
| n_raters                  | 20                | 20              | 20      | 20            |
| ratings_per_image         | 9.747             | 9.747           | 9.747   | 9.747         |
| mean                      | 3.641             | 3.795           | 3.839   | 3.982         |
| sd_of_image_means         | 0.667             | 0.623           | 0.644   | 0.633         |
| icc1                      | 0.237             | 0.241           | 0.252   | 0.273         |
| icc1k                     | 0.751             | 0.756           | 0.766   | 0.785         |
| k0                        | 9.746             | 9.746           | 9.746   | 9.746         |
| split_half_r              | 0.589             | 0.595           | 0.608   | 0.637         |
| split_half_sb             | 0.742             | 0.746           | 0.756   | 0.778         |
| split_half_srcc           | 0.559             | 0.539           | 0.575   | 0.61          |
| split_half_srcc_sb        | 0.717             | 0.7             | 0.73    | 0.758         |
| rater_vs_rest_srcc_median | 0.506             | 0.494           | 0.511   | 0.511         |
| rater_vs_rest_srcc_mean   | 0.493             | 0.468           | 0.508   | 0.485         |
| rater_vs_rest_n_raters    | 17                | 17              | 17      | 17            |
| raters_needed_for_0.8     | 12.897            | 12.612          | 11.877  | 10.648        |

## Spearman correlation of image-mean scores between items

| dimension         |   color_combination |   layout_function |   overall |   photo_quality |
|:------------------|--------------------:|------------------:|----------:|----------------:|
| color_combination |                1    |              0.79 |      0.89 |            0.84 |
| layout_function   |                0.79 |              1    |      0.91 |            0.84 |
| overall           |                0.89 |              0.91 |      1    |            0.88 |
| photo_quality     |                0.84 |              0.84 |      0.88 |            1    |
