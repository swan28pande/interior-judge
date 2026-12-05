# E2: photo twins of the real photos, v1 (data only, no judge runs yet)

**Why:** in our real set, the photo source alone predicts the overall score with SRCC 0.59. Unsplash photos (professional) average z-MOS 4.25, Open Images snapshots 3.48. That beats the one-extra-rater bar (≈ 0.52). So a judge can look good by recognising professional photography. Twins keep the room fixed and change only the photo. They show whether a judge scores the design or the photograph, and they give RoomRank twin-invariance training pairs.
**Made:** 2026-12-05, by Swanand. Code: `src/interior_judge/twins.py`. Command: `uv run judge make-twins`. Deterministic (seed from file name + variant).

## What was made

- 146 photos × 13 variants = **1,898 twins** in `data/twins/twins-real-v1/<variant>/<file>`. That's 390 MB, gitignored; regenerate with the command above (≈ 3 min).
- Manifest `data/manifests/twins-real-v1.jsonl`: 7,592 items (twin × 4 rubric items). Each item carries the original photo's human z-MOS, plus `meta.variant`, `meta.expected_photo_quality`, `meta.source_item` and `meta.split`.
- **Test split carries over:** the twins of the 30 held-out photos (390 twins) are marked `split: test` and must never be used for training.

| Variant | What it does | Expected photo quality |
|---|---|---|
| `identity` | Original, re-encoded like every twin (JPEG q95). The reference for comparisons | – |
| `exposure_down` / `exposure_up` | −1.5 EV / +1.0 EV in linear light, highlights clip | lower |
| `blur` | Gaussian blur, radius 3 px | lower |
| `noise` | Luminance + colour noise, σ = 18/255 | lower |
| `jpeg` | JPEG quality 8 (blocking artefacts) | lower |
| `lowres` | Downscale ×4, upscale back | lower |
| `wb_warm` / `wb_cool` | Tungsten-orange / blue colour cast | lower |
| `tilt` | 5° rotation, cropped to fill the frame | lower |
| `crop` | Keep 85% of each side, mild random offset | about the same |
| `amateurize` | "Phone snapshot": 2.5° tilt, −0.8 EV, warm cast, soft, noisy | lower |
| `enhance` | "Professional edit": grey-world white balance, mid-grey exposure, auto-contrast, +15% saturation, sharpening | higher |

`amateurize` and `enhance` target the source confound directly: an Unsplash room made to look like a snapshot, and an Open Images room given a professional edit.

## Checks (`twin_checks.csv`, median change vs `identity` over 146 photos)

| Variant | Brightness Δ | Contrast × | Sharpness × | Clipped Δ | Warmth Δ | Colourfulness × |
|---|---|---|---|---|---|---|
| exposure_down | −0.22 | 0.62 | 0.41 | 0.00 | −0.02 | 0.62 |
| exposure_up | +0.16 | 1.16 | 1.53 | +0.25 | +0.01 | 1.30 |
| blur | 0 | 0.94 | **0.006** | 0 | 0 | 0.97 |
| noise | 0 | 1.05 | 15.1* | +0.01 | 0 | 1.01 |
| jpeg | 0 | 1.00 | 0.63 | 0 | 0 | 1.02 |
| lowres | 0 | 0.96 | **0.014** | 0 | 0 | 0.98 |
| wb_warm | +0.01 | 1.01 | 1.02 | 0 | **+0.14** | 1.03 |
| wb_cool | −0.01 | 0.98 | 0.95 | 0 | **−0.14** | 1.14 |
| tilt | 0 | 1.01 | 0.53 | 0 | 0 | 1.02 |
| crop | 0 | 1.01 | 0.54 | 0 | 0 | 1.01 |
| amateurize | −0.12 | 0.78 | 3.2* | 0 | +0.05 | 0.76 |
| enhance | 0 | **1.17** | 3.3 | +0.04 | 0 | **1.28** |

Each transform moves the measure it targets, and leaves the others mostly alone. \*The sharpness measure (Laplacian variance) also rises with noise, so for `noise` and `amateurize` it reflects noise, not detail.

`exposure_up` was first +1.5 EV. That clipped 44% of pixels on the median photo and washed out walls and art, which removes design information, so it was lowered to +1.0 EV (24% clipped).

`contact_sheet.jpg` shows every variant for one Open Images and one Unsplash living room.

## Caveats

- `crop`, `tilt` and `amateurize` remove some of the frame, so a small change in the layout score is defensible for them. The cleanest invariance tests are exposure, blur, noise, jpeg, lowres and white balance.
- Twins share the original's human labels by assumption: nobody rated the twins. Strong exposure and white-balance casts can change how colours look, so colour-combination invariance is a weaker assumption than overall or layout invariance.

## Next: the E2 photo-vs-design test (needs approval, not run)

Run a judge on the twins and measure, per variant:
- **design drift:** the change in the overall, colour and layout scores vs `identity` (should be ≈ 0);
- **photo sensitivity:** the change in the photo-quality score (should go in the expected direction);
- **source flip:** whether `amateurize` on Unsplash and `enhance` on Open Images close the 0.8-point source gap.

This needs `prompts.py` entries for `photo_quality`, `color_combination` and `layout_function`, worded as in the rating app.
