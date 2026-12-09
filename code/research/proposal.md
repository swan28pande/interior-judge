# Project Proposal

Nov 30, 2026 · Swanand · Live doc: https://claude.ai/artifact/DVeSzgu2uDXoWocwETA86j

**Goal:** build and validate a small (≤4B) open VLM that judges interior design quality as well as one extra human rater, on both AI-generated and real interior photos.

## Problem

Frontier VLMs rank interiors reasonably but score them poorly, and no one has tested them on real photos rated by lay people.

- **SA-BENCH** (Gao et al., CVPRW 2026) reports zero-shot overall SRCC of 0.30–0.39 for GPT-5, Gemini 2.5 Pro and Claude 3.5, with layout and lighting near zero. Only a full fine-tune of a 9B model (SA-IQA) reaches 0.86; LoRA reached 0.62.
- **Our pilot** (100 SA-BENCH images): Gemini 3.8 Flash gets SRCC 0.49 on 1–5 scores, but 82% pairwise accuracy versus 75.5% when the same pairs are compared via its 1–5 scores. The human rater-vs-rest ceiling is 0.87–0.93.
- The literature agrees: VLMs *rank better than they score* (MLLM-as-a-Judge; "Can Rank but Cannot Score"), inflate scores toward 4 (VisJudge-Bench), and flip 45–61% of pairwise verdicts when image order is swapped.

**Gaps we target:** no ≤4B interior judge exists; no dataset of real interior photos with lay ratings exists; and nobody separates *design quality* from *photo quality*, which VLMs are known to confuse (Visual Persuasion, ICML 2026).

## Proposed method: RoomRank-4B

RoomRank is a 4B VLM trained to **compare** two rooms rather than score one, then turns comparisons into calibrated 1–5 scores against a small anchor bank. It builds on our pilot finding that pairwise judging beats direct scoring.

**Base model:** Qwen3-VL-4B (fallback Gemma 3 4B), LoRA and full fine-tune both tested.

**Three new parts:**

1. **Order-symmetric pairwise training.** Each training pair is shown in both orders. The loss is cross-entropy on the human-preferred image plus a consistency term that forces P(A>B) = 1 − P(B>A). This targets the position bias the literature reports, at the source.
2. **Design-vs-photo disentanglement.** We make "photo twins": the same room with only photo changes (exposure, blur, noise, crop, white balance). The design head must give twins the same score (invariance loss), while a separate photo-quality head must rank them. Neither SA-BENCH nor any interior judge does this.
3. **Anchor-bank scoring.** At inference the test image is compared with ~25 anchor images of known MOS (5 per level). Bradley–Terry MAP turns the win probabilities into a 1–5 score (Compare2Score-style). Swapping the anchor bank lets one model move from AI images to real photos without retraining.

**Training data and targets**

- Pairs from SA-BENCH train (~14k images, designer MOS), sampled within the same seed room and weighted by |ΔMOS|.
- Soft labels from rater histograms (DeQA-Score) instead of hard MOS, so rater disagreement is kept.
- Our real-photo set: 1–5 ratings on overall design, colour combination, layout and function, and photo quality.
- Optional: frontier-VLM rationales (Gemini) distilled for format only; human labels stay the target.
- Optional stage 2: GRPO with a Thurstone pairwise reward (VisualQuality-R1 style) if SFT plateaus.

## Experiments

Four experiments. The primary metric is SRCC with human MOS. Pairwise runs also report accuracy and order consistency.

| # | Question | Setup |
| --- | --- | --- |
| E1 | How well do frontier VLMs judge AI-generated interiors? | SA-BENCH, 200 test images, 3–4 models. Score-only vs evidence-first prompt; 1–5 scores vs pairwise in both orders; isotonic calibration of scores |
| E2 | Do they judge real photos as well as humans do? | Our real photos with the 4-item rubric, same prompts as E1. Human ceiling (ICC, split-half), and photo twins to test whether judges confuse photo quality with design |
| E3 | Does RoomRank-4B beat the baselines? | SA-BENCH. Baselines: CLIP/SigLIP + MLP probe, score-SFT, SA-IQA's reported numbers. Ablate the symmetry loss, twin loss and anchor scoring |
| E4 | Does it transfer to real photos? | Train on SA-BENCH only vs SA-BENCH + real; test on held-out real photos; compare with the best frontier judge from E2 |

