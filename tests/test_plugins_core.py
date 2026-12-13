"""Tests for plugin base architecture and core desktop/GUI target plugins."""

from __future__ import annotations

import tomllib
from pathlib import Path

import pytest

from globaltheme.plugins import (
    DeclarativeTomlPlugin,
    discover_plugins,
    expand_target_path,
    get_registered_plugins,
    render_token_template,
)
from globaltheme.plugins.caelestia import CaelestiaPlugin
from globaltheme.plugins.equibop import EquibopPlugin
from globaltheme.plugins.gtk import GtkPlugin
from globaltheme.plugins.hyprland import HyprlandPlugin
from globaltheme.plugins.kitty import KittyPlugin
from globaltheme.plugins.qt import QtPlugin
from globaltheme.plugins.thunar import ThunarPlugin
from globaltheme.plugins.wayvr import WayVRPlugin
from globaltheme.plugins.zen import ZenBrowserPlugin
from globaltheme.state import get_user_home, get_xdg_config_home, get_xdg_data_home
from globaltheme.tokens import DesignSystemTokens


def test_plugin_discovery_and_templates(sample_tokens: DesignSystemTokens) -> None:
    plugins = discover_plugins()
    assert len(plugins) >= 20
    assert "kitty" in get_registered_plugins()

    rendered = render_token_template(
        "bg={{ #background }} c={{ $primary }} m={{ $mode }} n={{ $theme_name }} r={{ shape.medium }} f={{ typography.mono_family }}",
        sample_tokens,
    )
    assert sample_tokens.colours["background"] in rendered
    exp_path = expand_target_path("{config_dir}/test/{theme_name}.conf", sample_tokens)
    assert exp_path.name == f"{sample_tokens.theme_name}.conf"


