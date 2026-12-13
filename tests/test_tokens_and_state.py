"""Tests for tokens, presets, palette generation, serializer, and state management."""

from __future__ import annotations

from pathlib import Path

import pytest
from PIL import Image

from globaltheme.palette import (
    CAELESTIA_SCHEMES_DIR,
    PaletteOptions,
    extract_seed_from_image,
    generate_m3_palette,
    hct_to_hex,
    hex_to_hct,
    list_presets,
    populate_tokens_palette,
    read_preset_file,
    resolve_palette_for_mode,
)
from globaltheme.serializer import format_toml
from globaltheme.state import (
    atomic_write,
    atomic_write_json,
    get_user_config_dir,
    get_user_config_path,
    get_user_home,
    get_user_plugins_dir,
    get_user_state_dir,
    get_xdg_config_home,
    get_xdg_data_home,
    get_xdg_state_home,
    load_tokens,
    save_resolved_state,
    save_tokens,
    theme_lock,
    validate_hex_color,
    validate_theme_name,
)
from globaltheme.tokens import DesignSystemTokens, tokens_from_dict


def test_tokens_scaling() -> None:
    tokens = DesignSystemTokens()
    tokens.typography.scale = 1.2
    tokens.shape.scale = 1.5
    tokens.spacing.scale = 2.0
    tokens.padding.scale = 0.5

    assert tokens.typography.scaled(10) == 12
    assert tokens.shape.scaled(10) == 15
    assert tokens.shape.scaled(9999) == 9999
    assert tokens.spacing.scaled(8) == 16
    assert tokens.padding.scaled(16) == 8


def test_tokens_helpers() -> None:
    tokens = DesignSystemTokens()
    assert tokens.theme_name == "globaltheme"
    assert tokens.mode == "dark"
    assert tokens.icon_theme == "Papirus-Dark"
    tokens.resolved_mode = "light"
    assert tokens.icon_theme == "Papirus-Light"
    assert tokens.targets.is_enabled("kitty")
    tokens.targets.disabled.append("kitty")
    assert not tokens.targets.is_enabled("kitty")
    assert "profile" in tokens.to_dict()


def test_tokens_from_dict_and_serializer() -> None:
    raw = {
        "profile": {"name": "nordic", "mode": "light"},
        "colors": {"overrides": {"primary": "#ff0055"}},
        "unknown_section": {"foo": "bar"},
    }
    tokens = tokens_from_dict(raw)
    assert tokens.profile.name == "nordic"
    assert tokens.profile.mode == "light"
    assert tokens.color_overrides["primary"] == "ff0055"

    toml_str = format_toml(tokens)
    assert 'name = "nordic"' in toml_str
    assert 'primary = "ff0055"' in toml_str


def test_hct_and_preset_reading(tmp_path: Path) -> None:
    hct = hex_to_hct("#cba6f7")
    assert len(hct_to_hex(hct)) == 6
    assert len(hct_to_hex(hex_to_hct("fff"))) == 6
    assert isinstance(list_presets(), dict)
    assert list_presets(tmp_path / "nonexistent") == {}

    preset_file = CAELESTIA_SCHEMES_DIR / "catppuccin" / "mocha" / "dark.txt"
    if preset_file.is_file():
        assert "background" in read_preset_file(preset_file)
    custom_preset = tmp_path / "scheme.txt"
    custom_preset.write_text("background 1e1e2e # comment\nprimary cba6f7\n", encoding="utf-8")
    assert read_preset_file(custom_preset)["background"] == "1e1e2e"


def test_m3_palette_and_image_seed(tmp_path: Path) -> None:
    pal_dark = generate_m3_palette("cba6f7", PaletteOptions(mode="dark", variant="expressive"))
    pal_light = generate_m3_palette("cba6f7", PaletteOptions(mode="light", variant="tonalspot", flavour="hard"))
    pal_mono = generate_m3_palette("cba6f7", PaletteOptions(mode="dark", variant="monochrome"))
    pal_neutral = generate_m3_palette("cba6f7", PaletteOptions(mode="dark", variant="neutral", flavour="hard"))
    assert pal_dark["background"] != pal_light["background"]
    assert "term0" in pal_mono and "rosewater" in pal_neutral

    img_path = tmp_path / "wall.png"
    Image.new("RGB", (32, 32), color="#5078dc").save(img_path)
    seed_hct, auto_mode = extract_seed_from_image(img_path)
    assert len(hct_to_hex(seed_hct)) == 6
    assert auto_mode in {"dark", "light"}


def test_populate_tokens_palette_modes(tmp_path: Path) -> None:
    img_path = tmp_path / "bright.png"
    Image.new("RGB", (16, 16), color="#f5f5fa").save(img_path)

    tokens = DesignSystemTokens()
    tokens.profile.mode = "auto"
    tokens.scheme.source = "dynamic"
    tokens.wallpaper.path = str(img_path)
    tokens.color_overrides = {"primary": "#112233"}
    populate_tokens_palette(tokens)
    assert tokens.resolved_mode == "light"
    assert tokens.colours["primary"] == "112233"

    tokens.wallpaper.path = str(tmp_path / "missing.png")
    populate_tokens_palette(tokens)
    tokens.scheme.source = "seed"
    tokens.profile.mode = "dark"
    populate_tokens_palette(tokens)
    assert tokens.resolved_mode == "dark"
    assert resolve_palette_for_mode(tokens, "light")["background"] != tokens.colours["background"]


def test_state_paths_and_validation(isolated_env: Path) -> None:
    _ = isolated_env
    assert get_user_home().exists() and get_xdg_config_home().exists()
    assert get_xdg_data_home().exists() and get_xdg_state_home().exists()
    assert get_user_config_dir().name == "globaltheme"
    assert get_user_plugins_dir().name == "plugins"
    assert get_user_state_dir().name == "globaltheme"
    assert validate_theme_name("my_theme-1") == "my_theme-1"
    assert validate_hex_color("#AABBCC") == "aabbcc"
    with pytest.raises(ValueError):
        validate_theme_name("../bad")
    with pytest.raises(ValueError):
        validate_hex_color("not-a-hex")


def test_state_atomic_io_and_persistence(isolated_env: Path) -> None:
    _ = isolated_env
    target_txt = get_xdg_config_home() / "test" / "hello.txt"
    atomic_write(target_txt, "hello world\n")
    assert target_txt.read_text(encoding="utf-8") == "hello world\n"

    target_json = get_xdg_config_home() / "test" / "data.json"
    atomic_write_json(target_json, {"k": "v"})
    assert '"k": "v"' in target_json.read_text(encoding="utf-8")

    tokens = load_tokens()
    assert get_user_config_path().exists()
    tokens.profile.name = "custom-global"
    reloaded = load_tokens(save_tokens(tokens))
    assert reloaded.profile.name == "custom-global"
    assert save_resolved_state(reloaded).exists()
    with theme_lock():
        pass
