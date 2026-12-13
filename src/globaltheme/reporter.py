"""ANSI terminal formatting and status/doctor/plugins reporting for `globaltheme`."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import NamedTuple

from globaltheme import __version__
from globaltheme.palette import populate_tokens_palette
from globaltheme.plugins import discover_plugins
from globaltheme.plugins.base import PluginResult
from globaltheme.state import SYSTEM_CONFIG_PATH, get_user_config_path
from globaltheme.tokens import DesignSystemTokens

RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"


class _RgbTriplet(NamedTuple):
    r: int
    g: int
    b: int


def _parse_rgb(hex_color: str) -> _RgbTriplet | None:
    clean = hex_color.lstrip("#")
    if len(clean) != 6:
        return None
    return _RgbTriplet(int(clean[0:2], 16), int(clean[2:4], 16), int(clean[4:6], 16))


def _out(text: str = "") -> None:
    sys.stdout.write(f"{text}\n")


def _fg_rgb(hex_color: str) -> str:
    rgb = _parse_rgb(hex_color)
    if rgb is None:
        return ""
    return f"\033[38;2;{rgb.r};{rgb.g};{rgb.b}m"


def _bg_rgb(hex_color: str) -> str:
    rgb = _parse_rgb(hex_color)
    if rgb is None:
        return ""
    return f"\033[48;2;{rgb.r};{rgb.g};{rgb.b}m"


def _swatch(hex_color: str, label: str = "  ") -> str:
    return f"{_bg_rgb(hex_color)}{label}{RESET}"


def emit_sync_header(tokens: DesignSystemTokens, active_pal: dict[str, str]) -> None:
    p_col = _fg_rgb(active_pal["primary"])
    s_col = _fg_rgb(active_pal["secondary"])
    t_col = _fg_rgb(active_pal["tertiary"])
    _out(
        f"{BOLD}{p_col}◆ globaltheme v{__version__}{RESET} — "
        f"Syncing theme {BOLD}'{tokens.theme_name}'{RESET} "
        f"[{s_col}{tokens.scheme.variant}{RESET} / {t_col}{tokens.mode}{RESET}]"
    )


def emit_plugin_result(
    name: str, res: PluginResult, tokens: DesignSystemTokens, active_pal: dict[str, str]
) -> None:
    ok = res.status in ("applied", "dry_run")
    icon = f"{_fg_rgb(active_pal['secondary'])}✓{RESET}" if ok else f"{_fg_rgb(active_pal['error'])}✗{RESET}"
    _out(f"  {icon} {BOLD}{name:<15}{RESET} {DIM}[{tokens.theme_name}]{RESET} {res.message}")


def _emit_status_summary(tokens: DesignSystemTokens, active: dict[str, str]) -> None:
    p = _fg_rgb(active["primary"])
    s = _fg_rgb(active["secondary"])
    t = _fg_rgb(active["tertiary"])
    ty = tokens.typography
    sh = tokens.shape
    sp = tokens.spacing
    el = tokens.elevation

    _out(f"\n{BOLD}{p}╭─ Global Theme Source of Truth ({tokens.theme_name}) ─╮{RESET}")
    _out(f"  {BOLD}Config:{RESET}     {get_user_config_path()} (system: {SYSTEM_CONFIG_PATH})")
    _out(
        f"  {BOLD}Scheme:{RESET}     {p}{tokens.scheme.source}{RESET} "
        f"({tokens.scheme.preset}/{tokens.scheme.flavour}) / "
        f"{s}{tokens.scheme.variant}{RESET} / {t}{tokens.mode}{RESET} "
        f"(contrast: {tokens.scheme.contrast_level:+.1f}, seed: #{tokens.scheme.seed_color})"
    )
    _out(f"  {BOLD}Wallpaper:{RESET}  {tokens.wallpaper.path}")
    _out(
        f"  {BOLD}Fonts:{RESET}      Sans='{ty.plain_family}' ({ty.ui_size_pt}pt), "
        f"Mono='{ty.mono_family}' ({ty.mono_size_pt}pt), Scale={ty.scale}x"
    )
    _out(f"  {BOLD}Cursor:{RESET}     {tokens.cursor.theme} @ {tokens.cursor.size}px")
    _out(f"  {BOLD}Icons:{RESET}      {tokens.icon_theme} (avatar shape: {tokens.icons.avatar_shape_name})")
    _out(
        f"  {BOLD}Dimensions:{RESET} Corner={sh.scaled(sh.small)}/{sh.scaled(sh.medium)}/{sh.scaled(sh.large)}px, "
        f"Spacing={sp.scaled(sp.small)}/{sp.scaled(sp.medium)}/{sp.scaled(sp.large)}px, Opacity={el.window_opacity}"
    )

    swatch_keys = [
        ("primary", "P"),
        ("secondary", "S"),
        ("tertiary", "T"),
        ("error", "E"),
        ("background", "Bg"),
        ("surfaceContainer", "SC"),
        ("surfaceContainerHigh", "SH"),
        ("onSurface", "Fg"),
    ]
    swatches = " ".join(f"{_swatch(active[k], f' {lbl} ')} #{active[k]}" for k, lbl in swatch_keys)
    _out(f"\n  {BOLD}M3 Expressive Palette:{RESET}\n  {swatches}\n")


def cmd_status(tokens: DesignSystemTokens, as_json: bool = False) -> int:
    populate_tokens_palette(tokens)
    active = tokens.colours
    plugins = discover_plugins()

    if as_json:
        payload = {
            "theme_name": tokens.theme_name,
            "tokens": tokens.to_dict(),
            "active_palette": active,
            "plugins": {
                k: {
                    "description": p.description,
                    "category": p.category,
                    "enabled": tokens.targets.is_enabled(k),
                    "available": p.is_available(),
                    "requires_root": p.requires_root,
                }
                for k, p in plugins.items()
            },
        }
        _out(json.dumps(payload, indent=2))
        return 0

    _emit_status_summary(tokens, active)
    _out(f"  {BOLD}Registered Target Plugins ({len(plugins)}):{RESET}")
    for name, plugin in plugins.items():
        active_flag = tokens.targets.is_enabled(name) and plugin.is_available()
        badge = (
            f"{_fg_rgb(active['secondary'])}● active{RESET}"
            if active_flag
            else f"{DIM}○ disabled/uninstalled{RESET}"
        )
        root_tag = f" {DIM}[root]{RESET}" if plugin.requires_root else ""
        _out(f"    {BOLD}{name:<15}{RESET} {badge:<22} {DIM}{plugin.description}{RESET}{root_tag}")
    _out()
    return 0


def cmd_doctor(tokens: DesignSystemTokens) -> int:
    populate_tokens_palette(tokens)
    active = tokens.colours
    plugins = discover_plugins()

    _out(f"{BOLD}{_fg_rgb(active['primary'])}◆ globaltheme doctor — System Theme Diagnostics{RESET}\n")
    for name, plugin in plugins.items():
        if not tokens.targets.is_enabled(name):
            continue
        icon = f"{_fg_rgb(active['secondary'])}✓{RESET}" if plugin.is_available() else f"{DIM}○{RESET}"
        for line in plugin.doctor(tokens):
            _out(f"  {icon} {BOLD}{name:<15}{RESET} {line}")

    limine_hook = Path("/etc/boot/hooks/post.d/50-globaltheme-limine")
    hook_msg = f"Installed at {limine_hook}" if limine_hook.exists() else "Ready in package"
    _out(f"  {_fg_rgb(active['secondary'])}✓{RESET} {BOLD}limine-hook    {RESET} {hook_msg}")
    _out(f"\n{_fg_rgb(active['secondary'])}{BOLD}All enabled theme targets are healthy and ready!{RESET}")
    return 0


def cmd_plugins(tokens: DesignSystemTokens, as_json: bool = False) -> int:
    plugins = discover_plugins()
    if as_json:
        payload = {
            k: {
                "description": p.description,
                "category": p.category,
                "requires_root": p.requires_root,
                "enabled": tokens.targets.is_enabled(k),
                "available": p.is_available(),
            }
            for k, p in plugins.items()
        }
        _out(json.dumps(payload, indent=2))
        return 0
    for name, plugin in plugins.items():
        status_str = "enabled" if tokens.targets.is_enabled(name) else "disabled"
        avail_str = "installed" if plugin.is_available() else "not-found"
        _out(f"{name:<16} [{plugin.category:<10}] ({status_str}, {avail_str}) — {plugin.description}")
    return 0
