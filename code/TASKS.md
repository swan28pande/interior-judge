# Tasks

Owners: **Swanand** (training data and real-photo collection), **Shammy** (frontier-VLM benchmark, evaluation and RoomRank-4B training), **Prajna** (real-photo dataset and human study).
Full plan: [research/proposal.md](research/proposal.md). Mark a task done with `[x]`, your name and the date. Rules for Claude agents: [CLAUDE.md](CLAUDE.md).

## Setup

- [x] Project proposal and work split: Swanand, 2026-11-30
- [x] GitHub repo with collaborators: Swanand, 2026-11-30
- [x] Pilot run on SA-BENCH (Gemini 3.8 Flash, scores and pairwise): Swanand, 2026-11

## Stream 1: Frontier-VLM benchmark, evaluation and RoomRank-4B training (Shammy)

- [x] E1: run 3–4 models on 200 SA-BENCH test images, one model at a time: Swanand, 2026-12-01. SRCC (ALL): Gemini 3.8 Flash 0.438, GPT-6 Luna 0.362, Qwen3.8 Flash 0.309, Claude Haiku 5.5 0.278; lighting ≈ 0 for all. `experiments/E1_sabench_frontier_stratified/`
- [x] E1: score-only vs evidence-first prompt: Shammy, 2026-12-08. Gemini 3.8 Flash, 200 images: evidence-first SRCC 0.458 vs score-only 0.438 (lighting 0.22 vs ≈ 0). `experiments/E1_sabench_evidence_v1/`
- [x] E1: pairwise in both orders (accuracy, order consistency): Shammy, 2026-12-08. Gemini 3.8 Flash, 100 pairs: SA-BENCH accuracy 0.82, order consistency 0.94, share A 0.51 (from ratings 0.695); real photos accuracy 0.945, consistency 0.93. `experiments/E1_sabench_pairwise_v1/`, `experiments/E2_real_pairwise_test_v1/`
- [x] E1: isotonic calibration of 1–5 scores: Shammy, 2026-12-08. Gemini 3.8 Flash: SRCC 0.438 → 0.484, QWK 0.33 → 0.37, MAE unchanged. `experiments/E1_sabench_calibration_v1/`
- [x] E2: rerun the best setup on the real photos: Swanand, 2026-12-05. Gemini 3.8 Flash, 146 photos × 4 items: SRCC overall 0.59, colour 0.58, layout 0.58, photo 0.64 (one lay rater ≈ 0.52; ceiling ≈ 0.8). `experiments/E2_real_frontier_v1/`
- [ ] E4: score every RoomRank checkpoint with the same metrics
- [ ] Hand the best prompt and frontier rationales to Swanand

4B training moved here from Stream 3 on 2026-12-01 (Swanand's decision). Train on Colab from `Qwen/Qwen3-VL-4B-Instruct`; evaluate every 4B model the same way (vLLM on Colab + `judge run --exp`), including the zero-shot base.

- [x] Colab setup: Qwen3-VL-4B-Instruct, LoRA (PEFT), train and evaluate on Colab: Shammy, 2026-12-08 (scripts in `training/` by Swanand; Shammy's runs in `CPS.ipynb`, `CPS_v2.ipynb`). LR search (3,000 images, max side 768): best lr 1e-4, val SRCC 0.802 (soft) vs 0.801 (hard labels). `experiments/E3_lora_search_v1/`
- [x] Zero-shot Qwen3-VL-4B baseline on the 200 E1 images: Shammy, 2026-12-08. SRCC 0.178 (200 images), 0.244 (full SA-BENCH test, 3,541), 0.746 (real test split, 30 photos). `experiments/E3_4b_sabench200_v1/`, `E3_4b_sabench_full_v1/`, `E4_real_test_v1/`
- [x] Score-SFT baseline: Shammy, 2026-12-08. Score-only LoRA on SA-BENCH train: SRCC 0.826 on the full SA-BENCH test (paper's full FT 0.849), 0.765 on the 200 E1 images, but 0.453 on the real test split (layout 0.13).
- [ ] Train RoomRank-4B (order-symmetric loss, twin invariance loss, anchor-bank scoring)
- [ ] E3 ablations: no symmetry loss, no twin loss, no anchor scoring; LoRA vs full fine-tune
- [ ] E4: SA-BENCH-only vs SA-BENCH + real models (in progress: real test split, 30 photos, SRCC SA-BENCH only 0.453 vs + real stage 0.789 vs zero-shot 0.746; SA-BENCH 200 images 0.765 vs 0.702; the HUMAN row in `E4_real_test_v1/report/report.md` looks off (colour 0.09) and needs checking; Shammy, 2026-12-08)

## Stream 2: Real-photo dataset and human study (Prajna)

- [ ] Rating form with the 4-item rubric (overall, colour combination, layout and function, photo quality)
- [ ] Pilot: ~50 photos × ~30 raters (note: the Supabase rating app already holds 1,861 ratings of all 146 photos by 23 raters, 12–14 per photo, as of 2026-12-02; Swanand)
- [x] Scale raters until split-half reliability ≥ 0.8; report ICC and human ceiling: Swanand, 2026-12-04. Reached without new raters by excluding 3 careless raters and z-scoring per rater: split-half 0.82 overall (colour 0.81, photo 0.81, layout 0.78); one rater vs rest SRCC ≈ 0.52. `experiments/E2_human_ceiling_real_v4/`
- [x] Fix the held-out real-photo test split (never trained on): Swanand, 2026-12-04. 30 of 146 photos, stratified by room type and overall score: `data/real_interiors/splits/test_v1.txt`
- [ ] Photo twins (exposure, blur, noise, crop, white balance) and E2 photo-vs-design test (in progress: twins done for the 146 real photos, 13 variants incl. `amateurize`/`enhance` against the source confound, `judge make-twins`, `experiments/E2_photo_twins_real_v1/`; judge test not run yet; Swanand)
- [ ] Anchor banks: 5 images per score level
- [ ] CLIP/SigLIP + MLP probe baseline
- [x] Ratings CSV in `prepare-custom` format to Shammy and Swanand: Swanand, 2026-12-04. `data/real_interiors/ratings/ratings_long.csv` (anonymised, 4 items), refresh with `judge export-ratings`

## Stream 3: Training data and real-photo collection (Swanand)

- [x] Collect real interior photos: 146 photos in `data/real_interiors/` (Open Images + Unsplash, 5 room types, `metadata.csv` with credits): Swanand, 2026-11-30
- [ ] Register Unsplash downloads (68 pending, API limit 50/hour)
- [ ] Hand the real photos to Prajna for rating
- [ ] Build SA-BENCH pair data (same seed room, weighted by |ΔMOS|) and soft labels (in progress: soft labels and score-only SFT data done, `judge build-sft`; real train split 464 records; SA-BENCH train 14,227 images pending download on Colab; pairs not started; SA-BENCH has no seed-room column, only id and generator model; Swanand)
- [ ] SA-BENCH photo twins for the twin-invariance training data
- [ ] Hand pair data, soft labels and twins to Shammy for training
