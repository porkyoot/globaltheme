"""
Kitty Terminal Emulator Plugin (`kitty`).

Creates a named theme in `~/.config/kitty/themes/<theme_name>.conf`, updates
`~/.config/kitty/current-theme.conf` and `~/.config/kitty/globaltheme.conf`
(fonts, sizes, padding, opacity, cursor shape, and colors), ensures
`~/.config/kitty/kitty.conf` includes `globaltheme.conf`, and applies the
theme across all Kitty instances via `kitten themes --reload-in=all`.
"""

from __future__ import annotations

import re
from pathlib import Path

from globaltheme.plugins.base import PluginResult, ThemeTargetPlugin, register_plugin
from globaltheme.state import atomic_write, get_xdg_config_home
from globaltheme.tokens import DesignSystemTokens

KITTY_INCLUDE_LINE = "include globaltheme.conf"


@register_plugin
class KittyPlugin(ThemeTargetPlugin):
    name = "kitty"
    category = "app"
    description = "Kitty terminal named theme (~/.config/kitty/themes/<theme>.conf), kitten themes & live reload"

    def is_available(self) -> bool:
        return self.has_cmd("kitty") or (get_xdg_config_home() / "kitty").is_dir()

    @staticmethod
    def _build_theme_conf(tokens: DesignSystemTokens) -> str:
        c = tokens.colours
        lines = [
            "# vim:ft=kitty",
            "",
            f"## name: {tokens.theme_name}",
            "## author: globaltheme",
            "## license: MIT",
            f"## blurb: Material Design 3 Expressive ({tokens.theme_name}, {tokens.mode})",
            "",
            f"foreground            #{c['onSurface']}",
            f"background            #{c['surface']}",
            f"selection_foreground  #{c['onPrimary']}",
            f"selection_background  #{c['primary']}",
            f"cursor                #{c['secondary']}",
            f"cursor_text_color     #{c['onSecondary']}",
            f"url_color             #{c['tertiary']}",
            "",
            "# Window border colors",
            f"active_border_color   #{c['primary']}",
            f"inactive_border_color #{c['outlineVariant']}",
            f"bell_border_color     #{c['error']}",
            "",
            "# Tab bar colors",
            f"active_tab_foreground   #{c['onPrimary']}",
            f"active_tab_background   #{c['primary']}",
            f"inactive_tab_foreground #{c['onSurfaceVariant']}",
            f"inactive_tab_background #{c['surfaceContainerLow']}",
            f"tab_bar_background      #{c['surfaceContainerLowest']}",
            "",
            "# 16 ANSI Terminal Colors",
        ]
        for i in range(16):
            lines.append(f"color{i:<2d} #{c.get(f'term{i}', '000000')}")
        lines.extend(
            [
                "",
                "# Extended M3 Expressive Accent Colors (Caelestia logo & Fastfetch)",
                f"color16 #{c['primary']}",
                f"color17 #{c['secondary']}",
                f"color18 #{c['tertiary']}",
                "",
            ]
        )
        return "\n".join(lines)

    @staticmethod
    def _build_globaltheme_conf(tokens: DesignSystemTokens) -> str:
        ty = tokens.typography
        pd = tokens.padding
        el = tokens.elevation
        f_size = ty.scaled(ty.terminal_size_pt)
        pad_px = pd.scaled(pd.terminal_padding)
        opacity = el.terminal_opacity if el.transparency_enabled else 1.0

        return "\n".join(
            [
                "# Managed by globaltheme — Do not edit manually; changes are overwritten on sync.",
                f"font_family      {ty.mono_family}",
                "bold_font        auto",
                "italic_font      auto",
                "bold_italic_font auto",
                f"font_size        {f_size}.0",
                "",
                "cursor_shape          beam",
                "cursor_beam_thickness 1.5",
                "",
                f"window_padding_width  {pad_px}",
                f"background_opacity    {opacity:.2f}",
                "confirm_os_window_close 0",
                "",
                f"include themes/{tokens.theme_name}.conf",
                "",
            ]
        )

    @staticmethod
    def _ensure_kitty_conf_include(kitty_conf_path: Path, theme_name: str) -> str:
        theme_block = f"# BEGIN_KITTY_THEME\n# {theme_name}\ninclude current-theme.conf\n# END_KITTY_THEME\n"
        if not kitty_conf_path.is_file():
            return (
                "# Kitty configuration\n"
                "# Add your custom settings below; globaltheme settings are imported automatically.\n"
                f"{KITTY_INCLUDE_LINE}\n\n{theme_block}"
            )
        existing = kitty_conf_path.read_text(encoding="utf-8")
        if re.search(r"# BEGIN_KITTY_THEME.*?# END_KITTY_THEME\n?", existing, re.DOTALL):
            existing = re.sub(
                r"# BEGIN_KITTY_THEME.*?# END_KITTY_THEME\n?",
                theme_block,
                existing,
                flags=re.DOTALL,
            )
        if not re.search(r"^\s*include\s+globaltheme\.conf\b", existing, re.MULTILINE):
            existing = f"{KITTY_INCLUDE_LINE}\n\n{existing}"
        return existing

    def apply(self, tokens: DesignSystemTokens, dry_run: bool = False) -> PluginResult:
        if not self.is_available():
            return PluginResult(self.name, "skipped", "Kitty not installed")

        kitty_dir = get_xdg_config_home() / "kitty"
        theme_file = kitty_dir / "themes" / f"{tokens.theme_name}.conf"
        current_theme_file = kitty_dir / "current-theme.conf"
        gt_conf = kitty_dir / "globaltheme.conf"
        kitty_conf = kitty_dir / "kitty.conf"

        theme_content = self._build_theme_conf(tokens)
        gt_content = self._build_globaltheme_conf(tokens)
        main_content = self._ensure_kitty_conf_include(kitty_conf, tokens.theme_name)

        if not dry_run:
            atomic_write(theme_file, theme_content)
            atomic_write(current_theme_file, theme_content)
            atomic_write(gt_conf, gt_content)
            atomic_write(kitty_conf, main_content)
            if self.has_cmd("kitten"):
                self.run_quiet(
                    [
                        "kitten",
                        "themes",
                        "--cache-age=-1",
                        "--reload-in=all",
                        "--config-file-name=kitty.conf",
                        tokens.theme_name,
                    ]
                )
            elif self.has_cmd("killall"):
                self.run_quiet(["killall", "-USR1", "kitty"])

        return PluginResult(
            self.name,
            "dry_run" if dry_run else "applied",
            f"Applied Kitty theme '{tokens.theme_name}' via kitten themes & updated current-theme.conf",
            [str(theme_file), str(current_theme_file), str(gt_conf), str(kitty_conf)],
        )
