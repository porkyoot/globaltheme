"""Unit tests for scale, elevation, and motion token dataclasses."""

from __future__ import annotations

from globaltheme.token_scales import ElevationFlag, ElevationTokens, ShapeTokens


def test_elevation_flags_descriptor_and_dict() -> None:
    el = ElevationTokens()
    assert el.blur_enabled is True
    assert el.blur_xray is False
    el.blur_enabled = False
    el.blur_xray = True
    assert ElevationFlag.BLUR_ENABLED not in el.flags
    assert ElevationFlag.BLUR_XRAY in el.flags
    serialized = el.to_dict()
    assert serialized["blur_enabled"] is False
    assert serialized["blur_xray"] is True
    assert ShapeTokens(scale=2.0).scaled(8) == 16
