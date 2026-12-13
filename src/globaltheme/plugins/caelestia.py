"""Caelestia Shell & CLI Plugin (`caelestia`).

Syncs:
- `~/.config/caelestia/shell-tokens.json`: M3 Expressive curves, rounding, spacing,
  padding, fontSize, and animDurations tokens.
- `~/.config/caelestia/shell.json`: Appearance font families, scales, deformScale,
  and transparency, preserving all non-theme user settings.
- `~/.local/state/caelestia/scheme.json`: Active M3 colour scheme (`<theme_name>`).
- `~/.local/state/caelestia/wallpaper/`: `path.txt`, `current` symlink, and `thumbnail.jpg`.
"""

from __future__ import annotations

import json
import logging
from pathlib import Path

from globaltheme.plugins.base import PluginResult, ThemeTargetPlugin, register_plugin
from globaltheme.plugins.caelestia_sync import (
    WallpaperSyncMode,
    build_osc_sequences,
    sync_lock_clock_qml,
    sync_wallpaper_state,
)
from globaltheme.state import (
    atomic_write,
    atomic_write_json,
    get_xdg_config_home,
    get_xdg_state_home,
)
from globaltheme.tokens import DesignSystemTokens

logger = logging.getLogger(__name__)


def sync_wallpaper_now(state_dir: Path, wall_src: Path) -> list[str]:
    """Force-sync wallpaper state files for Caelestia immediately."""
    return sync_wallpaper_state(state_dir, wall_src, WallpaperSyncMode.FORCE)


def _read_json_safe(path: Path) -> dict[str, object]:
    if not path.is_file():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, json.JSONDecodeError) as exc:
        logger.debug("Ignoring unreadable JSON file %s: %s", path, exc)
        return {}


def _build_motion_tokens(tokens: DesignSystemTokens) -> dict[str, dict[str, object]]:
    mo = tokens.motion
    return {
        "curves": {
            "emphasized": mo.curves.emphasized,
            "emphasizedAccel": mo.curves.emphasized_accel,
            "emphasizedDecel": mo.curves.emphasized_decel,
            "standard": mo.curves.standard,
            "standardAccel": mo.curves.standard_accel,
            "standardDecel": mo.curves.standard_decel,
            "expressiveFastSpatial": mo.curves.expressive_fast_spatial,
            "expressiveDefaultSpatial": mo.curves.expressive_default_spatial,
            "expressiveSlowSpatial": mo.curves.expressive_slow_spatial,
            "expressiveFastEffects": mo.curves.expressive_fast_effects,
            "expressiveDefaultEffects": mo.curves.expressive_default_effects,
            "expressiveSlowEffects": mo.curves.expressive_slow_effects,
        },
        "animDurations": {
            "small": mo.durations.small,
            "normal": mo.durations.normal,
            "large": mo.durations.large,
            "extraLarge": mo.durations.extra_large,
            "expressiveFastSpatial": mo.durations.expressive_fast_spatial,
            "expressiveDefaultSpatial": mo.durations.expressive_default_spatial,
            "expressiveSlowSpatial": mo.durations.expressive_slow_spatial,
            "expressiveFastEffects": mo.durations.expressive_fast_effects,
            "expressiveDefaultEffects": mo.durations.expressive_default_effects,
            "expressiveSlowEffects": mo.durations.expressive_slow_effects,
        },
    }


def _build_layout_tokens(tokens: DesignSystemTokens) -> dict[str, dict[str, int]]:
    sh = tokens.shape
    sp = tokens.spacing
    pd = tokens.padding
    ty = tokens.typography
    return {
        "rounding": {
            "extraSmall": sh.extra_small,
            "small": sh.small,
            "medium": sh.medium,
            "large": sh.large,
            "largeIncreased": sh.large_increased,
            "extraLarge": sh.extra_large,
            "extraLargeIncreased": sh.extra_large_increased,
            "extraExtraLarge": sh.extra_extra_large,
            "full": sh.full,
        },
        "spacing": {
            "extraSmall": sp.extra_small,
            "small": sp.small,
            "medium": sp.medium,
            "large": sp.large,
            "largeIncreased": sp.large_increased,
            "extraLarge": sp.extra_large,
            "extraLargeIncreased": sp.extra_large_increased,
            "extraExtraLarge": sp.extra_extra_large,
        },
        "padding": {
            "extraSmall": pd.extra_small,
            "small": pd.small,
            "medium": pd.medium,
            "large": pd.large,
            "largeIncreased": pd.large_increased,
            "extraLarge": pd.extra_large,
            "extraLargeIncreased": pd.extra_large_increased,
            "extraExtraLarge": pd.extra_extra_large,
        },
        "fontSize": {
            "small": ty.small,
            "smaller": ty.smaller,
            "normal": ty.normal,
            "larger": ty.larger,
            "large": ty.large,
            "extraLarge": ty.extra_large,
        },
    }


