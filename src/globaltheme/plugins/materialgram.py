"""Materialgram (Native & Flatpak) Theme Plugin (`materialgram`).

Supports both:
- Native Materialgram (`~/.local/share/materialgram`)
- Flatpak Materialgram (`~/.var/app/io.github.kukuruzka165.materialgram/data/materialgram`)

Generates:
- `themes/<theme_name>.tdesktop-palette`: M3 Expressive Telegram/Materialgram color palette.
- `themes/<theme_name>.tdesktop-theme` and `themes/globaltheme.tdesktop-theme`:
  Packaged `.tdesktop-theme` ZIP archives containing `colors.tdesktop-theme` and `background.jpg`.
- Updates `tdata/editing-theme.tdesktop-palette` when present for live palette reload.
"""

from __future__ import annotations

import contextlib
import io
import zipfile
from dataclasses import dataclass
from pathlib import Path
from typing import NamedTuple

from PIL import Image

from globaltheme.plugins.base import PluginResult, ThemeTargetPlugin, register_plugin
from globaltheme.plugins.materialgram_palette import build_tdesktop_palette
from globaltheme.state import (
    atomic_write,
    get_user_home,
    get_xdg_data_home,
    validate_theme_name,
)
from globaltheme.tokens import DesignSystemTokens

MATERIALGRAM_FLATPAK_ID = "io.github.kukuruzka165.materialgram"


class _RgbTriplet(NamedTuple):
    r: int
    g: int
    b: int


@dataclass(frozen=True)
class _MaterialgramPayload:
    theme_name: str
    palette_text: str
    bg_jpeg: bytes


def _hex_to_rgb(hex_str: str) -> _RgbTriplet:
    clean = hex_str.strip().lstrip("#")[:6].ljust(6, "0")
    val = int(clean, 16)
    return _RgbTriplet((val >> 16) & 0xFF, (val >> 8) & 0xFF, val & 0xFF)


def _render_background_jpeg(tokens: DesignSystemTokens) -> bytes:
    wall_src = Path(tokens.wallpaper.path).expanduser()
    buf = io.BytesIO()
    if wall_src.is_file():
        with contextlib.suppress(Exception), Image.open(wall_src) as img:
            img.convert("RGB").save(buf, format="JPEG", quality=90)
            return buf.getvalue()

    bg_rgb = _hex_to_rgb(tokens.colours.get("background", "002b36"))
    Image.new("RGB", (64, 64), bg_rgb).save(buf, format="JPEG", quality=90)
    return buf.getvalue()


def _write_theme_zip(zip_path: Path, palette_text: str, bg_jpeg: bytes) -> None:
    zip_path.parent.mkdir(parents=True, exist_ok=True)
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("colors.tdesktop-theme", palette_text)
        zf.writestr("background.jpg", bg_jpeg)
    zip_path.write_bytes(buf.getvalue())


def _sync_materialgram_dir(mg_dir: Path, payload: _MaterialgramPayload, dry_run: bool) -> list[str]:
    themes_dir = mg_dir / "themes"
    palette_file = themes_dir / f"{payload.theme_name}.tdesktop-palette"
    named_zip = themes_dir / f"{payload.theme_name}.tdesktop-theme"
    active_zip = themes_dir / "globaltheme.tdesktop-theme"
    editing_palette = mg_dir / "tdata" / "editing-theme.tdesktop-palette"

    if not dry_run:
        atomic_write(palette_file, payload.palette_text)
        _write_theme_zip(named_zip, payload.palette_text, payload.bg_jpeg)
        _write_theme_zip(active_zip, payload.palette_text, payload.bg_jpeg)
        if editing_palette.is_file():
            atomic_write(editing_palette, payload.palette_text)

    written = [str(palette_file), str(named_zip), str(active_zip)]
    if editing_palette.is_file():
        written.append(str(editing_palette))
    return written


@register_plugin
class MaterialgramPlugin(ThemeTargetPlugin):
    name = "materialgram"
    category = "app"
    description = (
        "Materialgram (native + Flatpak) M3 Expressive theme (themes/<theme>.tdesktop-theme & .tdesktop-palette)"
    )
    requires_root = False

    @staticmethod
    def _is_flatpak_materialgram_installed() -> bool:
        return (
            Path(f"/var/lib/flatpak/app/{MATERIALGRAM_FLATPAK_ID}").exists()
            or (get_user_home() / f".local/share/flatpak/app/{MATERIALGRAM_FLATPAK_ID}").exists()
        )

    def _materialgram_dirs(self) -> list[Path]:
        data_home = get_xdg_data_home()
        home = get_user_home()
        targets: list[Path] = []

        native = data_home / "materialgram"
        if native.is_dir() or self.has_cmd("materialgram"):
            targets.append(native)

        flatpak_root = home / f".var/app/{MATERIALGRAM_FLATPAK_ID}"
        flatpak_data = flatpak_root / "data/materialgram"
        if flatpak_root.is_dir() or self._is_flatpak_materialgram_installed():
            targets.append(flatpak_data)

        return targets or [native]

    def is_available(self) -> bool:
        return (
            self.has_cmd("materialgram")
            or self._is_flatpak_materialgram_installed()
            or (get_xdg_data_home() / "materialgram").is_dir()
            or (get_user_home() / f".var/app/{MATERIALGRAM_FLATPAK_ID}").is_dir()
        )

    def apply(self, tokens: DesignSystemTokens, dry_run: bool = False) -> PluginResult:
        if not self.is_available():
            return PluginResult(self.name, "skipped", "Materialgram not installed")

        theme_name = validate_theme_name(tokens.theme_name)
        payload = _MaterialgramPayload(
            theme_name=theme_name,
            palette_text=build_tdesktop_palette(theme_name, tokens.colours),
            bg_jpeg=_render_background_jpeg(tokens) if not dry_run else b"",
        )
        written: list[str] = []
        for mg_dir in self._materialgram_dirs():
            written.extend(_sync_materialgram_dir(mg_dir, payload, dry_run))

        return PluginResult(
            self.name,
            "dry_run" if dry_run else "applied",
            f"Generated Materialgram theme '{theme_name}.tdesktop-theme' & palette",
            written,
        )
