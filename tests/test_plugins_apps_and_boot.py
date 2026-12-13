"""Tests for desktop apps, terminal monitors, boot targets, and Astra Airlock plugins."""

from __future__ import annotations

import os
from pathlib import Path

import pytest

from globaltheme.plugins.astra_airlock import AstraAirlockPlugin
from globaltheme.plugins.boot_targets import (
    LiminePlugin,
    RgbColor,
    TTYBootPlugin,
    _write_pts_node,
    build_vt_16_colors,
    get_stage_dir,
    hex_to_rgb_tuple,
)
from globaltheme.plugins.desktop_apps import FuzzelPlugin, SpicetifyPlugin, ZedPlugin
from globaltheme.plugins.materialgram import MaterialgramPlugin
from globaltheme.plugins.prismlauncher import PrismLauncherPlugin, _resolve_icon_theme
from globaltheme.plugins.terminal_monitors import (
    BtopPlugin,
    CavaPlugin,
    HtopPlugin,
    MicroPlugin,
)
from globaltheme.state import get_xdg_config_home, get_xdg_data_home
from globaltheme.tokens import DesignSystemTokens


def test_desktop_apps_plugins(
    sample_tokens: DesignSystemTokens,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    fuzzel = FuzzelPlugin()
    fuzz_dir = get_xdg_config_home() / "fuzzel"
    fuzz_dir.mkdir(parents=True, exist_ok=True)
    (fuzz_dir / "fuzzel.ini").write_text("[main]\nterminal=kitty\n", encoding="utf-8")
    monkeypatch.setattr(fuzzel, "is_available", lambda: True)
    assert fuzzel.apply(sample_tokens, dry_run=False).status == "applied"
    assert fuzzel.apply(sample_tokens, dry_run=False).status == "applied"

    zed = ZedPlugin()
    zed_dir = get_xdg_config_home() / "zed"
    zed_dir.mkdir(parents=True, exist_ok=True)
    (zed_dir / "settings.json").write_text('{"vim_mode": true}\n', encoding="utf-8")
    assert zed.apply(sample_tokens, dry_run=False).status == "applied"

    spicetify = SpicetifyPlugin()
    spice_dir = get_xdg_config_home() / "spicetify"
    spice_dir.mkdir(parents=True, exist_ok=True)
    (spice_dir / "config-xpui.ini").write_text(
        "[Setting]\ncurrent_theme = Default\ncolor_scheme = base\n",
        encoding="utf-8",
    )
    assert spicetify.apply(sample_tokens, dry_run=False).status == "applied"


def test_prism_and_materialgram_plugins(
    sample_tokens: DesignSystemTokens,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    prism = PrismLauncherPlugin()
    monkeypatch.setattr(prism, "_is_flatpak_installed", lambda: False)
    monkeypatch.setattr(prism, "has_cmd", lambda _c: False)
    assert not prism.is_available()
    assert prism.apply(sample_tokens, dry_run=False).status == "skipped"

    prism_dir = get_xdg_data_home() / "PrismLauncher"
    prism_dir.mkdir(parents=True, exist_ok=True)
    (prism_dir / "prismlauncher.cfg").write_text(
        "[General]\nApplicationTheme=system\nConfigVersion=1.3\nIconTheme=pe_light\n",
        encoding="utf-8",
    )
    assert prism.is_available()
    assert prism.apply(sample_tokens, dry_run=False).status == "applied"
    assert (prism_dir / "themes" / sample_tokens.theme_name / "theme.json").is_file()
    assert f"ApplicationTheme={sample_tokens.theme_name}" in (prism_dir / "prismlauncher.cfg").read_text(
        encoding="utf-8"
    )
    assert _resolve_icon_theme("breeze_dark", "light") == "breeze_light"
    assert _resolve_icon_theme("custom_icons", "dark") is None

    mg = MaterialgramPlugin()
    monkeypatch.setattr(mg, "_is_flatpak_materialgram_installed", lambda: False)
    monkeypatch.setattr(mg, "has_cmd", lambda _c: False)
    assert not mg.is_available()
    assert mg.apply(sample_tokens, dry_run=False).status == "skipped"

    mg_dir = get_xdg_data_home() / "materialgram"
    (mg_dir / "tdata").mkdir(parents=True, exist_ok=True)
    (mg_dir / "tdata" / "editing-theme.tdesktop-palette").write_text("", encoding="utf-8")
    assert mg.is_available()
    assert mg.apply(sample_tokens, dry_run=False).status == "applied"
    assert (mg_dir / "themes" / f"{sample_tokens.theme_name}.tdesktop-theme").is_file()
    assert (mg_dir / "themes" / f"{sample_tokens.theme_name}.tdesktop-palette").is_file()
    assert "windowBg:" in (mg_dir / "tdata" / "editing-theme.tdesktop-palette").read_text(encoding="utf-8")


def test_terminal_monitor_plugins(
    sample_tokens: DesignSystemTokens,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    btop = BtopPlugin()
    btop_dir = get_xdg_config_home() / "btop"
    btop_dir.mkdir(parents=True, exist_ok=True)
    (btop_dir / "btop.conf").write_text('color_theme = "Default"\n', encoding="utf-8")
    assert btop.apply(sample_tokens, dry_run=False).status == "applied"

    micro = MicroPlugin()
    micro_dir = get_xdg_config_home() / "micro"
    micro_dir.mkdir(parents=True, exist_ok=True)
    (micro_dir / "settings.json").write_text('{"tabsize": 4}\n', encoding="utf-8")
    assert micro.apply(sample_tokens, dry_run=False).status == "applied"

    cava = CavaPlugin()
    monkeypatch.setattr(cava, "is_available", lambda: True)
    cava_dir = get_xdg_config_home() / "cava"
    cava_dir.mkdir(parents=True, exist_ok=True)
    (cava_dir / "config").write_text("[color]\ngradient = 0\n", encoding="utf-8")
    assert cava.apply(sample_tokens, dry_run=False).status == "applied"

    htop = HtopPlugin()
    monkeypatch.setattr(htop, "is_available", lambda: True)
    (get_xdg_config_home() / "htop").mkdir(parents=True, exist_ok=True)
    assert htop.apply(sample_tokens, dry_run=False).status == "applied"


def test_boot_helper_utilities(
    sample_tokens: DesignSystemTokens,
    tmp_path: Path,
) -> None:
    assert hex_to_rgb_tuple("ff8000") == RgbColor(255, 128, 0)
    assert len(build_vt_16_colors(sample_tokens.colours)) == 16
    assert get_stage_dir().name == "system-stage"

    pts_node = tmp_path / "0"
    pts_node.write_bytes(b"")
    assert _write_pts_node(pts_node, os.getuid(), b"seq")
    assert not _write_pts_node(tmp_path / "ptmx", os.getuid(), b"seq")
    assert not _write_pts_node(pts_node, os.getuid() + 9999, b"seq")


def test_boot_and_astra_airlock_plugins(
    sample_tokens: DesignSystemTokens,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    wp = tmp_path / "wall.png"
    wp.write_bytes(b"png-bytes")
    sample_tokens.wallpaper.path = str(wp)

    tty = TTYBootPlugin()
    assert tty.apply(sample_tokens, dry_run=False).status == "applied"
    assert tty.doctor(sample_tokens)

    limine = LiminePlugin()
    monkeypatch.setattr(limine, "is_available", lambda: True)
    assert limine.apply(sample_tokens, dry_run=False).status == "applied"

    astra = AstraAirlockPlugin()
    monkeypatch.setattr(astra, "is_available", lambda: True)
    assert astra.apply(sample_tokens, dry_run=False).status == "applied"
