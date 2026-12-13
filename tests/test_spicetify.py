"""Unit tests for the Spicetify theme plugin."""

from __future__ import annotations

from globaltheme.plugins.spicetify import SpicetifyPlugin
from globaltheme.state import get_xdg_config_home
from globaltheme.tokens import DesignSystemTokens


def test_spicetify_plugin_writes_color_ini(sample_tokens: DesignSystemTokens) -> None:
    spice_dir = get_xdg_config_home() / "spicetify"
    spice_dir.mkdir(parents=True, exist_ok=True)
    plugin = SpicetifyPlugin()
    assert plugin.is_available()
    res = plugin.apply(sample_tokens, dry_run=False)
    assert res.status == "applied"
    color_ini = spice_dir / "Themes" / sample_tokens.theme_name / "color.ini"
    assert color_ini.is_file()
    assert f"[{sample_tokens.theme_name}]" in color_ini.read_text(encoding="utf-8")
