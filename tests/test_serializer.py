"""Unit tests for TOML serializer."""

from __future__ import annotations

import tomllib

from globaltheme.serializer import format_toml
from globaltheme.tokens import DesignSystemTokens


def test_format_toml_round_trips() -> None:
    tokens = DesignSystemTokens()
    tokens.profile.name = "solarized"
    tokens.color_overrides["accent"] = "268bd2"
    rendered = format_toml(tokens)
    parsed = tomllib.loads(rendered)
    assert parsed["profile"]["name"] == "solarized"
    assert parsed["elevation"]["blur_enabled"] is True
    assert parsed["colors"]["overrides"]["accent"] == "268bd2"
