"""Unit tests for interactive Charm `gum` TUI helpers."""

from __future__ import annotations

import pytest

from globaltheme.tokens import DesignSystemTokens
from globaltheme.tui import cmd_tui


def test_cmd_tui_returns_error_without_gum(
    sample_tokens: DesignSystemTokens,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr("shutil.which", lambda _cmd: None)
    assert cmd_tui(sample_tokens, lambda _t: None) == 1
