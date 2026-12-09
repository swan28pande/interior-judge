"""Minimal async OpenRouter client with retries and per-model pacing."""

from __future__ import annotations

import asyncio
import base64
import datetime as dt
import io
import os
import time
from functools import lru_cache
from pathlib import Path

import httpx
from PIL import Image

API_URL = "https://openrouter.ai/api/v1/chat/completions"
MODELS_URL = "https://openrouter.ai/api/v1/models"


class DailyLimitError(RuntimeError):
    """The free-tier daily quota is exhausted. Retrying today is pointless."""


@lru_cache(maxsize=4096)
def encode_image(path: str, max_side: int = 1024) -> str:
    img = Image.open(path)
    img = img.convert("RGB")
    img.thumbnail((max_side, max_side))
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=90)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


class Pacer:
    """Keep calls to one model at least `interval` seconds apart."""

    def __init__(self, rpm: float):
        self.interval = 60.0 / rpm if rpm > 0 else 0.0
        self._next = 0.0
        self._lock = asyncio.Lock()

    async def wait(self) -> None:
        async with self._lock:
            now = time.monotonic()
            if self._next > now:
                await asyncio.sleep(self._next - now)
            self._next = max(now, self._next) + self.interval


class OpenRouter:
    def __init__(self, api_key: str | None = None, timeout: float = 180.0, max_retries: int = 6):
        key = api_key or os.environ.get("OPENROUTER_API_KEY")
        if not key:
            raise SystemExit("OPENROUTER_API_KEY is not set (copy .env.example to .env).")
        self.http = httpx.AsyncClient(
            timeout=timeout,
            headers={
                "Authorization": f"Bearer {key}",
                "X-Title": "interior-judge",
            },
        )
        self.max_retries = max_retries

    async def close(self) -> None:
        await self.http.aclose()

    async def judge(
        self,
        model: str,
        system: str,
        prompt: str,
        image_path: Path | list[tuple[str, Path]],
        *,
        max_tokens: int = 2048,
        temperature: float = 0.0,
        extra: dict | None = None,
        pacer: Pacer | None = None,
        max_retries: int | None = None,
    ) -> dict:
        """`image_path` is either one image, or a list of (label, path) pairs. For a list, each
        image is preceded by its label text, e.g. "Image A:"."""
        if isinstance(image_path, list):
            content = []
            for label, path in image_path:
                content.append({"type": "text", "text": f"{label}:"})
                content.append({"type": "image_url", "image_url": {"url": encode_image(str(path))}})
        else:
            content = [{"type": "image_url", "image_url": {"url": encode_image(str(image_path))}}]
        content.append({"type": "text", "text": prompt})
        body = {
            "model": model,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": content},
            ],
            **(extra or {}),
        }
        delay = 5.0
        last_err = None
        retries = max_retries or self.max_retries
        # Bookkeeping kept with every result: when it started, how many attempts it took and
        # why earlier attempts failed. `wall_s` includes pacing, retries and back-off.
        meta = {"started_at": _now(), "attempts": 0, "retry_errors": []}
        t_start = time.monotonic()

        def done(res: dict) -> dict:
            meta["finished_at"] = _now()
            meta["wall_s"] = time.monotonic() - t_start
            return {**res, **meta}

        for _attempt in range(retries):
            if pacer:
                await pacer.wait()
            if last_err:
                meta["retry_errors"].append(last_err)
            meta["attempts"] += 1
            t0 = time.monotonic()
            try:
                r = await self.http.post(API_URL, json=body)
            except httpx.HTTPError as e:
                last_err = f"{type(e).__name__}: {e}"
                await asyncio.sleep(delay)
                delay = min(delay * 2, 120)
                continue
            latency = time.monotonic() - t0
            if r.status_code == 429:
                text = r.text.lower()
                if "per-day" in text or "free-models-per-day" in text or "daily" in text:
                    raise DailyLimitError(r.text[:300])
                wait = float(r.headers.get("retry-after", delay))
                last_err = f"429: {r.text[:200]}"
                await asyncio.sleep(wait)
                delay = min(delay * 2, 120)
                continue
            if r.status_code >= 500 or r.status_code == 408:
                last_err = f"{r.status_code}: {r.text[:200]}"
                await asyncio.sleep(delay)
                delay = min(delay * 2, 120)
                continue
            data = r.json()
            if r.status_code != 200 or "error" in data:
                err = data.get("error", r.text[:300])
                code = err.get("code") if isinstance(err, dict) else None
                # Upstream provider hiccups often come back as JSON errors with 200/502 codes.
                if code in (429, 502, 503) or r.status_code in (502, 503):
                    last_err = str(err)[:300]
                    await asyncio.sleep(delay)
                    delay = min(delay * 2, 120)
                    continue
                return done({"error": str(err)[:500], "latency_s": latency,
                             "http_status": r.status_code, "raw_response": data})
            choice = data["choices"][0]
            msg = choice.get("message", {})
            return done({
                "content": msg.get("content"),
                "model_reasoning": msg.get("reasoning"),
                "finish_reason": choice.get("finish_reason"),
                "usage": data.get("usage"),
                "provider": data.get("provider"),
                "served_model": data.get("model"),
                "generation_id": data.get("id"),
                "http_status": r.status_code,
                "latency_s": latency,
                "raw_response": data,
            })
        return done({"error": f"gave up after {retries} attempts: {last_err}"})


def _now() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="milliseconds")


def list_models(free_only: bool = False, vision_only: bool = True) -> list[dict]:
    data = httpx.get(MODELS_URL, timeout=30).json()["data"]
    out = []
    for m in data:
        arch = m.get("architecture", {})
        if vision_only and "image" not in arch.get("input_modalities", []):
            continue
        if "text" not in arch.get("output_modalities", ["text"]):
            continue
        p = m.get("pricing", {})
        is_free = m["id"].endswith(":free") or (p.get("prompt") == "0" and p.get("completion") == "0")
        if free_only and not is_free:
            continue
        out.append({"id": m["id"], "free": is_free, "context": m.get("context_length"),
                    "prompt_usd_per_mtok": float(p.get("prompt") or 0) * 1e6,
                    "completion_usd_per_mtok": float(p.get("completion") or 0) * 1e6})
    return sorted(out, key=lambda x: x["id"])
