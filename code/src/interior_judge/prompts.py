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
}

# Real-photo rubric: the exact wording the human raters saw in the rating app (title, question,
# and the labels under 1 and 5). Keep these identical to the app; CLAUDE.md requires one wording
# for raters, frontier judges and RoomRank.
REAL_RUBRIC = {
    "overall": ("Overall design", "How good is the room’s design as a whole?", "Very poor", "Excellent"),
    "color_combination": ("Color combination", "Do the colors and materials work well together?",
                          "Clashing", "Harmonious"),
    "layout_function": ("Layout and function", "Is the furniture well placed and the space practical to use?",
                        "Awkward", "Well planned"),
    "photo_quality": ("Photo quality", "Is the photo itself sharp, well lit and well framed?",
                      "Very poor", "Excellent"),
}
for _dim, (_title, _question, _lo, _hi) in REAL_RUBRIC.items():
    DIMENSIONS[_dim] = f"{_title}: {_question}"

SCALE = (
    "Scale:\n"
    "1 = bad (severe problems)\n"
    "2 = poor (clear problems)\n"
    "3 = fair (acceptable, noticeable flaws)\n"
    "4 = good (minor flaws only)\n"
    "5 = excellent (no meaningful flaws)"
)


def scale_for(dimension: str) -> str:
    """SA-BENCH dimensions use the 5-level SCALE; real-photo items use the app's end labels."""
    if dimension in REAL_RUBRIC:
        _, _, lo, hi = REAL_RUBRIC[dimension]
        return f"Scale: 1 to 5, where 1 = {lo} and 5 = {hi}."
    return SCALE


def build_prompt(dimension: str) -> str:
    return (
        f"Rate this interior image on ONE dimension.\n\n{DIMENSIONS[dimension]}\n\n{scale_for(dimension)}\n\n"
        "Look carefully at the image first. Then reply with ONLY a JSON object, no markdown:\n"
        '{"reasoning": "<one or two sentences>", "score": <integer 1-5>}'
    )


EVIDENCE_PROMPT_VERSION = "evidence-v1"

# What to look for first, per item, for the evidence-first prompt (A1). Concrete observations only.
EVIDENCE_HINTS = {
    "distortion": "straight lines, furniture and object shapes, structural alignment, materials and textures",
    "harmony": "the styles present, the colour palette, materials, and anything that clashes",
    "layout": "furniture placement, walkways and circulation, focal points, proportion and scale",
    "lighting": "light sources, shadows and reflections, their consistency, and the mood they create",
    "overall": "style, colours and materials, furniture placement, and how the room works as a whole",
    "color_combination": "the main colours and materials and how they work together",
    "layout_function": "furniture placement, walkways, and how practical the space is to use",
    "photo_quality": "sharpness, exposure, framing, and any noise or distortion in the photo",
}


def build_evidence_prompt(dimension: str) -> str:
    """Evidence-first variant of build_prompt: same rubric and scale, but the model lists concrete
    observations about this one dimension before it scores (A1). parse_response reads `score`."""
    return (
        f"Rate this interior image on ONE dimension.\n\n{DIMENSIONS[dimension]}\n\n{scale_for(dimension)}\n\n"
        f"First list three concrete observations about this dimension only (look at: {EVIDENCE_HINTS[dimension]}). "
        "Then give your reasoning and the score. Reply with ONLY a JSON object, no markdown:\n"
        '{"observations": ["<observation>", "<observation>", "<observation>"], '
        '"reasoning": "<one or two sentences>", "score": <integer 1-5>}'
    )


PROMPTS = {"score": (PROMPT_VERSION, build_prompt), "evidence": (EVIDENCE_PROMPT_VERSION, build_evidence_prompt)}


def build_score_only_prompt(dimension: str) -> str:
    """Same rubric and scale as build_prompt, but the answer is one digit. Used for score-SFT
    training and evaluation, where the target is a single token and the expected score can be
    read from the probabilities of the tokens "1".."5"."""
    return (
        f"Rate this interior image on ONE dimension.\n\n{DIMENSIONS[dimension]}\n\n{scale_for(dimension)}\n\n"
        "Reply with only the score: a single digit from 1 to 5."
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
    if re.fullmatch(r"\s*[1-5]\s*", text):  # score-only answer
        return float(text.strip()), None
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