**Success criteria:** RoomRank-4B reaches SRCC ≥ 0.80 on SA-BENCH (SA-IQA 9B: 0.86), beats the best frontier zero-shot judge on real photos, and has ≥ 90% order consistency.

## Work streams (3 people, in parallel)

The work splits into three streams that can start on day one. Streams 1 and 3 begin on SA-BENCH, which is already downloaded, while Stream 2 collects the real data they will both need later.

| Stream | Owner | Experiments | Tasks | Hands off |
| --- | --- | --- | --- | --- |
| **1. Frontier-VLM benchmark, evaluation and RoomRank-4B training** | Shammy | E1, E2 judge runs, E3, E4 | Run models one at a time with the `judge` pipeline; prompt and pairwise runs; calibration; rerun on real photos; on Colab: zero-shot Qwen3-VL-4B, score-SFT baseline, RoomRank and its ablations, SA-BENCH-only vs SA-BENCH + real models; score every checkpoint with the same metrics | All result tables and checkpoints → paper |
| **2. Real-photo dataset and human study** | Prajna | E2 data and twins, probe baseline | Rating form with the 4-item rubric; pilot ~50 photos × ~30 raters, then scale; human ceiling; photo twins; anchor banks (5 per level); CLIP/SigLIP + MLP probe baseline | Ratings CSV in `prepare-custom` format → Shammy and Swanand; twins, anchor banks and probe baseline → Shammy |
| **3. Training data and real-photo collection** | Swanand | E3, E4 training data | Collect real interior photos (done: 146 photos, Open Images + Unsplash); build SA-BENCH pair and soft-label data; SA-BENCH photo twins for training | Real photos → Prajna for rating; pairs, soft labels and twins → Shammy for training |

**Shared rules so the streams fit together**

- One rubric wording for human raters, frontier prompts and RoomRank (`prompts.py` is the single source).
- One data format: manifests in `data/manifests/*.jsonl`, metrics only from `metrics.py`.
- A fixed held-out real-photo test split, chosen by Stream 2 first and never trained on.
- Weekly sync: each stream reports one table of numbers and one blocker.

**Dependencies:** Shammy's E2 runs and E4 models and Prajna's twin tests wait for the first rated real-photo batch. Until then Shammy and Swanand work on SA-BENCH, so no one is idle. Shammy's training waits on Swanand's pair data and soft labels. (4B training moved from Stream 3 to Stream 1 on 2026-12-01.)

## Plan, deliverables and risks

1. **Benchmark** (E1): finish SA-BENCH runs with the existing `judge` pipeline.
2. **Collect real data** (E2): pilot ~50 photos with ~30 raters, then scale the number of raters until split-half reliability ≥ 0.8.
3. **Build RoomRank-4B** (E3): baselines first, then the full model and ablations.
4. **Transfer and write-up** (E4).

**Deliverables:** the first real-interior lay-rating dataset, a frontier-VLM benchmark on it, the open RoomRank-4B weights, and a paper.

**Risks and fallbacks**

- *Too few raters per image* → report the ceiling honestly and use pairwise ratings, which need fewer raters.
- *4B too weak for layout and lighting* → try Qwen3-VL-8B, or add depth/colour features as extra inputs (DART-I idea).
- *LoRA underperforms, as in SA-IQA* → full fine-tune with the vision encoder frozen.
- *OpenRouter free-tier limits* (50 requests/day) → one model at a time, resumable runs, small paid budget for flagship models.
- *SA-BENCH licence* is non-commercial research only → release weights for research use.
