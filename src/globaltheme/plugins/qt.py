"""
Qt 5/6 & KDE Frameworks Toolkit Plugin (`qt`).

Creates named color schemes without overwriting built-in defaults:
- `~/.config/qtengine/themes/<theme_name>.colors`
- `~/.local/share/color-schemes/<theme_name>.colors`
- Updates `~/.config/qtengine/config.json` (preserving `misc` user settings)
  with `"colorScheme": "~/.config/qtengine/themes/<theme_name>.colors"`,
  `"iconTheme"`, `"font"`, and `"fontFixed"`.
- Updates `~/.config/kdeglobals` with `ColorScheme=<theme_name>`, font, icons, and cursor.
"""

from __future__ import annotations

import contextlib
import json
from dataclasses import dataclass
from pathlib import Path

from globaltheme.plugins.base import PluginResult, ThemeTargetPlugin, register_plugin
from globaltheme.state import (
    atomic_write,
    atomic_write_json,
    get_xdg_config_home,
    get_xdg_data_home,
)
from globaltheme.tokens import DesignSystemTokens


@dataclass(frozen=True)
class _QtColorGroup:
    section: str
    bg_alt: str
    bg_norm: str
    dec_hover: str
    fg_active: str
    fg_inactive: str
    fg_norm: str
    selection_k: bool = False


def _render_color_group(c: dict[str, str], grp: _QtColorGroup) -> str:
    suf = "Selection" if grp.selection_k else ""
    return (
        f"[{grp.section}]\n"
        f"BackgroundAlternate=#{c[grp.bg_alt]}\n"
        f"BackgroundNormal=#{c[grp.bg_norm]}\n"
        f"DecorationFocus=#{c['primary']}\n"
        f"DecorationHover=#{c[grp.dec_hover]}\n"
        f"ForegroundActive=#{c[grp.fg_active]}\n"
        f"ForegroundInactive=#{c[grp.fg_inactive]}\n"
        f"ForegroundLink=#{c[f'klink{suf}']}\n"
        f"ForegroundNegative=#{c[f'knegative{suf}']}\n"
        f"ForegroundNeutral=#{c[f'kneutral{suf}']}\n"
        f"ForegroundNormal=#{c[grp.fg_norm]}\n"
        f"ForegroundPositive=#{c[f'kpositive{suf}']}\n"
        f"ForegroundVisited=#{c[f'kvisited{suf}']}\n"
    )


_QT_GROUPS: list[_QtColorGroup] = [
    _QtColorGroup(
        "Colors:Button", "surfaceVariant", "surfaceContainerHigh", "primary", "onSurface", "outline", "onSurface"
    ),
    _QtColorGroup(
        "Colors:Complementary",
        "surface",
        "surfaceContainer",
        "primary",
        "inverseSurface",
        "outline",
        "onSurfaceVariant",
    ),
    _QtColorGroup(
        "Colors:Header",
        "surfaceContainer",
        "surfaceContainer",
        "primary",
        "inverseSurface",
        "outline",
        "onSurfaceVariant",
    ),
    _QtColorGroup(
        "Colors:Header][Inactive",
        "surfaceContainer",
        "surfaceContainer",
        "primary",
        "inverseSurface",
        "outline",
        "onSurfaceVariant",
    ),
    _QtColorGroup(
        "Colors:Selection",
        "primary",
        "primary",
        "secondary",
        "onPrimary",
        "onPrimary",
        "onPrimary",
        selection_k=True,
    ),
    _QtColorGroup(
        "Colors:Tooltip", "surfaceVariant", "surfaceContainer", "primary", "onSurface", "outline", "onSurface"
    ),
    _QtColorGroup(
        "Colors:View", "surfaceContainer", "surfaceDim", "inversePrimary", "inverseSurface", "outline", "onSurface"
    ),
    _QtColorGroup(
        "Colors:Window", "surfaceVariant", "surfaceContainer", "primary", "klink", "outline", "onSurfaceVariant"
    ),
]


