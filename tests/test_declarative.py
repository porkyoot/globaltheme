"""Unit tests for declarative TOML plugin engine."""

from __future__ import annotations

from pathlib import Path

from globaltheme.plugins.declarative import DeclarativeTomlPlugin, expand_target_path, render_token_template
from globaltheme.tokens import DesignSystemTokens


def test_declarative_template_rendering(sample_tokens: DesignSystemTokens, tmp_path: Path) -> None:
    rendered = render_token_template("p={{ #primary }} r={{ shape.small }}", sample_tokens)
    assert f"#{sample_tokens.colours['primary']}" in rendered
    expanded = expand_target_path("{config_dir}/{theme_name}.ini", sample_tokens)
    assert expanded.name == f"{sample_tokens.theme_name}.ini"
    plugin = DeclarativeTomlPlugin(tmp_path / "p.toml", {"plugin": {"name": "p"}, "outputs": []})
    assert plugin.is_available()
