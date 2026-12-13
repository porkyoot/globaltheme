"""Material Design 3 Expressive Color Palette Engine."""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path

from materialyoucolor.dynamiccolor.material_dynamic_colors import MaterialDynamicColors
from materialyoucolor.hct import Hct
from materialyoucolor.scheme.scheme_expressive import SchemeExpressive

from globaltheme.color_math import (
    darken_hct,
    extract_seed_from_image,
    grayscale_hct,
    harmonize_hct,
    hct_to_hex,
    hex_to_hct,
    lighten_hct,
    mix_hct,
)
from globaltheme.presets import (
    CAELESTIA_SCHEMES_DIR,
    DARK_CATPPUCCIN_HEX,
    DARK_GRUVBOX_HEX,
    DARK_SUCCESS_HEX,
    KCOLOURS_HEX,
    LIGHT_CATPPUCCIN_HEX,
    LIGHT_GRUVBOX_HEX,
    LIGHT_SUCCESS_HEX,
    M3_VARIANTS,
    NAMED_ACCENTS,
    list_presets,
    read_preset_file,
)
from globaltheme.tokens import DesignSystemTokens

__all__ = [
    "CAELESTIA_SCHEMES_DIR",
    "M3_VARIANTS",
    "PaletteOptions",
    "extract_seed_from_image",
    "generate_m3_palette",
    "hct_to_hex",
    "hex_to_hct",
    "list_presets",
    "populate_tokens_palette",
    "read_preset_file",
    "resolve_palette_for_mode",
]


class _AccentStyle(StrEnum):
    HARMONIZE = "harmonize"
    MONO_DARK = "mono_dark"
    MONO_LIGHT = "mono_light"


@dataclass(frozen=True)
class PaletteOptions:
    """Options controlling Material Design 3 palette generation."""

    mode: str = "dark"
    variant: str = "expressive"
    flavour: str = "default"
    contrast_level: float = 0.0


def _extract_dynamic_colors(dyn_scheme: object) -> dict[str, Hct]:
    colours_hct: dict[str, Hct] = {}
    for col in MaterialDynamicColors().all_colors:
        colours_hct[col.name] = col.get_hct(dyn_scheme)
    if "primaryPaletteKeyColor" in colours_hct:
        for role in ["primary", "secondary", "tertiary", "neutral"]:
            colours_hct[f"{role}_paletteKeyColor"] = colours_hct[f"{role}PaletteKeyColor"]
        colours_hct["neutral_variant_paletteKeyColor"] = colours_hct["neutralVariantPaletteKeyColor"]
    return colours_hct


def _transform_color(hct: Hct, target: Hct, boost: float, style: _AccentStyle) -> Hct:
    if style == _AccentStyle.HARMONIZE:
        return harmonize_hct(hct, target, boost)
    return grayscale_hct(hct, is_light=(style == _AccentStyle.MONO_LIGHT))


def _resolve_accent_style(variant: str, is_light: bool) -> _AccentStyle:
    if variant != "monochrome":
        return _AccentStyle.HARMONIZE
    return _AccentStyle.MONO_LIGHT if is_light else _AccentStyle.MONO_DARK


def _populate_term_and_named_accents(
    colours_hct: dict[str, Hct], primary_key: Hct, is_light: bool, style: _AccentStyle
) -> None:
    sign = -1.0 if is_light else 1.0
    base_terms = LIGHT_GRUVBOX_HEX if is_light else DARK_GRUVBOX_HEX
    for i, hx in enumerate(base_terms):
        boost = (0.35 if i < 8 else 0.2) * sign
        colours_hct[f"term{i}"] = _transform_color(hex_to_hct(hx), primary_key, boost, style)

    base_accents = LIGHT_CATPPUCCIN_HEX if is_light else DARK_CATPPUCCIN_HEX
    accent_boost = -0.2 if is_light else 0.05
    for name, hx in zip(NAMED_ACCENTS, base_accents, strict=True):
        colours_hct[name] = _transform_color(hex_to_hct(hx), primary_key, accent_boost, style)


def _populate_harmonized_accents(
    colours_hct: dict[str, Hct], primary_key: Hct, is_light: bool, variant: str
) -> None:
    style = _resolve_accent_style(variant, is_light)
    _populate_term_and_named_accents(colours_hct, primary_key, is_light, style)
    for kname, khx in KCOLOURS_HEX:
        khct = hex_to_hct(khx)
        colours_hct[kname] = _transform_color(khct, colours_hct["primary"], 0.1, style)
        colours_hct[f"{kname}Selection"] = _transform_color(khct, colours_hct["onPrimaryFixedVariant"], 0.1, style)


def _populate_surface_aliases(colours_hct: dict[str, Hct], is_light: bool, flavour: str) -> None:
    colours_hct["text"] = colours_hct["onBackground"]
    colours_hct["subtext1"] = colours_hct["onSurfaceVariant"]
    colours_hct["subtext0"] = colours_hct["outline"]
    for name, weight in [
        ("overlay2", 0.86),
        ("overlay1", 0.71),
        ("overlay0", 0.57),
        ("surface2", 0.43),
        ("surface1", 0.29),
        ("surface0", 0.14),
    ]:
        colours_hct[name] = mix_hct(colours_hct["surface"], colours_hct["outline"], weight)
    colours_hct["base"] = colours_hct["surface"]
    colours_hct["mantle"] = darken_hct(colours_hct["surface"], 0.03)
    colours_hct["crust"] = darken_hct(colours_hct["surface"], 0.05)

    if flavour == "hard":
        _apply_hard_flavour(colours_hct, is_light)


