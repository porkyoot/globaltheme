"""Material Design 3 (M3) Expressive scale, elevation, and motion token dataclasses."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum


class ElevationFlag(StrEnum):
    """Feature flags controlling transparency, blur, and shadow behavior."""

    TRANSPARENCY_ENABLED = "transparency_enabled"
    BLUR_ENABLED = "blur_enabled"
    BLUR_POPUPS = "blur_popups"
    BLUR_INPUT_METHODS = "blur_input_methods"
    BLUR_SPECIAL_WS = "blur_special_ws"
    BLUR_XRAY = "blur_xray"
    SHADOW_ENABLED = "shadow_enabled"


DEFAULT_ELEVATION_FLAGS: frozenset[ElevationFlag] = frozenset(
    {
        ElevationFlag.TRANSPARENCY_ENABLED,
        ElevationFlag.BLUR_ENABLED,
        ElevationFlag.BLUR_POPUPS,
        ElevationFlag.BLUR_INPUT_METHODS,
        ElevationFlag.SHADOW_ENABLED,
    }
)


class _ElevationFlagDescriptor:
    def __init__(self, flag: ElevationFlag) -> None:
        self._flag = flag

    def __get__(self, instance: ElevationTokens | None, owner: type[ElevationTokens] | None = None) -> bool:
        if instance is None:
            return False
        return self._flag in instance.flags

    def __set__(self, instance: ElevationTokens, value: bool) -> None:
        if value:
            instance.flags.add(self._flag)
        else:
            instance.flags.discard(self._flag)


@dataclass
class ShapeTokens:
    scale: float = 1.0
    none: int = 0
    extra_small: int = 4
    small: int = 8
    medium: int = 12
    large: int = 16
    large_increased: int = 20
    extra_large: int = 28
    extra_large_increased: int = 32
    extra_extra_large: int = 48
    full: int = 9999
    window_rounding: int = 15
    window_rounding_power: int = 2

    def scaled(self, value: int) -> int:
        return 9999 if value >= 9999 else max(0, round(value * self.scale))


@dataclass
class SpacingTokens:
    scale: float = 1.0
    extra_small: int = 4
    small: int = 8
    medium: int = 12
    large: int = 16
    large_increased: int = 24
    extra_large: int = 32
    extra_large_increased: int = 40
    extra_extra_large: int = 56
    window_gaps_in: int = 5
    window_gaps_out: int = 10
    single_window_gaps_out: int = 20
    workspace_gaps: int = 20
    border_width: int = 1

    def scaled(self, value: int) -> int:
        return max(0, round(value * self.scale))


@dataclass
class PaddingTokens:
    scale: float = 1.0
    extra_small: int = 4
    small: int = 8
    medium: int = 12
    large: int = 16
    large_increased: int = 20
    extra_large: int = 28
    extra_large_increased: int = 32
    extra_extra_large: int = 48
    terminal_padding: int = 16

    def scaled(self, value: int) -> int:
        return max(0, round(value * self.scale))


@dataclass
class ElevationTokens:
    level0: int = 0
    level1: int = 1
    level2: int = 3
    level3: int = 6
    level4: int = 8
    level5: int = 12
    transparency_base: float = 0.85
    transparency_layers: float = 0.40
    window_opacity: float = 0.95
    terminal_opacity: float = 0.88
    blur_size: int = 8
    blur_passes: int = 2
    shadow_range: int = 15
    shadow_render_power: int = 4
    flags: set[ElevationFlag] = field(default_factory=lambda: set(DEFAULT_ELEVATION_FLAGS))

    transparency_enabled = _ElevationFlagDescriptor(ElevationFlag.TRANSPARENCY_ENABLED)
    blur_enabled = _ElevationFlagDescriptor(ElevationFlag.BLUR_ENABLED)
    blur_popups = _ElevationFlagDescriptor(ElevationFlag.BLUR_POPUPS)
    blur_input_methods = _ElevationFlagDescriptor(ElevationFlag.BLUR_INPUT_METHODS)
    blur_special_ws = _ElevationFlagDescriptor(ElevationFlag.BLUR_SPECIAL_WS)
    blur_xray = _ElevationFlagDescriptor(ElevationFlag.BLUR_XRAY)
    shadow_enabled = _ElevationFlagDescriptor(ElevationFlag.SHADOW_ENABLED)

    def to_dict(self) -> dict[str, object]:
        data: dict[str, object] = {
            "level0": self.level0,
            "level1": self.level1,
            "level2": self.level2,
            "level3": self.level3,
            "level4": self.level4,
            "level5": self.level5,
            "transparency_base": self.transparency_base,
            "transparency_layers": self.transparency_layers,
            "window_opacity": self.window_opacity,
            "terminal_opacity": self.terminal_opacity,
            "blur_size": self.blur_size,
            "blur_passes": self.blur_passes,
            "shadow_range": self.shadow_range,
            "shadow_render_power": self.shadow_render_power,
        }
        for flag in ElevationFlag:
            data[flag.value] = flag in self.flags
        return data


def _curve(*pts: float) -> list[float]:
    return list(pts)


@dataclass
class MotionCurveTokens:
    emphasized: list[float] = field(
        default_factory=lambda: _curve(0.05, 0.0, 0.133, 0.06, 0.166, 0.4, 0.208, 0.82, 0.25, 1.0, 1.0, 1.0)
    )
    emphasized_accel: list[float] = field(default_factory=lambda: _curve(0.3, 0.0, 0.8, 0.15))
    emphasized_decel: list[float] = field(default_factory=lambda: _curve(0.05, 0.7, 0.1, 1.0))
    standard: list[float] = field(default_factory=lambda: _curve(0.2, 0.0, 0.0, 1.0))
    standard_accel: list[float] = field(default_factory=lambda: _curve(0.3, 0.0, 1.0, 1.0))
    standard_decel: list[float] = field(default_factory=lambda: _curve(0.0, 0.0, 0.0, 1.0))
    expressive_fast_spatial: list[float] = field(default_factory=lambda: _curve(0.42, 1.67, 0.21, 0.90))
    expressive_default_spatial: list[float] = field(default_factory=lambda: _curve(0.38, 1.21, 0.22, 1.00))
    expressive_slow_spatial: list[float] = field(default_factory=lambda: _curve(0.39, 1.29, 0.35, 0.98))
    expressive_fast_effects: list[float] = field(default_factory=lambda: _curve(0.31, 0.94, 0.34, 1.00))
    expressive_default_effects: list[float] = field(default_factory=lambda: _curve(0.34, 0.80, 0.34, 1.00))
    expressive_slow_effects: list[float] = field(default_factory=lambda: _curve(0.34, 0.88, 0.34, 1.00))


@dataclass
class MotionDurationTokens:
    scale: float = 1.0
    small: int = 200
    normal: int = 400
    large: int = 600
    extra_large: int = 1000
    expressive_fast_spatial: int = 350
    expressive_default_spatial: int = 500
    expressive_slow_spatial: int = 650
    expressive_fast_effects: int = 150
    expressive_default_effects: int = 200
    expressive_slow_effects: int = 300


@dataclass
class MotionTokens:
    deform_scale: float = 1.0
    curves: MotionCurveTokens = field(default_factory=MotionCurveTokens)
    durations: MotionDurationTokens = field(default_factory=MotionDurationTokens)
