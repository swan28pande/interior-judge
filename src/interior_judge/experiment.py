"""Experiment folders: everything needed to reproduce and audit one experiment in one place.

experiments/<name>/
  README.md          question, setup, commands, results (written by hand)
  config.json        prompt version and full prompt texts, manifest hash, git commit
  manifest.jsonl     the exact items used
  runs.jsonl         one line per `judge run` invocation (time, command, git commit, stats, cost)
  raw/<model>.jsonl  one line per request: score, full reply, full API response, timing, retries
  logs/<model>.log   console output (written with `tee`)
  report/            report.md, metrics.csv, coverage.csv from `judge report --exp`
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import subprocess
import sys
from pathlib import Path

from . import PROJECT_ROOT
from .prompts import DIMENSIONS, PROMPTS, SYSTEM, scale_for

EXPERIMENTS_DIR = PROJECT_ROOT / "experiments"


def exp_dir(name: str) -> Path:
    return EXPERIMENTS_DIR / name


def now() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")


def git_state() -> dict:
    def git(*args: str) -> str:
        try:
            return subprocess.run(["git", *args], cwd=PROJECT_ROOT, capture_output=True,
                                  text=True, check=True).stdout.strip()
        except (OSError, subprocess.CalledProcessError):
            return ""
    return {"commit": git("rev-parse", "HEAD"), "dirty": bool(git("status", "--porcelain", "--untracked-files=no"))}


def _sha256(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


def prompt_version(name: str) -> str | None:
    """The prompt version an experiment folder was created with (None if it has no config)."""
    f = exp_dir(name) / "config.json"
    return json.loads(f.read_text()).get("prompt_version") if f.exists() else None


def init(name: str, manifest: str, items: list[dict], prompt: str = "score") -> Path:
    """Create the folder and freeze config.json and manifest.jsonl on the first run. Later runs
    must use the same prompt version and items, otherwise the experiment would mix setups."""
    d = exp_dir(name)
    for sub in ("raw", "logs", "report"):
        (d / sub).mkdir(parents=True, exist_ok=True)
    manifest_text = "".join(json.dumps(it) + "\n" for it in items)
    dims = sorted({it["dimension"] for it in items})
    version, build_prompt = PROMPTS[prompt]
    config = {
        "name": name,
        "created_at": now(),
        "manifest": manifest,
        "n_items": len(items),
        "manifest_sha256": _sha256(manifest_text),
        "prompt_version": version,
        "prompt": prompt,
        "system_prompt": SYSTEM,
        "scales": {dim: scale_for(dim) for dim in dims},
        "user_prompts": {dim: build_prompt(dim) for dim in dims},
        "dimension_definitions": {dim: DIMENSIONS[dim] for dim in dims},
        "image_encoding": "RGB JPEG q90, longest side <= 1024 px, base64 data URL",
        "git": git_state(),
    }
    cfg_path = d / "config.json"
    if cfg_path.exists():
        old = json.loads(cfg_path.read_text())
        for key in ("manifest_sha256", "prompt_version", "system_prompt", "user_prompts"):
            if old.get(key) != config[key]:
                raise SystemExit(f"Experiment {name!r} was created with a different {key}. "
                                 "Start a new experiment folder instead of mixing setups.")
    else:
        cfg_path.write_text(json.dumps(config, indent=2) + "\n")
        (d / "manifest.jsonl").write_text(manifest_text)
    return d


def log_run(name: str, entry: dict) -> None:
    entry = {"command": " ".join(["judge", *sys.argv[1:]]), "git": git_state(), **entry}
    with (exp_dir(name) / "runs.jsonl").open("a") as f:
        f.write(json.dumps(entry) + "\n")
