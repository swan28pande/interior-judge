# Score-only LoRA training (Qwen3-VL-4B, Colab)

**Decision (2026-12-05, Swanand):** train with LoRA first; full fine-tuning only if LoRA stays well below SRCC ≈ 0.8 on SA-BENCH. Training is in Shammy's stream (see `TASKS.md`).

**What is trained:** image + score-only rubric prompt (`prompts.build_score_only_prompt`, the same wording as the judges and the rating app) → one digit, 1–5.
- **Loss:** soft-label cross-entropy over the five digit tokens. The soft label is the spread of human ratings over 1–5 (`interior_judge/sft.py`).
- **Score at inference:** the expected value Σ k·P(k), which is continuous and ranks better than the top digit.
- **LoRA:** rank 64, alpha 128, on all language-model linear layers. The vision-language merger is trained fully; the vision encoder is frozen.
- **Optimiser:** AdamW, lr 1e-4, cosine schedule, effective batch 16, 2 epochs.

## Colab (L4 or A100; a T4 has no bf16 and will be slow)

```bash
git clone <repo> && cd cps
pip install -e . -r training/requirements.txt

judge download-sa-bench                   # all SA-BENCH images (~18k, several GB)
judge build-sft                           # data/sft/score_only/{sa-bench_train,real_train}.jsonl
judge prepare --n-per-level 10            # sa-bench_test manifest (the E1 200 images) for evaluation
judge prepare-custom data/real_interiors/ratings/ratings_long.csv --name real-v1 \
    --image-root data/real_interiors --score-col score_z

# 1. smoke test: a few steps on the small real set, checks module names, tokens and memory
python training/train_score_lora.py --train data/sft/score_only/real_train.jsonl --out /content/smoke --max-steps 5

# 2. main run: SA-BENCH train (14,227 images x 1 item); 5% of images held out for validation
python training/train_score_lora.py --train data/sft/score_only/sa-bench_train.jsonl --out checkpoints/score-lora-sabench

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
