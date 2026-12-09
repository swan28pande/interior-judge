# interior-judge

Three-person project: can vision LLMs judge interior design like people do, and can a small VLM (RoomRank-4B) do it better?
Plan: `research/proposal.md`. Literature: `research/related_work.md`. Task list: `TASKS.md`.

## Team and streams

| Person | GitHub | Stream |
| --- | --- | --- |
| Swanand | swan28pande | 3. Training data (pairs, soft labels, twins), real-photo collection |
| Shammy | shammykr | 1. Frontier-VLM benchmark, evaluation and RoomRank-4B training (Colab) |
| Prajna | praggybhat | 2. Real-photo dataset and human study |

Work out who you are working for from `git config user.name`, `gh api user --jq .login`, or by asking once.

## Task tracking (required)

`TASKS.md` is the single source of truth for who is doing what.

- **Before starting work**, read `TASKS.md` and find the task it belongs to. If the work is not listed, add it under the right stream first.
- **When a task is finished**, mark it in `TASKS.md` in the same commit as the work:
  `- [x] <task>: <Name>, <YYYY-MM-DD>`. Add a short result if there is one (for example a number, file path or SRCC).
- Credit the person who did the work, even if the task sits in someone else's stream.
- Partly done: leave `[ ]` and add a note, for example `(in progress: 2 of 4 models, Shammy)`.
- Never untick or delete another person's task. If something looks wrong, add a note and tell your user.
- Pull before editing `TASKS.md` (`git pull --rebase`), since three people edit it.
- After marking a task done, tell your user which task you ticked.

## Shared rules

- One rubric wording for human raters, frontier prompts and RoomRank: `src/interior_judge/prompts.py`.
- Manifests go in `data/manifests/*.jsonl`; all metrics come from `src/interior_judge/metrics.py`.
- Run one judge model at a time (OpenRouter free tier: ~50 requests/day). Runs are resumable.
- Ask your user before starting paid or long-running model runs.
- Never commit `.env` or API keys.
- `data/` is gitignored except `data/real_interiors/` (photos + `metadata.csv` with credits). The repo must stay private: Unsplash photos may not be redistributed as a collection.
- The held-out real-photo test split is never used for training.
