"""Unit tests for ANSI status/doctor/plugins reporting."""

from __future__ import annotations

import pytest

from globaltheme.reporter import cmd_plugins, cmd_status
from globaltheme.tokens import DesignSystemTokens


def test_reporter_outputs_json(sample_tokens: DesignSystemTokens, capsys: pytest.CaptureFixture[str]) -> None:
    assert cmd_status(sample_tokens, as_json=True) == 0
    assert sample_tokens.theme_name in capsys.readouterr().out
    assert cmd_plugins(sample_tokens, as_json=True) == 0
    assert "kitty" in capsys.readouterr().out
