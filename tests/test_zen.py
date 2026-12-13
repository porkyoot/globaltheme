"""Unit tests for Zen Browser plugin."""

from __future__ import annotations

from globaltheme.plugins.zen import ZenBrowserPlugin
from globaltheme.state import get_user_home
from globaltheme.tokens import DesignSystemTokens


def test_zen_dry_run(sample_tokens: DesignSystemTokens) -> None:
    zen_root = get_user_home() / ".zen"
    (zen_root / "prof.Default").mkdir(parents=True, exist_ok=True)
    res = ZenBrowserPlugin().apply(sample_tokens, dry_run=True)
    assert res.status == "dry_run"
    assert any(p.endswith("user.js") for p in res.written_files)
