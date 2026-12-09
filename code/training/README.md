# Score-only LoRA training (Qwen3-VL-4B, Colab)

**Decision (2026-12-05, Swanand):** train with LoRA first; full fine-tuning only if LoRA stays well below SRCC ≈ 0.8 on SA-BENCH. Training is in Shammy's stream (see `TASKS.md`).

Step-by-step instructions for the whole stream (setup, Colab, search, evaluation, reporting): [`docs/shammy_instructions.md`](../docs/shammy_instructions.md).

## Hyperparameters and where they come from (looked up 2026-12-05)

The closest prior run is **SA-IQA (SA-BENCH paper, arXiv 2512.05098)**. It fine-tuned **Qwen3-VL-4B on SA-BENCH train** and reached **SRCC 0.849** (Table 5). Recipe: full fine-tuning of the language model with the vision encoder and connector frozen, AdamW, **lr 2e-5, 3 epochs, effective batch 256**, target = rating words (excellent…bad) read out as an expected score. Their LoRA run (Ovis2.5-9B) reached only 0.617. Its settings were rank 32, alpha 64, all linear layers, connector frozen, and "other parameters matched full fine-tuning", which implies **lr 2e-5. That's about 10× lower than LoRA usually needs, and is the most likely reason LoRA looked bad.** These LoRA details come from an extracted summary of their appendix; check Table 8 / App. E.2 in the PDF before citing.

| Setting | Our default | Evidence |
|---|---|---|
| LoRA rank / alpha | 64 / 128 | Qwen3-VL's own fine-tune code defaults (r 64, α 128). SA-IQA used 32/64; VisJudge 128/128. |
| Target layers | all language-model linear layers | SA-IQA LoRA and VisJudge: all linear layers. Qwen's code uses attention only, which is weaker. |
| Vision encoder / connector | frozen / frozen (`--train-merger` to train it) | SA-IQA's 0.849 run froze both. Qwen's LoRA recipe freezes everything but LoRA. |
| Learning rate | **1e-4** (search 5e-5, 1e-4, 2e-4) | Full FT on this task: 2e-5 (SA-IQA, DeQA, Q-Align); Qwen's 4B script 1e-5. Q-Align's LoRA script: **2e-4**. LoRA needs a higher lr than full FT, and SA-IQA's LoRA at ~2e-5 underperformed. |
| Epochs | 3, keep best by validation SRCC | SA-IQA, DeQA, Q-Align (repo scripts): 3. Q-Align LoRA: 1. |
| Effective batch | 64 (4 × 16 accumulation) | DeQA 64, Q-Align ~64, SA-IQA 256, Qwen script 16 per GPU. 64 gives ~210 steps per epoch on 13.5k images. |
| Warmup / schedule / weight decay / grad clip | 3% / cosine / 0 / 1.0 | Identical in Qwen's 4B script, DeQA and Q-Align. |
| LoRA dropout | 0.05 | Qwen code default. |
| Loss | soft-label CE over 5 answer tokens | DeQA-Score: soft labels beat one-hot (its Table 6). |
| Image size | longest side 1024 px | Same as our judge pipeline. Qwen's 4B example uses only 224×224 (max_pixels 50176) and SA-IQA doesn't report it. Interiors need detail (layout, distortion), so 1024 is deliberate; it costs ~1,000 visual tokens per image. |

**Not settled by the literature,** so test it rather than assume:
1. **Learning rate.** No paper sweeps it for LoRA on this task.
2. **Answer tokens: digits (ours) vs rating words** (SA-IQA, Q-Align). Q-Align found words about 10% better out of distribution. We use digits because the raters saw 1–5. Worth one ablation run.
3. **Training the connector** (`--train-merger`).

**SA-BENCH split:** the paper's train/test split is by scene ("4:1… at the scene level", 14,212 train / 3,541 test). Our train = full minus test gives 14,227, about the same; the 15-image difference is unexplained. Validation is 5% of training images.

## Search plan (validation split only; never the test sets)

```bash
# Each run: 3,000 training images, 3 epochs, ~140 optimizer steps. Compare best val SRCC in run.json.
for lr in 5e-5 1e-4 2e-4; do
  python training/train_score_lora.py --train data/sft/score_only/sa-bench_train.jsonl --subset 3000 --lr $lr --out checkpoints/search/lr$lr
done
# then, at the best lr: --rank 16 and --rank 128; --train-merger; --loss hard
```

Pick the best by validation SRCC, train once on all of SA-BENCH train with it, then evaluate once on the test sets. Report the search in the paper.

## Method

**What is trained:** image + score-only rubric prompt (`prompts.build_score_only_prompt`, the same wording as the judges and the rating app) → one digit, 1–5.
- **Loss:** soft-label cross-entropy over the five digit tokens. The soft label is the spread of human ratings over 1–5 (`interior_judge/sft.py`).
- **Score at inference:** the expected value Σ k·P(k), which is continuous and ranks better than the top digit.
- **LoRA and optimiser:** see the table above.

## Colab (L4 or A100; a T4 has no bf16 and will be slow)

```bash
git clone <repo> cps && cd cps/code   # the code lives in code/
pip install -e . -r training/requirements.txt

judge download-sa-bench                   # all SA-BENCH images (~18k, several GB)
judge build-sft                           # data/sft/score_only/{sa-bench_train,real_train}.jsonl
judge prepare --n-per-level 10            # sa-bench_test manifest (the E1 200 images) for evaluation
judge prepare-custom data/real_interiors/ratings/ratings_long.csv --name real-v1 \
    --image-root data/real_interiors --score-col score_z

# 1. smoke test: a few steps on the small real set, checks module names, tokens and memory
python training/train_score_lora.py --train data/sft/score_only/real_train.jsonl --out /content/smoke --max-steps 5

# 2. search (see above), then the main run with the chosen lr: SA-BENCH train (14,227 images); 5% held out for validation
python training/train_score_lora.py --train data/sft/score_only/sa-bench_train.jsonl --lr <best> --out checkpoints/score-lora-sabench
# Colab dropped the session? Rerun the same command with --resume: it continues from <out>/last
# (adapter, optimizer, schedule and step are saved at every eval, i.e. every 50 steps). Put --out on Drive.

# 3. evaluate the same way as the frontier judges
python training/eval_score_lora.py --adapter checkpoints/score-lora-sabench/best \
    --manifest sa-bench_test --exp E3_score_lora_sabench_v1 --name score-lora-sabench
judge report --manifest sa-bench_test --exp E3_score_lora_sabench_v1
python training/eval_score_lora.py --adapter checkpoints/score-lora-sabench/best \
    --manifest real-v1 --test-split-only --exp E4_score_lora_real_v1 --name score-lora-sabench
judge report --manifest real-v1 --exp E4_score_lora_real_v1
```

Then commit the `experiments/E3_*` and `E4_*` folders (predictions and reports). Don't commit checkpoints: keep them on Drive or a private Hugging Face repo.

## Rules

- **Real photos:** `real_train.jsonl` has only the 116 training photos (`build-sft` asserts this). Never train on `data/real_interiors/splits/test_v1.txt` or the test-split twins.
- Use real photos for a short second LoRA stage on top of the SA-BENCH model, not alone: 464 records would overfit.
- Pin `--revision` to a commit hash of the base model once chosen, and keep it the same for training and evaluation.
- The scripts are written for transformers ≥ 4.57 and peft ≥ 0.13. They have only been syntax-checked, not run on a GPU, so run the smoke test first.
