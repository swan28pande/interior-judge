"""Photo twins: the same room with only the photograph changed.

A twin keeps the interior design fixed and changes exposure, sharpness, noise, compression,
colour cast or framing. A judge that scores design should give a room and its twins the same
design score; its photo-quality score should move in the expected direction. Twins also give
RoomRank its twin-invariance training pairs.

Every twin is made from the same `identity` image (the original re-encoded the same way), so the
transform is the only difference. Transforms are deterministic: the seed comes from the file name.

`amateurize` and `enhance` target the source confound in our real set (Unsplash photos are
professional and rated ~0.8 higher than Open Images snapshots): they make any photo look like a
phone snapshot or like a professionally edited one.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageEnhance, ImageFilter, ImageOps
from scipy import ndimage

JPEG_QUALITY = 95  # every twin except `jpeg` is saved like this, the same as `identity`


def _seed(name: str, variant: str) -> int:
    return int(hashlib.sha256(f"{name}|{variant}".encode()).hexdigest()[:8], 16)


def _to_f(img: Image.Image) -> np.ndarray:
    return np.asarray(img, dtype=np.float32) / 255.0


def _to_img(a: np.ndarray) -> Image.Image:
    return Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8))


def exposure(img: Image.Image, ev: float) -> Image.Image:
    """Scale linear light by 2**ev (sRGB approximated with gamma 2.2); highlights clip."""
    lin = _to_f(img) ** 2.2 * (2.0 ** ev)
    return _to_img(lin ** (1 / 2.2))


def white_balance(img: Image.Image, r: float, b: float) -> Image.Image:
    lin = _to_f(img) ** 2.2
    lin[..., 0] *= r
    lin[..., 2] *= b
    return _to_img(lin ** (1 / 2.2))


def noise(img: Image.Image, sigma: float, seed: int) -> Image.Image:
    """Sensor-like noise: luminance noise plus weaker colour noise, sigma on the 0-255 scale."""
    rng = np.random.default_rng(seed)
    a = _to_f(img)
    h, w, _ = a.shape
    lum = rng.normal(0, sigma / 255, (h, w, 1))
    chroma = rng.normal(0, sigma / 255 * 0.4, (h, w, 3))
    return _to_img(a + lum + chroma)


def lowres(img: Image.Image, factor: float) -> Image.Image:
    w, h = img.size
    small = img.resize((max(1, int(w / factor)), max(1, int(h / factor))), Image.BILINEAR)
    return small.resize((w, h), Image.BICUBIC)


def tilt(img: Image.Image, degrees: float) -> Image.Image:
    """Rotate, then crop to the largest centred rectangle without empty corners and resize back."""
    w, h = img.size
    rot = img.rotate(degrees, resample=Image.BICUBIC, expand=False)
    t = abs(np.radians(degrees))
    # Largest axis-aligned rectangle with the same aspect ratio inside the rotated frame.
    s = 1 / (np.cos(t) + max(w / h, h / w) * np.sin(t))
    cw, ch = int(w * s), int(h * s)
    left, top = (w - cw) // 2, (h - ch) // 2
    return rot.crop((left, top, left + cw, top + ch)).resize((w, h), Image.BICUBIC)


def crop(img: Image.Image, keep: float, seed: int) -> Image.Image:
    """Crop to `keep` of each side at a random but mild offset, then resize back."""
    rng = np.random.default_rng(seed)
    w, h = img.size
    cw, ch = int(w * keep), int(h * keep)
    left = int(rng.uniform(0.25, 0.75) * (w - cw))
    top = int(rng.uniform(0.25, 0.75) * (h - ch))
    return img.crop((left, top, left + cw, top + ch)).resize((w, h), Image.BICUBIC)


def enhance(img: Image.Image) -> Image.Image:
    """'Professional edit': grey-world white balance, exposure normalised to mid-grey,
    1% auto-contrast, a little saturation, unsharp mask."""
    lin = _to_f(img) ** 2.2
    means = lin.reshape(-1, 3).mean(0) + 1e-6
    lin *= means.mean() / means                      # grey world
    lum = (lin @ np.array([0.2126, 0.7152, 0.0722])).mean()
    lin *= 0.18 / max(lum, 1e-4)                     # mid-grey exposure
    out = _to_img(np.clip(lin, 0, 1) ** (1 / 2.2))
    out = ImageOps.autocontrast(out, cutoff=1)
    out = ImageEnhance.Color(out).enhance(1.15)
    return out.filter(ImageFilter.UnsharpMask(radius=2, percent=80, threshold=2))


def amateurize(img: Image.Image, seed: int) -> Image.Image:
    """'Phone snapshot': slight tilt, underexposed, warm tungsten cast, soft, noisy, compressed."""
    out = tilt(img, 2.5)
    out = exposure(out, -0.8)
    out = white_balance(out, 1.12, 0.82)
    out = lowres(out, 2.0)
    out = noise(out, 8, seed)
    return out


# name -> (function of (img, seed), expected change in photo quality)
VARIANTS = {
    "identity":      (lambda im, s: im,                              "none"),
    "exposure_down": (lambda im, s: exposure(im, -1.5),              "down"),
    "exposure_up":   (lambda im, s: exposure(im, +1.0),              "down"),
    "blur":          (lambda im, s: im.filter(ImageFilter.GaussianBlur(3)), "down"),
    "noise":         (lambda im, s: noise(im, 18, s),                "down"),
    "jpeg":          (None,                                          "down"),  # saved at quality 8
    "lowres":        (lambda im, s: lowres(im, 4.0),                 "down"),
    "wb_warm":       (lambda im, s: white_balance(im, 1.25, 0.70),   "down"),
    "wb_cool":       (lambda im, s: white_balance(im, 0.75, 1.30),   "down"),
    "tilt":          (lambda im, s: tilt(im, 5.0),                   "down"),
    "crop":          (lambda im, s: crop(im, 0.85, s),               "small"),
    "amateurize":    (lambda im, s: amateurize(im, s),               "down"),
    "enhance":       (lambda im, s: enhance(im),                     "up"),
}


def make_twin(src: Path, variant: str) -> Image.Image:
    img = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
    fn, _ = VARIANTS[variant]
    return img if fn is None else fn(img, _seed(src.name, variant))


def photo_stats(img: Image.Image) -> dict:
    """Simple, model-free photo measurements, to check each transform did what it should."""
    a = _to_f(img)
    lum = a @ np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)
    lap = ndimage.laplace(lum)
    return {
        "brightness": float(lum.mean()),
        "contrast": float(lum.std()),
        "sharpness": float(lap.var() * 1e3),               # variance of the Laplacian
        "clipped": float(((lum < 0.02) | (lum > 0.98)).mean()),
        "warmth": float(a[..., 0].mean() - a[..., 2].mean()),  # R minus B
        "colourfulness": float(np.hypot((a[..., 0] - a[..., 1]).std(), (0.5 * (a[..., 0] + a[..., 1]) - a[..., 2]).std())),
    }


def make_twins(images: list[Path], out_dir: Path, test_names: set[str]) -> list[dict]:
    """Write out_dir/<variant>/<file name> for every image and variant; return index rows."""
    rows = []
    for src in images:
        for variant, (_, expected) in VARIANTS.items():
            dst = out_dir / variant / src.name
            dst.parent.mkdir(parents=True, exist_ok=True)
            img = make_twin(src, variant)
            img.save(dst, format="JPEG", quality=8 if variant == "jpeg" else JPEG_QUALITY)
            rows.append({
                "twin_path": str(dst), "source_image": src.name, "variant": variant,
                "expected_photo_quality": expected,
                "split": "test" if src.name in test_names else "train",
                **photo_stats(Image.open(dst).convert("RGB")),
            })
    (out_dir / "index.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    return rows
