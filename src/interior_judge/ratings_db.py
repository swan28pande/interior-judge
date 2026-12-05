"""Export the real-photo human ratings from the Supabase rating app.

Reads `images` and `ratings` over the Supabase REST API with SUPABASE_KEY from .env.
Never reads `profiles`: rater names and emails stay in Supabase. Rater ids are replaced by
r01, r02, ... in order of each rater's first rating, so ids stay stable as new raters join.

Output (data/real_interiors/ratings/):
  ratings_long.csv  one row per (image, rater, item), `prepare-custom` format plus extra columns
  snapshot.json     when the export was made and what it contains
"""

from __future__ import annotations

import datetime as dt
import json
import os
from pathlib import Path

import httpx
import pandas as pd

from . import DATA_DIR

SUPABASE_URL = os.environ.get("SUPABASE_URL", "https://ponzbzlmeooonviqsjpr.supabase.co")
REAL_DIR = DATA_DIR / "real_interiors"
RATINGS_DIR = REAL_DIR / "ratings"

# Supabase column -> dimension name used by manifests and prompts.py.
ITEMS = {
    "overall_design": "overall",
    "color_combination": "color_combination",
    "layout_function": "layout_function",
    "photo_quality": "photo_quality",
}


def _get(table: str, select: str) -> pd.DataFrame:
    key = os.environ.get("SUPABASE_KEY", "").strip()
    if not key:
        raise SystemExit("SUPABASE_KEY is not set in .env")
    headers = {"apikey": key, "Authorization": f"Bearer {key}"}
    rows, start = [], 0
    while True:
        r = httpx.get(f"{SUPABASE_URL}/rest/v1/{table}", params={"select": select, "order": "id"},
                      headers={**headers, "Range": f"{start}-{start + 999}"}, timeout=30)
        r.raise_for_status()
        batch = r.json()
        rows += batch
        if len(batch) < 1000:
            return pd.DataFrame(rows)
        start += 1000


def export_ratings() -> Path:
    ratings = _get("ratings", "id,image_id,user_id,created_at,updated_at,duration_ms," + ",".join(ITEMS))
    images = _get("images", "id,filename,active,metadata")
    df = ratings.merge(images.rename(columns={"id": "image_id"}), on="image_id", how="left")
    missing = df["filename"].isna().sum()
    if missing:
        raise SystemExit(f"{missing} ratings point to images that no longer exist")
    not_local = sorted(set(df["filename"]) - {p.name for p in (REAL_DIR / "images").glob("*")})
    if not_local:
        raise SystemExit(f"Rated images missing from data/real_interiors/images: {not_local[:5]}")

    first = df.groupby("user_id")["created_at"].min().sort_values()
    rater = {u: f"r{i + 1:02d}" for i, u in enumerate(first.index)}
    df["rater_id"] = df["user_id"].map(rater)
    df["room_type"] = df["metadata"].map(lambda m: (m or {}).get("room_type"))

    long = df.melt(
        id_vars=["filename", "rater_id", "room_type", "created_at", "duration_ms"],
        value_vars=list(ITEMS), var_name="item", value_name="score",
    )
    long["dimension"] = long["item"].map(ITEMS)
    long["image_path"] = "images/" + long["filename"]
    long = long[["image_path", "rater_id", "score", "dimension", "room_type", "created_at", "duration_ms"]]
    long = long.sort_values(["image_path", "dimension", "rater_id"]).reset_index(drop=True)

    RATINGS_DIR.mkdir(parents=True, exist_ok=True)
    out = RATINGS_DIR / "ratings_long.csv"
    long.to_csv(out, index=False)
    snapshot = {
        "exported_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "source": f"{SUPABASE_URL} tables ratings + images (profiles not read)",
        "n_ratings": len(ratings), "n_images": int(df["filename"].nunique()),
        "n_raters": len(rater), "items": ITEMS,
        "first_rating": ratings["created_at"].min(), "last_rating": ratings["created_at"].max(),
        "rater_ids": "r01.. in order of first rating; the Supabase user ids are not stored",
    }
    (RATINGS_DIR / "snapshot.json").write_text(json.dumps(snapshot, indent=2) + "\n")
    return out
