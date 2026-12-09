"""Query judge models over a manifest. Each model writes one JSONL file. A run is
resumable: items already answered successfully for the same prompt version are skipped,
and failed items are retried on the next run."""

from __future__ import annotations

import asyncio
import hashlib
import json
import random
from pathlib import Path

import yaml
from tqdm.asyncio import tqdm

from . import CONFIG_DIR, PROJECT_ROOT, RESULTS_DIR
from . import experiment
from .client import DailyLimitError, OpenRouter, Pacer
from .prompts import PROMPT_VERSION, PROMPTS, SYSTEM, parse_response


def load_models(preset: str | None, models: list[str] | None) -> list[dict]:
    if models:
        return [{"id": m} for m in models]
    cfg = yaml.safe_load((CONFIG_DIR / "models.yaml").read_text())
    if preset not in cfg:
        raise SystemExit(f"Unknown preset {preset!r}; choose from {list(cfg)}")
    return cfg[preset]


def model_slug(model_id: str) -> str:
    return model_id.replace("/", "__").replace(":", "_")


def raw_path(manifest: str, model_id: str, exp: str | None = None) -> Path:
    if exp:
        return experiment.exp_dir(exp) / "raw" / (model_slug(model_id) + ".jsonl")
    return RESULTS_DIR / "raw" / manifest / (model_slug(model_id) + ".jsonl")


def _file_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _done_ids(path: Path, version: str = PROMPT_VERSION) -> set[str]:
    if not path.exists():
        return set()
    done = set()
    for line in path.read_text().splitlines():
        r = json.loads(line)
        if r.get("prompt_version") == version and r.get("score") is not None:
            done.add(r["item_id"])
    return done


def _observations(text: str | None) -> list | None:
    """The evidence-first prompt's `observations` list, if the reply has one."""
    import re
    for m in re.finditer(r"\{.*\}", text or "", re.S):
        try:
            obj = json.loads(m.group(0))
        except json.JSONDecodeError:
            continue
        if isinstance(obj, dict) and isinstance(obj.get("observations"), list):
            return obj["observations"]
    return None


async def _run_model(client: OpenRouter, manifest: str, items: list[dict], spec: dict,
                     concurrency: int, rpm: float, exp: str | None = None, prompt: str = "score") -> None:
    model = spec["id"]
    version, build_prompt = PROMPTS[prompt]
    out = raw_path(manifest, model, exp)
    out.parent.mkdir(parents=True, exist_ok=True)
    done = _done_ids(out, version)
    todo = [it for it in items if it["item_id"] not in done]
    # Fixed shuffle: if the quota stops a run early, the partial results still cover every dimension and score level.
    random.Random(0).shuffle(todo)
    if not todo:
        print(f"[{model}] all {len(items)} items done")
        return
    started = experiment.now()
    is_free = model.endswith(":free")
    pacer = Pacer(spec.get("rpm", rpm if is_free else 0))
    sem = asyncio.Semaphore(spec.get("concurrency", 1 if is_free else concurrency))
    stop = asyncio.Event()
    stats = {"ok": 0, "unparsed": 0, "error": 0}
    cost = [0.0]

    async def one(it: dict) -> None:
        if stop.is_set():
            return
        async with sem:
            if stop.is_set():
                return
            params = {"max_tokens": spec.get("max_tokens", 2048),
                      "temperature": spec.get("temperature", 0.0), "extra": spec.get("extra")}
            try:
                res = await client.judge(
                    model, SYSTEM, build_prompt(it["dimension"]), PROJECT_ROOT / it["image_path"],
                    **params, pacer=pacer,
                    # Free-tier retries still burn the daily quota, so give up sooner.
                    max_retries=spec.get("max_retries", 3 if is_free else None),
                )
            except DailyLimitError as e:
                if not stop.is_set():
                    tqdm.write(f"[{model}] daily free quota exhausted; stopping. Re-run later to resume. ({e})")
                stop.set()
                return
            score, reasoning = parse_response(res.get("content"))
            observations = _observations(res.get("content")) if prompt == "evidence" else None
            if score is None and res.get("model_reasoning") and not res.get("content"):
                score, reasoning = parse_response(res["model_reasoning"])
            stats["error" if "error" in res else ("ok" if score is not None else "unparsed")] += 1
            rec = {
                "item_id": it["item_id"], "dimension": it["dimension"], "model": model,
                "prompt_version": version, "prompt": prompt, "score": score, "reasoning": reasoning,
                **{k: res.get(k) for k in ("content", "finish_reason", "usage", "latency_s", "error")},
            }
            if observations is not None:
                rec["observations"] = observations
            if exp:  # Experiment folders keep everything needed to audit the call.
                img = PROJECT_ROOT / it["image_path"]
                rec.update({
                    "human_mos": it.get("human_mos"), "human_scores": it.get("human_scores"),
                    "image_path": it["image_path"], "image_sha256": _file_sha256(img),
                    "request_params": params, "cost_usd": (res.get("usage") or {}).get("cost"),
                    **{k: res.get(k) for k in (
                        "model_reasoning", "provider", "served_model", "generation_id", "http_status",
                        "started_at", "finished_at", "wall_s", "attempts", "retry_errors", "raw_response")},
                })
            cost[0] += (res.get("usage") or {}).get("cost") or 0
            with out.open("a") as f:
                f.write(json.dumps(rec) + "\n")

    await tqdm.gather(*(one(it) for it in todo), desc=model, total=len(todo))
    print(f"[{model}] {stats}  ->  {out.relative_to(PROJECT_ROOT)}")
    if exp:
        recs = [json.loads(l) for l in out.read_text().splitlines()]
        answered = len({r["item_id"] for r in recs if r.get("score") is not None})
        experiment.log_run(exp, {
            "model": model, "prompt": prompt, "prompt_version": version, "started_at": started, "finished_at": experiment.now(),
            "request_params": {"max_tokens": spec.get("max_tokens", 2048),
                               "temperature": spec.get("temperature", 0.0), "extra": spec.get("extra")},
            "attempted": len(todo), **stats, "answered_total": answered, "n_items": len(items),
            "stopped_by_daily_quota": stop.is_set(),
            "cost_usd_this_run": round(cost[0], 6),
            "cost_usd_total": round(sum((r.get("cost_usd") or 0) for r in recs), 6),
        })


async def run(manifest: str, items: list[dict], specs: list[dict], concurrency: int, rpm: float,
              parallel_models: bool, exp: str | None = None, prompt: str = "score") -> None:
    client = OpenRouter()
    try:
        jobs = [_run_model(client, manifest, items, s, concurrency, rpm, exp, prompt) for s in specs]
        if parallel_models:
            await asyncio.gather(*jobs)
        else:
            for j in jobs:
                await j
    finally:
        await client.close()
