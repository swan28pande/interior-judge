"""Judge prompts. Bump PROMPT_VERSION whenever the wording changes. Results are cached per
version, so old and new prompts never mix."""

from __future__ import annotations

import json
import re

PROMPT_VERSION = "v1"

SYSTEM = (
    "You are an experienced interior designer and architectural photographer acting as an "
    "expert judge. You rate interior images strictly and consistently, using the full 1-5 "
    "scale. Your score must reflect only the dimension you are asked about."
)

# Definitions follow the SA-BENCH annotation protocol (Gao et al., CVPRW 2026).
DIMENSIONS = {
    "distortion": (
        "Spatial distortion: geometric distortion, warped or bent straight lines, deformed "
        "furniture or objects, misaligned structural elements, impossible geometry, and "
        "unrealistic materials or textures. A high score means the space is geometrically "
        "plausible and physically realistic."
    ),
    "harmony": (
        "Harmony: stylistic consistency, color coordination, and overall visual cohesion. Judge "
        "whether the elements combine into a balanced, visually pleasant composition without "
        "clashes or imbalances in style and color."
    ),
    "layout": (
        "Layout: spatial arrangement, balance, and the positional relationships of key elements "
        "(furniture placement, circulation, focal points, proportion and scale). A high score "
        "means the arrangement is functional, balanced and sensible for the room's purpose."
    ),
    "lighting": (
        "Lighting: illumination quality, realism of shadows and reflections, consistency of "
        "light sources, and the atmosphere the lighting creates."
    ),
    "overall": (
        "Overall interior design quality: how good the design itself is, considering layout, "
        "harmony of style and color, materials, lighting and how pleasant the space would be "
        "to live in. Judge the design, not the photo quality."
    ),
}

SCALE = (
    "Scale:\n"
    "1 = bad (severe problems)\n"
    "2 = poor (clear problems)\n"
    "3 = fair (acceptable, noticeable flaws)\n"
    "4 = good (minor flaws only)\n"
    "5 = excellent (no meaningful flaws)"
)


def build_prompt(dimension: str) -> str:
    return (
        f"Rate this interior image on ONE dimension.\n\n{DIMENSIONS[dimension]}\n\n{SCALE}\n\n"
        "Look carefully at the image first. Then reply with ONLY a JSON object, no markdown:\n"
        '{"reasoning": "<one or two sentences>", "score": <integer 1-5>}'
    )


_SCORE_PATTERNS = [
    re.compile(r'"score"\s*:\s*"?([1-5](?:\.\d+)?)'),
    re.compile(r"\bscore\b[^0-9]{0,15}([1-5](?:\.\d+)?)\s*(?:/\s*5)?", re.I),
    re.compile(r"\b([1-5])\s*/\s*5\b"),
]


def parse_response(text: str | None) -> tuple[float | None, str | None]:
    """Return (score, reasoning). The score is None when no score can be found."""
    if not text:
        return None, None
    for m in re.finditer(r"\{.*?\}", text, re.S):
        try:
            obj = json.loads(m.group(0))
        except json.JSONDecodeError:
            continue
        if isinstance(obj, dict) and "score" in obj:
            try:
                s = float(obj["score"])
            except (TypeError, ValueError):
                continue
            if 1 <= s <= 5:
                return s, obj.get("reasoning")
    for pat in _SCORE_PATTERNS:
        matches = pat.findall(text)
        if matches:
            return float(matches[-1]), None
    return None, None
