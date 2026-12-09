# Human reliability: real photos (E2_human_ceiling_real_v4)

Computed 2026-12-05T04:55:35+00:00 from `data/real_interiors/ratings/ratings_long.csv`, column `score_z` (export 2026-12-05T04:55:26+00:00: 1423 ratings, 146 images, 20 raters).

## Reliability per item

|                           | 0                 | 1               | 2       | 3             |
|:--------------------------|:------------------|:----------------|:--------|:--------------|
| dimension                 | color_combination | layout_function | overall | photo_quality |
| n_images                  | 146               | 146             | 146     | 146           |
| n_raters                  | 20                | 20              | 20      | 20            |
| ratings_per_image         | 9.747             | 9.747           | 9.747   | 9.747         |
| mean                      | 3.652             | 3.795           | 3.843   | 3.985         |
| sd_of_image_means         | 0.716             | 0.643           | 0.687   | 0.654         |
| icc1                      | 0.314             | 0.282           | 0.33    | 0.318         |
| icc1k                     | 0.817             | 0.793           | 0.827   | 0.819         |
| k0                        | 9.746             | 9.746           | 9.746   | 9.746         |
| split_half_r              | 0.677             | 0.641           | 0.692   | 0.682         |
| split_half_sb             | 0.807             | 0.782           | 0.818   | 0.811         |
| split_half_srcc           | 0.641             | 0.59            | 0.664   | 0.649         |
| split_half_srcc_sb        | 0.781             | 0.742           | 0.798   | 0.787         |
| rater_vs_rest_srcc_median | 0.523             | 0.487           | 0.516   | 0.513         |
| rater_vs_rest_srcc_mean   | 0.493             | 0.465           | 0.511   | 0.477         |
| rater_vs_rest_n_raters    | 17                | 17              | 17      | 17            |
| raters_needed_for_0.8     | 8.725             | 10.176          | 8.137   | 8.595         |

## Spearman correlation of image-mean scores between items

| dimension         |   color_combination |   layout_function |   overall |   photo_quality |
|:------------------|--------------------:|------------------:|----------:|----------------:|
| color_combination |                1    |              0.8  |      0.89 |            0.86 |
| layout_function   |                0.8  |              1    |      0.91 |            0.85 |
| overall           |                0.89 |              0.91 |      1    |            0.89 |
| photo_quality     |                0.86 |              0.85 |      0.89 |            1    |
