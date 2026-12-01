"""Query judge models over a manifest. Each model writes one JSONL file. A run is
resumable: items already answered successfully for the same prompt version are skipped,
and failed items are retried on the next run."""

from __future__ import annotations

import asyncio
import json
import random
from pathlib import Path

import yaml
from tqdm.asyncio import tqdm

from . import CONFIG_DIR, PROJECT_ROOT, RESULTS_DIR
from .client import DailyLimitError, OpenRouter, Pacer
from .prompts import PROMPT_VERSION, SYSTEM, build_prompt, parse_response


def load_models(preset: str | None, models: list[str] | None) -> list[dict]:
    if models:
        return [{"id": m} for m in models]
    cfg = yaml.safe_load((CONFIG_DIR / "models.yaml").read_text())
    if preset not in cfg:
        raise SystemExit(f"Unknown preset {preset!r}; choose from {list(cfg)}")
    return cfg[preset]


def raw_path(manifest: str, model_id: str) -> Path:
    return RESULTS_DIR / "raw" / manifest / (model_id.replace("/", "__").replace(":", "_") + ".jsonl")


def _done_ids(path: Path) -> set[str]:
    if not path.exists():
        return set()
    done = set()
    for line in path.read_text().splitlines():
        r = json.loads(line)
        if r.get("prompt_version") == PROMPT_VERSION and r.get("score") is not None:
            done.add(r["item_id"])
    return done


async def _run_model(client: OpenRouter, manifest: str, items: list[dict], spec: dict,
                     concurrency: int, rpm: float) -> None:
    model = spec["id"]
    out = raw_path(manifest, model)
    out.parent.mkdir(parents=True, exist_ok=True)
    done = _done_ids(out)
    todo = [it for it in items if it["item_id"] not in done]
    # Fixed shuffle: if the quota stops a run early, the partial results still cover every dimension and score level.
    random.Random(0).shuffle(todo)
    if not todo:
        print(f"[{model}] all {len(items)} items done")
        return
    is_free = model.endswith(":free")
    pacer = Pacer(spec.get("rpm", rpm if is_free else 0))
    sem = asyncio.Semaphore(spec.get("concurrency", 1 if is_free else concurrency))
    stop = asyncio.Event()
    stats = {"ok": 0, "unparsed": 0, "error": 0}

    async def one(it: dict) -> None:
        if stop.is_set():
            return
        async with sem:
            if stop.is_set():
                return
            try:
                res = await client.judge(
                    model, SYSTEM, build_prompt(it["dimension"]), PROJECT_ROOT / it["image_path"],
                    max_tokens=spec.get("max_tokens", 2048),
                    temperature=spec.get("temperature", 0.0),
                    extra=spec.get("extra"), pacer=pacer,
                    # Free-tier retries still burn the daily quota, so give up sooner.
                    max_retries=spec.get("max_retries", 3 if is_free else None),
                )
            except DailyLimitError as e:
                if not stop.is_set():
                    tqdm.write(f"[{model}] daily free quota exhausted; stopping. Re-run later to resume. ({e})")
                stop.set()
                return
            score, reasoning = parse_response(res.get("content"))
            if score is None and res.get("model_reasoning") and not res.get("content"):
                score, reasoning = parse_response(res["model_reasoning"])
            stats["error" if "error" in res else ("ok" if score is not None else "unparsed")] += 1
            rec = {
                "item_id": it["item_id"], "dimension": it["dimension"], "model": model,
                "prompt_version": PROMPT_VERSION, "score": score, "reasoning": reasoning,
                **{k: res.get(k) for k in ("content", "finish_reason", "usage", "latency_s", "error")},
            }
            with out.open("a") as f:
                f.write(json.dumps(rec) + "\n")

    await tqdm.gather(*(one(it) for it in todo), desc=model, total=len(todo))
    print(f"[{model}] {stats}  ->  {out.relative_to(PROJECT_ROOT)}")


async def run(manifest: str, items: list[dict], specs: list[dict], concurrency: int, rpm: float,
              parallel_models: bool) -> None:
    client = OpenRouter()
    try:
        jobs = [_run_model(client, manifest, items, s, concurrency, rpm) for s in specs]
        if parallel_models:
            await asyncio.gather(*jobs)
        else:
            for j in jobs:
                await j
    finally:
        await client.close()
