"""Unit tests for terminal monitor plugins (btop, micro, cava, htop)."""

from __future__ import annotations

from globaltheme.plugins.terminal_monitors import BtopPlugin, CavaPlugin, HtopPlugin, MicroPlugin
from globaltheme.state import get_xdg_config_home
from globaltheme.tokens import DesignSystemTokens


def test_terminal_monitors_dry_run(sample_tokens: DesignSystemTokens) -> None:
    cfg = get_xdg_config_home()
    for name in ["btop", "micro", "cava", "htop"]:
        (cfg / name).mkdir(parents=True, exist_ok=True)
    assert BtopPlugin().apply(sample_tokens, dry_run=True).status == "dry_run"
    assert MicroPlugin().apply(sample_tokens, dry_run=True).status == "dry_run"
    assert CavaPlugin().apply(sample_tokens, dry_run=True).status == "dry_run"
    assert HtopPlugin().apply(sample_tokens, dry_run=True).status == "dry_run"
