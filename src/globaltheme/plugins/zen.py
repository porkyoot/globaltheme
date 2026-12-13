"""
Zen Browser Plugin (`zen`).

Supports both Flatpak (`~/.var/app/app.zen_browser.zen/.zen`) and native (`~/.zen`)
Zen Browser profiles via `profiles.ini`.

Non-destructive named theme mechanism:
1. Creates `chrome/themes/<theme_name>-chrome.css` and `chrome/themes/<theme_name>-content.css`
   mapping M3 Expressive color tokens, border radius (`--zen-border-radius`), and
   typography to Zen Browser's native `--zen-*` custom properties.
2. Injects a bounded `@import "themes/<theme_name>-chrome.css";` header at the top of
   `chrome/userChrome.css` and `chrome/userContent.css`, preserving all existing user rules!
3. Updates a bounded `// BEGIN GLOBALTHEME` block in `user.js` to enable custom stylesheets,
   dark/light theme mode, and M3 fonts.
"""

from __future__ import annotations

import configparser
import logging
from pathlib import Path

from globaltheme.plugins.base import PluginResult, ThemeTargetPlugin, register_plugin
from globaltheme.plugins.zen_templates import (
    build_chrome_css,
    build_content_css,
    inject_css_import,
    update_user_js,
)
from globaltheme.state import atomic_write, get_user_home
from globaltheme.tokens import DesignSystemTokens

logger = logging.getLogger(__name__)


def _resolve_profile_section(root: Path, cp: configparser.ConfigParser, sec: str) -> Path | None:
    if not (sec.startswith("Profile") and cp.has_option(sec, "Path")):
        return None
    rel = cp.get(sec, "Path")
    is_rel = cp.get(sec, "IsRelative", fallback="1") == "1"
    prof_dir = (root / rel) if is_rel else Path(rel)
    return prof_dir if prof_dir.is_dir() else None


@register_plugin
class ZenBrowserPlugin(ThemeTargetPlugin):
    name = "zen"
    category = "app"
    description = "Zen Browser (Flatpak + native) M3 Expressive chrome/themes/<theme>-*.css & user.js"

    @staticmethod
    def _zen_roots() -> list[Path]:
        home = get_user_home()
        return [cand for cand in (home / ".var/app/app.zen_browser.zen/.zen", home / ".zen") if cand.is_dir()]

    @staticmethod
    def _parse_profiles_ini(root: Path, ini: Path) -> list[Path]:
        if not ini.is_file():
            return []
        cp = configparser.ConfigParser(interpolation=None)
        try:
            cp.read(ini, encoding="utf-8")
        except (OSError, configparser.Error) as exc:
            logger.debug("Skipping unreadable profiles.ini %s: %s", ini, exc)
            return []
        found: list[Path] = []
        for sec in cp.sections():
            prof_dir = _resolve_profile_section(root, cp, sec)
            if prof_dir is not None and prof_dir not in found:
                found.append(prof_dir)
        return found

    @staticmethod
    def _fallback_scan_profiles(root: Path) -> list[Path]:
        return [
            sub
            for sub in sorted(root.iterdir())
            if sub.is_dir() and ("Default" in sub.name or (sub / "prefs.js").is_file())
        ]

    def _discover_profiles(self) -> list[Path]:
        profiles: list[Path] = []
        for root in self._zen_roots():
            ini_profiles = self._parse_profiles_ini(root, root / "profiles.ini")
            for p in ini_profiles or self._fallback_scan_profiles(root):
                if p not in profiles:
                    profiles.append(p)
        return profiles

    def is_available(self) -> bool:
        return (
            bool(self._zen_roots())
            or self.has_cmd("zen-browser")
            or Path("/var/lib/flatpak/app/app.zen_browser.zen").exists()
        )

    def apply(self, tokens: DesignSystemTokens, dry_run: bool = False) -> PluginResult:
        if not self.is_available():
            return PluginResult(self.name, "skipped", "Zen Browser not installed")

        profiles = self._discover_profiles()
        if not profiles:
            return PluginResult(self.name, "skipped", "No Zen Browser profiles found")

        chrome_css = build_chrome_css(tokens)
        content_css = build_content_css(tokens)
        written: list[str] = []

        for prof in profiles:
            chrome_dir = prof / "chrome"
            themes_dir = chrome_dir / "themes"
            named_chrome = themes_dir / f"{tokens.theme_name}-chrome.css"
            named_content = themes_dir / f"{tokens.theme_name}-content.css"
            user_chrome = chrome_dir / "userChrome.css"
            user_content = chrome_dir / "userContent.css"
            user_js = prof / "user.js"

            uc_text = inject_css_import(user_chrome, f"themes/{tokens.theme_name}-chrome.css")
            ucont_text = inject_css_import(user_content, f"themes/{tokens.theme_name}-content.css")
            ujs_text = update_user_js(user_js, tokens)

            if not dry_run:
                atomic_write(named_chrome, chrome_css)
                atomic_write(named_content, content_css)
                atomic_write(user_chrome, uc_text)
                atomic_write(user_content, ucont_text)
                atomic_write(user_js, ujs_text)

            written.extend(
                [
                    str(named_chrome),
                    str(named_content),
                    str(user_chrome),
                    str(user_content),
                    str(user_js),
                ]
            )

        return PluginResult(
            self.name,
            "dry_run" if dry_run else "applied",
            f"Synced Zen Browser theme '{tokens.theme_name}' across {len(profiles)} profile(s)",
            written,
        )
