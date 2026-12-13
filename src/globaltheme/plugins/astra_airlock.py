"""Astra Airlock greetd display manager plugin (`astra_airlock`)."""

from __future__ import annotations

import getpass
from pathlib import Path

from globaltheme.palette import resolve_palette_for_mode
from globaltheme.plugins.base import PluginResult, ThemeTargetPlugin, register_plugin
from globaltheme.plugins.boot_targets import get_stage_dir
from globaltheme.state import atomic_write, atomic_write_json, validate_theme_name
from globaltheme.tokens import DesignSystemTokens


def _build_greeter_payload(tokens: DesignSystemTokens, theme_name: str, user: str) -> dict[str, object]:
    ty = tokens.typography
    return {
        "defaultUser": user,
        "lockfile": "/dev/shm/astra-airlock.lock",
        "quickshellPath": "/etc/xdg/quickshell/astra-airlock/shell.qml",
        "theme": {
            "cursorTheme": tokens.cursor.theme,
            "cursorSize": tokens.cursor.size,
            "fontFamily": ty.plain_family,
            "monoFontFamily": ty.mono_family,
            "displayFontFamily": ty.brand_family,
            "fontSize": ty.scaled(ty.ui_size_pt),
            "fontScale": ty.scale,
            "iconTheme": tokens.icon_theme,
            "scheme": theme_name,
            "flavour": "expressive",
            "mode": tokens.mode,
            "roundingScale": tokens.shape.scale,
            "spacingScale": tokens.spacing.scale,
        },
        "users": {
            user: {
                "scheme": theme_name,
                "flavour": "expressive",
                "mode": tokens.mode,
                "cursorTheme": tokens.cursor.theme,
                "cursorSize": tokens.cursor.size,
                "fontFamily": ty.plain_family,
                "iconTheme": tokens.icon_theme,
                "avatarShape": tokens.icons.avatar_shape,
                "avatarShapeName": tokens.icons.avatar_shape_name,
            }
        },
    }


def _stage_astra_files(
    stage_dir: Path,
    tokens: DesignSystemTokens,
    theme_name: str,
    user: str,
) -> None:
    dark_pal = resolve_palette_for_mode(tokens, "dark")
    light_pal = resolve_palette_for_mode(tokens, "light")

    atomic_write_json(stage_dir / "greeter.json", _build_greeter_payload(tokens, theme_name, user))
    atomic_write_json(
        stage_dir / "dark.json",
        {
            "name": theme_name,
            "flavour": "expressive",
            "mode": "dark",
            "variant": tokens.scheme.variant,
            "colours": dark_pal,
        },
    )
    atomic_write_json(
        stage_dir / "light.json",
        {
            "name": theme_name,
            "flavour": "expressive",
            "mode": "light",
            "variant": tokens.scheme.variant,
            "colours": light_pal,
        },
    )
    atomic_write(stage_dir / "dark.txt", "\n".join(f"{k} {v}" for k, v in dark_pal.items()) + "\n")
    atomic_write(stage_dir / "light.txt", "\n".join(f"{k} {v}" for k, v in light_pal.items()) + "\n")
    atomic_write_json(
        stage_dir / "meta.json",
        {
            "theme_name": theme_name,
            "user": user,
            "cursor_theme": tokens.cursor.theme,
            "cursor_size": tokens.cursor.size,
            "icon_theme": tokens.icon_theme,
            "folder_color": "violet",
            "wallpaper_path": tokens.wallpaper.path,
        },
    )


@register_plugin
class AstraAirlockPlugin(ThemeTargetPlugin):
    name = "astra_airlock"
    category = "greeter"
    description = "Astra Airlock greetd display manager (stages greeter & scheme files in system-stage)"
    requires_root = False

    def is_available(self) -> bool:
        return (
            Path("/var/cache/astra-airlock").exists()
            or Path("/etc/greetd").exists()
            or self.has_cmd("astra-airlock")
        )

    def apply(self, tokens: DesignSystemTokens, dry_run: bool = False) -> PluginResult:
        if not self.is_available():
            return PluginResult(self.name, "skipped", "Astra Airlock not installed")

        theme_name = validate_theme_name(tokens.theme_name)
        user = getpass.getuser()
        base_stage = get_stage_dir()
        stage_dir = base_stage / "astra-airlock"

        if not dry_run:
            _stage_astra_files(stage_dir, tokens, theme_name, user)

        status = "dry_run" if dry_run else "applied"
        staged_names = ["greeter.json", "dark.json", "light.json", "dark.txt", "light.txt", "meta.json"]
        return PluginResult(
            self.name,
            status,
            f"Staged Astra Airlock scheme '{theme_name}' in {stage_dir}",
            [str(stage_dir / name) for name in staged_names],
        )
