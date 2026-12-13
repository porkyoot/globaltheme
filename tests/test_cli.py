"""Unit tests for CLI subcommand dispatch."""

from __future__ import annotations

from globaltheme.cli import main
from globaltheme.state import save_tokens
from globaltheme.tokens import DesignSystemTokens


def test_cli_get_elevation_returns_json(sample_tokens: DesignSystemTokens) -> None:
    save_tokens(sample_tokens)
    assert main(["get", "elevation"]) == 0
    assert main(["get", "profile.name"]) == 0