def _apply_hard_flavour(colours_hct: dict[str, Hct], is_light: bool) -> None:
    fn_surf = lighten_hct if is_light else darken_hct
    amt_surf = 0.4 if is_light else 0.8
    amt_deep = 0.4 if is_light else 0.9

    for k in ["background", *(key for key in colours_hct if key.startswith("surface"))]:
        colours_hct[k] = fn_surf(colours_hct[k], amt_surf)
    for k in ["term0", "base", "mantle", "crust"]:
        colours_hct[k] = fn_surf(colours_hct[k], amt_deep)
    for i in range(3):
        colours_hct[f"overlay{i}"] = fn_surf(colours_hct[f"overlay{i}"], amt_surf)


def generate_m3_palette(seed: Hct | str, options: PaletteOptions | None = None) -> dict[str, str]:
    """Generate a complete Material Design 3 Expressive palette dictionary (6-char hex)."""
    opts = options or PaletteOptions()
    seed_hct = hex_to_hct(seed) if isinstance(seed, str) else seed
    is_light = opts.mode == "light"
    scheme_cls = M3_VARIANTS.get(opts.variant.lower(), SchemeExpressive)
    contrast = max(-1.0, min(1.0, float(opts.contrast_level)))
    dyn_scheme = scheme_cls(source_color_hct=seed_hct, is_dark=not is_light, contrast_level=contrast)

    colours_hct = _extract_dynamic_colors(dyn_scheme)
    primary_key = colours_hct.get("primary_paletteKeyColor", seed_hct)
    _populate_harmonized_accents(colours_hct, primary_key, is_light, opts.variant)

    if opts.variant == "neutral":
        for hct_val in colours_hct.values():
            hct_val.chroma = max(0.0, hct_val.chroma - 15.0)

    _populate_surface_aliases(colours_hct, is_light, opts.flavour)
    result = {k: hct_to_hex(v) for k, v in colours_hct.items()}
    result.update(LIGHT_SUCCESS_HEX if is_light else DARK_SUCCESS_HEX)
    return result


def _resolve_from_preset(tokens: DesignSystemTokens, target_mode: str) -> dict[str, str]:
    preset_dir = CAELESTIA_SCHEMES_DIR / tokens.scheme.preset
    flavour_dir = preset_dir / tokens.scheme.flavour
    if not flavour_dir.is_dir() and preset_dir.is_dir():
        subdirs = [d for d in sorted(preset_dir.iterdir()) if d.is_dir()]
        if subdirs:
            flavour_dir = subdirs[0]

    mode_file = flavour_dir / f"{target_mode}.txt"
    if mode_file.is_file():
        return read_preset_file(mode_file)

    alt_mode = "light" if target_mode == "dark" else "dark"
    alt_file = flavour_dir / f"{alt_mode}.txt"
    if alt_file.is_file():
        alt_pal = read_preset_file(alt_file)
        seed_hex = alt_pal.get("primary_paletteKeyColor") or alt_pal.get("primary", "c2c1ff")
        opts = PaletteOptions(
            mode=target_mode,
            variant=tokens.scheme.variant,
            flavour=tokens.scheme.flavour,
            contrast_level=tokens.scheme.contrast_level,
        )
        return generate_m3_palette(hex_to_hct(seed_hex), opts)
    return {}


def resolve_palette_for_mode(tokens: DesignSystemTokens, target_mode: str) -> dict[str, str]:
    """Resolve a full M3 palette for a specific mode ('dark' or 'light')."""
    src = tokens.scheme.source.lower()
    palette = _resolve_from_preset(tokens, target_mode) if src == "preset" else {}

    if not palette:
        wall_path = Path(tokens.wallpaper.path).expanduser()
        if src in ("dynamic", "wallpaper") and wall_path.is_file():
            seed_hct, _ = extract_seed_from_image(wall_path)
        else:
            seed_hct = hex_to_hct(tokens.scheme.seed_color)
        opts = PaletteOptions(
            mode=target_mode,
            variant=tokens.scheme.variant,
            flavour=tokens.scheme.flavour,
            contrast_level=tokens.scheme.contrast_level,
        )
        palette = generate_m3_palette(seed_hct, opts)

    if target_mode == tokens.resolved_mode and tokens.color_overrides:
        for k, v in tokens.color_overrides.items():
            palette[k] = v.lstrip("#").lower()

    return palette


def populate_tokens_palette(tokens: DesignSystemTokens) -> DesignSystemTokens:
    """Resolve mode ('auto' -> 'dark'|'light') and populate tokens.colours."""
    mode = tokens.profile.mode.lower()
    src = tokens.scheme.source.lower()
    if mode == "auto" or (src in ("dynamic", "wallpaper") and tokens.wallpaper.smart_mode):
        wall_path = Path(tokens.wallpaper.path).expanduser()
        if wall_path.is_file():
            _, tokens.resolved_mode = extract_seed_from_image(wall_path)
        else:
            tokens.resolved_mode = "dark"
    else:
        tokens.resolved_mode = mode if mode in ("light", "dark") else "dark"

    tokens.colours = resolve_palette_for_mode(tokens, tokens.resolved_mode)
    return tokens