def test_declarative_toml_and_ext_py_plugin(
    sample_tokens: DesignSystemTokens,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    toml_path = get_xdg_config_home() / "globaltheme" / "plugins" / "custom_app.toml"
    toml_path.parent.mkdir(parents=True, exist_ok=True)
    raw_toml = """
[plugin]
name = "custom_app"
category = "custom"
description = "Custom declarative app"
detect_paths = ["{config_dir}"]
reload_command = ["true"]

[[outputs]]
target = "{config_dir}/custom_app/{theme_name}.conf"
template = "bg={{ #background }} font={{ typography.mono_family }}"
""".lstrip()
    toml_path.write_text(raw_toml, encoding="utf-8")
    decl = DeclarativeTomlPlugin(toml_path, tomllib.loads(raw_toml))
    assert decl.is_available() and decl.run_quiet(["true"])
    assert not decl.run_quiet(["nonexistent_binary_xyz_123"])
    monkeypatch.setattr(decl, "run_quiet", lambda *_a, **_kw: True)
    assert decl.apply(sample_tokens, dry_run=True).status == "dry_run"
    assert decl.apply(sample_tokens, dry_run=False).status == "applied"
    assert decl.doctor(sample_tokens)

    ext_py = toml_path.parent / "ext_sample.py"
    ext_py.write_text(
        "from globaltheme.plugins import ThemeTargetPlugin, PluginResult, register_plugin\n"
        "@register_plugin\n"
        "class ExtSample(ThemeTargetPlugin):\n"
        "    name = 'ext_sample'\n"
        "    def is_available(self): return True\n"
        "    def apply(self, tokens, dry_run=False): return PluginResult(self.name, 'applied')\n",
        encoding="utf-8",
    )
    assert "ext_sample" in discover_plugins()


def test_caelestia_and_hyprland_plugins(
    sample_tokens: DesignSystemTokens,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    wp = tmp_path / "wall.png"
    wp.write_bytes(b"fake-image")
    sample_tokens.wallpaper.path = str(wp)

    caelestia = CaelestiaPlugin()
    monkeypatch.setattr(caelestia, "is_available", lambda: True)
    monkeypatch.setattr(caelestia, "has_cmd", lambda _c: False)
    res_c = caelestia.apply(sample_tokens, dry_run=False)
    assert res_c.status == "applied" and len(res_c.written_files) >= 5
    seq_file = next(Path(p) for p in res_c.written_files if p.endswith("sequences.txt"))
    seq_txt = seq_file.read_text(encoding="utf-8")
    assert "\x1b]4;16;rgb:" in seq_txt and "\x1b]4;17;rgb:" in seq_txt and "\x1b]4;18;rgb:" in seq_txt

    # Changing wallpaper externally in Caelestia must not be overwritten on subsequent syncs
    wp2 = tmp_path / "user-picked.png"
    wp2.write_bytes(b"user-wallpaper")
    wall_path_txt = next(Path(p) for p in res_c.written_files if p.endswith("path.txt"))
    wall_path_txt.write_text(str(wp2), encoding="utf-8")
    caelestia.apply(sample_tokens, dry_run=False)
    assert wall_path_txt.read_text(encoding="utf-8") == str(wp2)

    # Opt-in sync_caelestia = True forces overwrite
    sample_tokens.wallpaper.sync_caelestia = True
    caelestia.apply(sample_tokens, dry_run=False)
    assert wall_path_txt.read_text(encoding="utf-8") == str(wp.resolve())
    sample_tokens.wallpaper.sync_caelestia = False

    hypr = HyprlandPlugin()
    (get_xdg_config_home() / "hypr").mkdir(parents=True, exist_ok=True)
    vars_path = get_xdg_config_home() / "caelestia" / "hypr-vars.lua"
    vars_path.parent.mkdir(parents=True, exist_ok=True)
    vars_path.write_text("return {\n    existingKey = 1,\n}\n", encoding="utf-8")
    monkeypatch.setattr(hypr, "is_available", lambda: True)
    monkeypatch.setattr(hypr, "has_cmd", lambda _c: True)
    monkeypatch.setattr(hypr, "run_quiet", lambda *_a, **_kw: True)
    assert hypr.apply(sample_tokens, dry_run=False).status == "applied"
    assert hypr.apply(sample_tokens, dry_run=False).status == "applied"


def test_gtk_thunar_and_qt_plugins(
    sample_tokens: DesignSystemTokens,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    gtk = GtkPlugin()
    monkeypatch.setattr(gtk, "has_cmd", lambda _c: True)
    monkeypatch.setattr(gtk, "run_quiet", lambda *_a, **_kw: True)
    assert gtk.apply(sample_tokens, dry_run=False).status == "applied"
    assert gtk.apply(sample_tokens, dry_run=False).status == "applied"
    theme_dir = get_xdg_data_home() / "themes" / sample_tokens.theme_name
    assert (theme_dir / "gtk-4.0" / "gtk.css").exists()

    thunar = ThunarPlugin()
    monkeypatch.setattr(thunar, "is_available", lambda: True)
    assert thunar.apply(sample_tokens, dry_run=False).status == "applied"
    assert thunar.doctor(sample_tokens)

    qt = QtPlugin()
    (get_xdg_config_home() / "qtengine").mkdir(parents=True, exist_ok=True)
    monkeypatch.setattr(qt, "is_available", lambda: True)
    assert qt.apply(sample_tokens, dry_run=False).status == "applied"
    assert (get_xdg_config_home() / "kdeglobals").exists()


def test_kitty_and_equibop_plugins(
    sample_tokens: DesignSystemTokens,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    kitty = KittyPlugin()
    monkeypatch.setattr(kitty, "is_available", lambda: True)
    monkeypatch.setattr(kitty, "has_cmd", lambda _c: False)
    assert kitty.apply(sample_tokens, dry_run=False).status == "applied"
    kitty_theme = get_xdg_config_home() / "kitty" / "themes" / f"{sample_tokens.theme_name}.conf"
    assert kitty_theme.exists()
    kitty_conf_text = kitty_theme.read_text(encoding="utf-8")
    assert f"color16 #{sample_tokens.colours['primary']}" in kitty_conf_text
    assert f"color17 #{sample_tokens.colours['secondary']}" in kitty_conf_text
    assert f"color18 #{sample_tokens.colours['tertiary']}" in kitty_conf_text

    equibop = EquibopPlugin()
    eq_settings = get_xdg_config_home() / "equibop" / "settings"
    eq_settings.mkdir(parents=True, exist_ok=True)
    (eq_settings / "settings.json").write_text('{"enabledThemes": ["other.css"]}', encoding="utf-8")
    assert equibop.apply(sample_tokens, dry_run=False).status == "applied"
    assert equibop.doctor(sample_tokens)


def test_zen_and_wayvr_plugins(sample_tokens: DesignSystemTokens) -> None:
    zen = ZenBrowserPlugin()
    zen_root = get_user_home() / ".zen"
    zen_prof = zen_root / "abcd.Default"
    zen_prof.mkdir(parents=True, exist_ok=True)
    (zen_root / "profiles.ini").write_text(
        "[Profile0]\nPath=abcd.Default\nIsRelative=1\nDefault=1\n",
        encoding="utf-8",
    )
    assert zen.apply(sample_tokens, dry_run=False).status == "applied"
    assert zen.apply(sample_tokens, dry_run=False).status == "applied"
    assert zen.doctor(sample_tokens)

    wayvr = WayVRPlugin()
    (get_xdg_config_home() / "wlxoverlay").mkdir(parents=True, exist_ok=True)
    assert wayvr.apply(sample_tokens, dry_run=False).status == "applied"
    assert (get_xdg_config_home() / "wayvr" / "themes" / f"{sample_tokens.theme_name}.yaml").exists()
    assert wayvr.doctor(sample_tokens)