def _build_shell_tokens_dict(tokens: DesignSystemTokens) -> dict[str, object]:
    motion_part = _build_motion_tokens(tokens)
    layout_part = _build_layout_tokens(tokens)
    return {
        "curves": motion_part["curves"],
        "rounding": layout_part["rounding"],
        "spacing": layout_part["spacing"],
        "padding": layout_part["padding"],
        "fontSize": layout_part["fontSize"],
        "animDurations": motion_part["animDurations"],
    }


def _ensure_dict(parent: dict[str, object], key: str) -> dict[str, object]:
    val = parent.get(key)
    if isinstance(val, dict):
        return val
    created: dict[str, object] = {}
    parent[key] = created
    return created


def _update_shell_config_dict(shell_cfg: dict[str, object], tokens: DesignSystemTokens) -> None:
    ty = tokens.typography
    mo = tokens.motion

    app_cfg = _ensure_dict(shell_cfg, "appearance")
    app_cfg["deformScale"] = mo.deform_scale
    _ensure_dict(app_cfg, "rounding")["scale"] = tokens.shape.scale
    _ensure_dict(app_cfg, "spacing")["scale"] = tokens.spacing.scale
    _ensure_dict(app_cfg, "padding")["scale"] = tokens.padding.scale
    _ensure_dict(_ensure_dict(app_cfg, "anim"), "durations")["scale"] = mo.durations.scale
    app_cfg["transparency"] = {
        "enabled": tokens.elevation.transparency_enabled,
        "base": tokens.elevation.transparency_base,
        "layers": tokens.elevation.transparency_layers,
    }
    font_cfg = _ensure_dict(app_cfg, "font")
    font_cfg["scale"] = ty.scale
    _ensure_dict(font_cfg, "headline")["family"] = ty.brand_family
    _ensure_dict(font_cfg, "title")["family"] = ty.brand_family
    _ensure_dict(font_cfg, "body")["family"] = ty.plain_family
    _ensure_dict(font_cfg, "label")["family"] = ty.plain_family
    _ensure_dict(font_cfg, "mono")["family"] = ty.mono_family
    _ensure_dict(font_cfg, "icon")["family"] = ty.icon_family
    font_cfg["clock"] = ty.clock_family
    font_cfg["workspaces"] = ty.workspaces_family


@register_plugin
class CaelestiaPlugin(ThemeTargetPlugin):
    name = "caelestia"
    category = "compositor"
    description = "Caelestia Shell (shell-tokens.json, shell.json) & CLI state (scheme.json, wallpaper)"

    def is_available(self) -> bool:
        return (
            self.has_cmd("caelestia")
            or Path("/etc/xdg/quickshell/caelestia").is_dir()
            or (get_xdg_config_home() / "caelestia").is_dir()
        )

    def apply(self, tokens: DesignSystemTokens, dry_run: bool = False) -> PluginResult:
        if not self.is_available():
            return PluginResult(self.name, "skipped", "Caelestia not installed")

        cfg_home = get_xdg_config_home()
        cfg_dir = cfg_home / "caelestia"
        state_dir = get_xdg_state_home() / "caelestia"
        written: list[str] = []

        tokens_path = cfg_dir / "shell-tokens.json"
        existing_tokens = _read_json_safe(tokens_path)
        existing_tokens["appearance"] = _build_shell_tokens_dict(tokens)
        if not dry_run:
            atomic_write_json(tokens_path, existing_tokens)
        written.append(str(tokens_path))

        shell_path = cfg_dir / "shell.json"
        shell_cfg = _read_json_safe(shell_path)
        _update_shell_config_dict(shell_cfg, tokens)
        if not dry_run:
            atomic_write_json(shell_path, shell_cfg)
        written.append(str(shell_path))

        named_scheme_path = state_dir / "schemes" / f"{tokens.theme_name}.json"
        scheme_path = state_dir / "scheme.json"
        seq_path = state_dir / "sequences.txt"
        scheme_payload = {
            "name": tokens.theme_name,
            "flavour": "default",
            "mode": tokens.mode,
            "variant": tokens.scheme.variant,
            "colours": tokens.colours,
        }
        if not dry_run:
            atomic_write_json(named_scheme_path, scheme_payload, indent=2)
            atomic_write_json(scheme_path, scheme_payload, indent=2)
            atomic_write(seq_path, build_osc_sequences(tokens.colours))
        written.extend([str(named_scheme_path), str(scheme_path), str(seq_path)])

        wall_src = Path(tokens.wallpaper.path).expanduser()
        if dry_run:
            wall_mode = WallpaperSyncMode.DRY_RUN
        elif tokens.wallpaper.sync_caelestia:
            wall_mode = WallpaperSyncMode.FORCE
        else:
            wall_mode = WallpaperSyncMode.SKIP_EXISTING
        written.extend(sync_wallpaper_state(state_dir, wall_src, wall_mode))
        written.extend(sync_lock_clock_qml(cfg_home, dry_run))

        return PluginResult(
            self.name,
            "dry_run" if dry_run else "applied",
            f"Synced Caelestia M3 Expressive tokens, shell.json, sequences.txt & scheme '{tokens.theme_name}'",
            written,
        )
