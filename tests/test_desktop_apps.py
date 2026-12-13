"""Unit tests for Fuzzel and Zed desktop application plugins."""

from __future__ import annotations

from globaltheme.plugins.desktop_apps import FuzzelPlugin, ZedPlugin
from globaltheme.state import get_xdg_config_home
from globaltheme.tokens import DesignSystemTokens


def test_fuzzel_and_zed_dry_run(sample_tokens: DesignSystemTokens) -> None:
    (get_xdg_config_home() / "fuzzel").mkdir(parents=True, exist_ok=True)
    (get_xdg_config_home() / "zed").mkdir(parents=True, exist_ok=True)
    assert FuzzelPlugin().apply(sample_tokens, dry_run=True).status == "dry_run"
    assert ZedPlugin().apply(sample_tokens, dry_run=True).status == "dry_run"
