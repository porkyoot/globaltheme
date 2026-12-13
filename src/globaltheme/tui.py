"""Interactive Charm `gum` TUI for `globaltheme`."""

from __future__ import annotations

import shutil
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path

from globaltheme.palette import M3_VARIANTS, list_presets, populate_tokens_palette
from globaltheme.scaffold import cmd_new_plugin
from globaltheme.state import validate_hex_color, validate_theme_name
from globaltheme.tokens import DesignSystemTokens

__all__ = ["cmd_new_plugin", "cmd_tui"]


def _gum_choose(header: str, options: list[str]) -> str | None:
    res = subprocess.run(
        ["gum", "choose", "--header", header, *options],
        stdout=subprocess.PIPE,
        text=True,
        check=False,
    )
    return res.stdout.strip() if res.returncode == 0 else None


def _gum_input(header: str, default: str) -> str | None:
    res = subprocess.run(
        ["gum", "input", "--header", header, "--value", default],
        stdout=subprocess.PIPE,
        text=True,
        check=False,
    )
    return res.stdout.strip() if res.returncode == 0 else None


def _tui_select_preset(tokens: DesignSystemTokens) -> None:
    presets_map = list_presets()
    presets = sorted(presets_map.keys())
    pr = _gum_choose("Select Scheme Preset:", presets) if presets else None
    if not pr:
        return
    tokens.scheme.preset = pr
    flavs = sorted(presets_map.get(pr, {}).keys())
    fl = _gum_choose(f"Select {pr} Flavour:", flavs) if flavs else None
    if fl:
        tokens.scheme.flavour = fl


def _tui_select_source(tokens: DesignSystemTokens) -> bool:
    src = _gum_choose("Select Color Source:", ["dynamic", "preset", "seed"])
    if not src:
        return False
    tokens.scheme.source = src
    if src == "seed":
        hx = _gum_input("Enter 6-digit hex seed color:", tokens.scheme.seed_color)
        if hx:
            tokens.scheme.seed_color = validate_hex_color(hx)
    elif src == "preset":
        _tui_select_preset(tokens)
    return True


def _tui_edit_fonts(tokens: DesignSystemTokens) -> bool:
    sans = _gum_input("Sans-serif UI font family:", tokens.typography.plain_family)
    if sans:
        tokens.typography.plain_family = sans
        tokens.typography.brand_family = sans
    mono = _gum_input("Monospace font family:", tokens.typography.mono_family)
    if mono:
        tokens.typography.mono_family = mono
    sc = _gum_input("Typography scale multiplier (e.g. 1.0):", str(tokens.typography.scale))
    if sc:
        tokens.typography.scale = float(sc)
    return True


def _tui_edit_cursor(tokens: DesignSystemTokens) -> bool:
    ct = _gum_input("Cursor theme:", tokens.cursor.theme)
    if ct:
        tokens.cursor.theme = ct
    cs = _gum_input("Cursor size (px):", str(tokens.cursor.size))
    if cs:
        tokens.cursor.size = int(cs)
    return True


def _tui_edit_dimensions(tokens: DesignSystemTokens) -> bool:
    rs = _gum_input("Corner rounding scale multiplier (e.g. 1.0):", str(tokens.shape.scale))
    if rs:
        tokens.shape.scale = float(rs)
    ss = _gum_input("Spacing scale multiplier (e.g. 1.0):", str(tokens.spacing.scale))
    if ss:
        tokens.spacing.scale = float(ss)
    return True


def _tui_toggle_mode(tokens: DesignSystemTokens) -> bool:
    tokens.profile.mode = "light" if tokens.mode == "dark" else "dark"
    return True


def _tui_select_variant(tokens: DesignSystemTokens) -> bool:
    v = _gum_choose("Select Material Design 3 Variant:", list(M3_VARIANTS.keys()))
    if v:
        tokens.scheme.variant = v
    return bool(v)


def _tui_edit_profile_name(tokens: DesignSystemTokens) -> bool:
    nm = _gum_input("Global theme name (created in every tool):", tokens.profile.name)
    if nm:
        tokens.profile.name = validate_theme_name(nm)
    return bool(nm)


def _tui_edit_wallpaper(tokens: DesignSystemTokens) -> bool:
    wp = _gum_input("Path to wallpaper image:", tokens.wallpaper.path)
    if wp and Path(wp).expanduser().is_file():
        tokens.wallpaper.path = str(Path(wp).expanduser().resolve())
        tokens.scheme.source = "dynamic"
        return True
    return False


_TUI_DISPATCH: dict[str, Callable[[DesignSystemTokens], bool]] = {
    "1.": lambda _t: True,
    "2.": _tui_toggle_mode,
    "3.": _tui_select_variant,
    "4.": _tui_select_source,
    "5.": _tui_edit_profile_name,
    "6.": _tui_edit_wallpaper,
    "7.": _tui_edit_fonts,
    "8.": _tui_edit_cursor,
    "9.": _tui_edit_dimensions,
}


def _handle_tui_action(choice: str, tokens: DesignSystemTokens) -> bool:
    action = _TUI_DISPATCH.get(choice[:2])
    return action(tokens) if action else False


def cmd_tui(
    tokens: DesignSystemTokens,
    sync_fn: Callable[[DesignSystemTokens], object],
) -> int:
    """Interactive Charm `gum` TUI for controlling the system design tokens."""
    if shutil.which("gum") is None:
        sys.stderr.write("Charm 'gum' is not installed. Run 'globaltheme status' or install 'gum'.\n")
        return 1

    while True:
        populate_tokens_palette(tokens)
        choice = _gum_choose(
            f"◆ globaltheme ({tokens.theme_name}) — M3 Expressive Single Source of Truth",
            [
                "1. Sync All Enabled Theme Targets Now",
                f"2. Toggle Dark / Light Mode (current: {tokens.profile.mode} -> {tokens.mode})",
                f"3. Change M3 Expressive Variant (current: {tokens.scheme.variant})",
                f"4. Change Color Source (current: {tokens.scheme.source})",
                f"5. Change Global Theme Profile Name (current: {tokens.profile.name})",
                f"6. Change Wallpaper (current: {Path(tokens.wallpaper.path).name})",
                f"7. Typography & Font Scale (current: {tokens.typography.plain_family}, {tokens.typography.scale}x)",
                f"8. Cursor Theme & Size (current: {tokens.cursor.theme} @ {tokens.cursor.size}px)",
                f"9. Corner Rounding & Spacing Scale (current: {tokens.shape.scale}x / {tokens.spacing.scale}x)",
                "0. Exit",
            ],
        )
        if not choice or choice.startswith("0."):
            break
        if _handle_tui_action(choice, tokens):
            sync_fn(tokens)

    return 0