def _build_qt_colors(tokens: DesignSystemTokens) -> str:
    c = tokens.colours
    name = tokens.theme_name
    effects = (
        f"[ColorEffects:Disabled]\nColor=#{c['surfaceContainer']}\nColorAmount=0.5\n"
        "ColorEffect=3\nContrastAmount=0\nContrastEffect=0\nIntensityAmount=0\nIntensityEffect=0\n\n"
        f"[ColorEffects:Inactive]\nChangeSelectionColor=true\nColor=#{c['surfaceContainerLowest']}\n"
        "ColorAmount=0.025\nColorEffect=0\nContrastAmount=0.1\nContrastEffect=0\nEnable=true\n"
        "IntensityAmount=0\nIntensityEffect=0\n"
    )
    groups = "\n".join(_render_color_group(c, grp) for grp in _QT_GROUPS)
    footer = (
        f"[General]\nColorScheme={name}\nName={name}\nshadeSortColumn=true\n\n"
        "[KDE]\ncontrast=4\n\n"
        f"[WM]\nactiveBackground=#{c['surfaceContainerHighest']}\nactiveBlend=252,252,252\n"
        f"activeForeground=#{c['onSurface']}\ninactiveBackground=#{c['secondaryContainer']}\n"
        f"inactiveBlend=161,169,177\ninactiveForeground=#{c['onSecondaryContainer']}\n"
    )
    return f"{effects}\n{groups}\n{footer}"


def _build_qtengine_config(qt_cfg_path: Path, tokens: DesignSystemTokens) -> dict[str, object]:
    existing_cfg: dict[str, object] = {}
    if qt_cfg_path.is_file():
        with contextlib.suppress(OSError, json.JSONDecodeError):
            loaded = json.loads(qt_cfg_path.read_text(encoding="utf-8"))
            if isinstance(loaded, dict):
                existing_cfg = loaded

    raw_theme = existing_cfg.get("theme")
    theme_block: dict[str, object] = raw_theme if isinstance(raw_theme, dict) else {}
    existing_cfg["theme"] = theme_block
    theme_block["colorScheme"] = f"~/.config/qtengine/themes/{tokens.theme_name}.colors"
    theme_block["iconTheme"] = tokens.icon_theme
    theme_block.setdefault("style", "Darkly")
    theme_block["font"] = {
        "family": tokens.typography.ui_family,
        "size": tokens.typography.scaled(tokens.typography.ui_size_pt),
        "weight": -1,
    }
    theme_block["fontFixed"] = {
        "family": tokens.typography.mono_family,
        "size": tokens.typography.scaled(tokens.typography.mono_size_pt),
        "weight": -1,
    }
    existing_cfg.setdefault(
        "misc",
        {
            "menusHaveIcons": True,
            "singleClickActivate": False,
            "shortcutsForContextMenus": True,
        },
    )
    return existing_cfg


@register_plugin
class QtPlugin(ThemeTargetPlugin):
    name = "qt"
    category = "toolkit"
    description = "Qt 5/6 (qtengine) & KDE (kdeglobals) named color scheme, fonts, icons & cursor"

    def is_available(self) -> bool:
        return Path("/usr/lib/libqt6engine-common.so").exists() or (get_xdg_config_home() / "qtengine").is_dir()

    def apply(self, tokens: DesignSystemTokens, dry_run: bool = False) -> PluginResult:
        if not self.is_available():
            return PluginResult(self.name, "skipped", "qtengine not installed")

        cfg_dir = get_xdg_config_home()
        data_dir = get_xdg_data_home()
        qt_dir = cfg_dir / "qtengine"
        named_colors = qt_dir / "themes" / f"{tokens.theme_name}.colors"
        kde_colors = data_dir / "color-schemes" / f"{tokens.theme_name}.colors"
        qt_cfg_path = qt_dir / "config.json"
        kdeglobals_path = cfg_dir / "kdeglobals"

        colors_content = _build_qt_colors(tokens)
        existing_cfg = _build_qtengine_config(qt_cfg_path, tokens)
        kdeglobals_content = (
            colors_content
            + f"\n[Icons]\nTheme={tokens.icon_theme}\n"
            + f"\n[KCMPointer]\ncursorTheme={tokens.cursor.theme}\ncursorSize={tokens.cursor.size}\n"
        )

        if not dry_run:
            atomic_write(named_colors, colors_content)
            atomic_write(kde_colors, colors_content)
            atomic_write_json(qt_cfg_path, existing_cfg)
            atomic_write(kdeglobals_path, kdeglobals_content)

        return PluginResult(
            self.name,
            "dry_run" if dry_run else "applied",
            f"Created Qt/KDE scheme '{tokens.theme_name}.colors' & updated qtengine/config.json",
            [str(named_colors), str(kde_colors), str(qt_cfg_path), str(kdeglobals_path)],
        )
