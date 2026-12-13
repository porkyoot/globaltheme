"""HCT color-space transformations and wallpaper seed extraction."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import NamedTuple

from materialyoucolor.blend import Blend
from materialyoucolor.hct import Hct
from materialyoucolor.quantize import QuantizeCelebi
from materialyoucolor.score.score import Score
from materialyoucolor.utils.color_utils import argb_from_rgb
from materialyoucolor.utils.math_utils import (
    difference_degrees,
    rotation_direction,
    sanitize_degrees_double,
)
from PIL import Image

logger = logging.getLogger(__name__)


class _RgbPixel(NamedTuple):
    """Named RGB pixel channel triplet."""

    r: int
    g: int
    b: int


def hex_to_hct(hex_str: str) -> Hct:
    clean = hex_str.strip().lstrip("#")
    if len(clean) != 6:
        clean = clean[:6].ljust(6, "0")
    return Hct.from_int(int(f"0xFF{clean}", 16))


def hct_to_hex(hct: Hct) -> str:
    return f"{int(hct.to_int()) & 0xFFFFFF:06x}"


def lighten_hct(colour: Hct, amount: float) -> Hct:
    diff = (100.0 - colour.tone) * amount
    return Hct.from_hct(colour.hue, colour.chroma + diff / 5.0, colour.tone + diff)


def darken_hct(colour: Hct, amount: float) -> Hct:
    diff = colour.tone * amount
    return Hct.from_hct(colour.hue, colour.chroma - diff / 5.0, colour.tone - diff)


def grayscale_hct(colour: Hct, is_light: bool) -> Hct:
    c = darken_hct(colour, 0.35) if is_light else lighten_hct(colour, 0.65)
    c.chroma = 0
    return c


def mix_hct(a: Hct, b: Hct, weight: float) -> Hct:
    return Hct.from_int(Blend.cam16_ucs(a.to_int(), b.to_int(), weight))


def harmonize_hct(from_hct: Hct, to_hct: Hct, tone_boost: float) -> Hct:
    diff_deg = difference_degrees(from_hct.hue, to_hct.hue)
    rot_deg = min(diff_deg * 0.8, 100.0)
    out_hue = sanitize_degrees_double(from_hct.hue + rot_deg * rotation_direction(from_hct.hue, to_hct.hue))
    return Hct.from_hct(out_hue, from_hct.chroma, from_hct.tone * (1.0 + tone_boost))


def extract_seed_from_image(image_path: Path) -> tuple[Hct, str]:
    """Extract dominant seed Hct and recommended mode ('dark' | 'light') from an image."""
    try:
        with Image.open(image_path) as img:
            thumb = img.convert("RGB")
            thumb.thumbnail((128, 128), Image.Resampling.NEAREST)
            raw = thumb.tobytes()
            pixels = [_RgbPixel(raw[idx], raw[idx + 1], raw[idx + 2]) for idx in range(0, len(raw) - 2, 3)]
            scored = Score.score(QuantizeCelebi(pixels, 128))
            seed_argb = scored[0] if scored else 0xFFC2C1FF
            one_px = thumb.copy()
            one_px.thumbnail((1, 1), Image.Resampling.LANCZOS)
            avg_b = one_px.tobytes()
            avg_hct = Hct.from_int(argb_from_rgb(avg_b[0], avg_b[1], avg_b[2]))
            return Hct.from_int(seed_argb), ("light" if avg_hct.tone > 60 else "dark")
    except OSError as exc:
        logger.debug("Failed to extract wallpaper seed from %s: %s", image_path, exc)
        return hex_to_hct("c2c1ff"), "dark"
