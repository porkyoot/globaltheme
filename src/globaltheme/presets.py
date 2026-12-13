"""Preset scheme loader and reference color constants for M3 Expressive palette generation."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

from materialyoucolor.scheme.scheme_content import SchemeContent
from materialyoucolor.scheme.scheme_expressive import SchemeExpressive
from materialyoucolor.scheme.scheme_fidelity import SchemeFidelity
from materialyoucolor.scheme.scheme_fruit_salad import SchemeFruitSalad
from materialyoucolor.scheme.scheme_monochrome import SchemeMonochrome
from materialyoucolor.scheme.scheme_neutral import SchemeNeutral
from materialyoucolor.scheme.scheme_rainbow import SchemeRainbow
from materialyoucolor.scheme.scheme_tonal_spot import SchemeTonalSpot
from materialyoucolor.scheme.scheme_vibrant import SchemeVibrant

CAELESTIA_SCHEMES_DIR = Path("/usr/lib/python3.14/site-packages/caelestia/data/schemes")


M3_VARIANTS: dict[str, Callable[..., object]] = {
    "expressive": SchemeExpressive,
    "tonalspot": SchemeTonalSpot,
    "vibrant": SchemeVibrant,
    "fidelity": SchemeFidelity,
    "content": SchemeContent,
    "neutral": SchemeNeutral,
    "monochrome": SchemeMonochrome,
    "rainbow": SchemeRainbow,
    "fruitsalad": SchemeFruitSalad,
}

LIGHT_GRUVBOX_HEX: list[str] = [
    "FDF9F3",
    "FF6188",
    "A9DC76",
    "FC9867",
    "FFD866",
    "F47FD4",
    "78DCE8",
    "333034",
    "121212",
    "FF6188",
    "A9DC76",
    "FC9867",
    "FFD866",
    "F47FD4",
    "78DCE8",
    "333034",
]

DARK_GRUVBOX_HEX: list[str] = [
    "282828",
    "CC241D",
    "98971A",
    "D79921",
    "458588",
    "B16286",
    "689D6A",
    "A89984",
    "928374",
    "FB4934",
    "B8BB26",
    "FABD2F",
    "83A598",
    "D3869B",
    "8EC07C",
    "EBDBB2",
]

LIGHT_CATPPUCCIN_HEX: list[str] = [
    "dc8a78",
    "dd7878",
    "ea76cb",
    "8839ef",
    "d20f39",
    "e64553",
    "fe640b",
    "df8e1d",
    "40a02b",
    "179299",
    "04a5e5",
    "209fb5",
    "1e66f5",
    "7287fd",
]

DARK_CATPPUCCIN_HEX: list[str] = [
    "f5e0dc",
    "f2cdcd",
    "f5c2e7",
    "cba6f7",
    "f38ba8",
    "eba0ac",
    "fab387",
    "f9e2af",
    "a6e3a1",
    "94e2d5",
    "89dceb",
    "74c7ec",
    "89b4fa",
    "b4befe",
]

NAMED_ACCENTS: list[str] = [
    "rosewater",
    "flamingo",
    "pink",
    "mauve",
    "red",
    "maroon",
    "peach",
    "yellow",
    "green",
    "teal",
    "sky",
    "sapphire",
    "blue",
    "lavender",
]

KCOLOURS_HEX: list[tuple[str, str]] = [
    ("klink", "2980b9"),
    ("kvisited", "9b59b6"),
    ("knegative", "da4453"),
    ("kneutral", "f67400"),
    ("kpositive", "27ae60"),
]

LIGHT_SUCCESS_HEX: dict[str, str] = {
    "success": "4f6354",
    "onSuccess": "ffffff",
    "successContainer": "d1e8d5",
    "onSuccessContainer": "0c1f13",
}

DARK_SUCCESS_HEX: dict[str, str] = {
    "success": "b5ccba",
    "onSuccess": "213528",
    "successContainer": "374b3e",
    "onSuccessContainer": "d1e9d6",
}


def _parse_preset_line(raw_line: str) -> tuple[str, str] | None:
    parts = raw_line.split("#", 1)[0].split()
    return (parts[0], parts[1].lstrip("#").lower()) if len(parts) == 2 else None


def read_preset_file(path: Path) -> dict[str, str]:
    """Read a Caelestia-compatible space-separated scheme .txt file."""
    colours: dict[str, str] = {}
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        item = _parse_preset_line(raw_line)
        if item:
            colours[item[0]] = item[1]
    return colours


def list_presets(schemes_dir: Path = CAELESTIA_SCHEMES_DIR) -> dict[str, dict[str, list[str]]]:
    """Return available presets -> flavours -> modes."""
    presets: dict[str, dict[str, list[str]]] = {}
    if not schemes_dir.is_dir():
        return presets
    for txt_file in sorted(schemes_dir.glob("*/*/*.txt")):
        scheme_name = txt_file.parents[1].name
        flavour_name = txt_file.parent.name
        presets.setdefault(scheme_name, {}).setdefault(flavour_name, []).append(txt_file.stem)
    return presets
