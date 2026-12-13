"""Material Design 3 (M3) Expressive Token & Dimension System."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field

from globaltheme.token_scales import (
    DEFAULT_ELEVATION_FLAGS,
    ElevationFlag,
    ElevationTokens,
    MotionCurveTokens,
    MotionDurationTokens,
    MotionTokens,
    PaddingTokens,
    ShapeTokens,
    SpacingTokens,
)

__all__ = [
    "DEFAULT_ELEVATION_FLAGS",
    "DEFAULT_ENABLED_TARGETS",
    "CursorTokens",
    "DesignSystemTokens",
    "ElevationFlag",
    "ElevationTokens",
    "FontAxisTokens",
    "IconTokens",
    "MotionCurveTokens",
    "MotionDurationTokens",
    "MotionTokens",
    "PaddingTokens",
    "ProfileTokens",
    "SchemeTokens",
    "ShapeTokens",
    "SpacingTokens",
    "TargetToggleConfig",
    "TypographyTokens",
    "WallpaperTokens",
    "tokens_from_dict",
]


@dataclass
class ProfileTokens:
    name: str = "globaltheme"
    mode: str = "dark"  # "dark" | "light" | "auto"


@dataclass
class SchemeTokens:
    source: str = "preset"  # "preset" | "dynamic" | "seed"
    preset: str = "catppuccin"
    flavour: str = "mocha"
    variant: str = "expressive"
    seed_color: str = "c2c1ff"
    contrast_level: float = 0.0


@dataclass
class WallpaperTokens:
    path: str = "/etc/xdg/quickshell/caelestia/assets/wallpaper.webp"
    style: str = "stretched"
    smart_mode: bool = False
    sync_caelestia: bool = False


@dataclass
class CursorTokens:
    theme: str = "Posys-Cursors-Improved-Black"
    size: int = 32


@dataclass
class IconTokens:
    theme_dark: str = "Papirus-Dark"
    theme_light: str = "Papirus-Light"
    sync_papirus_folders: bool = True
    avatar_shape: int = 19
    avatar_shape_name: str = "Cookie 9-Sided"

    def active_theme(self, mode: str) -> str:
        return self.theme_light if mode == "light" else self.theme_dark


@dataclass
class FontAxisTokens:
    wght: int = 400
    wdth: int = 100
    grad: int = 0
    rond: int = 100
    opsz: int = 14


@dataclass
class TypographyTokens:
    scale: float = 1.0
    text_scaling_factor: float = 1.0
    brand_family: str = "Google Sans Flex"
    plain_family: str = "Google Sans Flex"
    ui_family: str = "Rubik"
    mono_family: str = "JetBrainsMono Nerd Font"
    icon_family: str = "Material Symbols Rounded"
    clock_family: str = "Google Sans Flex"
    workspaces_family: str = "Google Sans Flex"
    console_font: str = "lat0-16"
    console_scale: int = 100
    ui_size_pt: int = 11
    mono_size_pt: int = 11
    terminal_size_pt: int = 12
    launcher_size_pt: int = 15
    small: int = 11
    smaller: int = 12
    normal: int = 13
    larger: int = 15
    large: int = 18
    extra_large: int = 28
    display_large: int = 57
    display_medium: int = 45
    display_small: int = 36
    headline_large: int = 32
    headline_medium: int = 28
    headline_small: int = 24
    title_large: int = 22
    title_medium: int = 16
    title_small: int = 14
    body_large: int = 16
    body_medium: int = 14
    body_small: int = 12
    label_large: int = 14
    label_medium: int = 12
    label_small: int = 11
    axes: FontAxisTokens = field(default_factory=FontAxisTokens)

    def scaled(self, value: int | float) -> int:
        return max(6, round(value * self.scale))


_T1 = "caelestia hyprland gtk thunar qt kitty equibop zen wayvr fuzzel"
_T2 = "btop zed micro cava htop nvtop spicetify prismlauncher materialgram astra_airlock limine tty"
DEFAULT_ENABLED_TARGETS = tuple(f"{_T1} {_T2}".split())


@dataclass
class TargetToggleConfig:
    enabled: list[str] = field(default_factory=lambda: list(DEFAULT_ENABLED_TARGETS))
    disabled: list[str] = field(default_factory=list)

    def is_enabled(self, target_name: str) -> bool:
        if target_name in self.disabled:
            return False
        return not self.enabled or target_name in self.enabled


@dataclass
class DesignSystemTokens:
    profile: ProfileTokens = field(default_factory=ProfileTokens)
    scheme: SchemeTokens = field(default_factory=SchemeTokens)
    wallpaper: WallpaperTokens = field(default_factory=WallpaperTokens)
    cursor: CursorTokens = field(default_factory=CursorTokens)
    icons: IconTokens = field(default_factory=IconTokens)
    typography: TypographyTokens = field(default_factory=TypographyTokens)
    shape: ShapeTokens = field(default_factory=ShapeTokens)
    spacing: SpacingTokens = field(default_factory=SpacingTokens)
    padding: PaddingTokens = field(default_factory=PaddingTokens)
    elevation: ElevationTokens = field(default_factory=ElevationTokens)
    motion: MotionTokens = field(default_factory=MotionTokens)
    targets: TargetToggleConfig = field(default_factory=TargetToggleConfig)
    color_overrides: dict[str, str] = field(default_factory=dict)
    colours: dict[str, str] = field(default_factory=dict)
    resolved_mode: str = "dark"

    @property
    def theme_name(self) -> str:
        return self.profile.name

    @property
    def mode(self) -> str:
        return self.resolved_mode

    @property
    def icon_theme(self) -> str:
        return self.icons.active_theme(self.resolved_mode)

    def to_dict(self) -> dict[str, object]:
        result: dict[str, object] = asdict(self)
        result["elevation"] = self.elevation.to_dict()
        return result


def _merge_dataclass(instance: object, data: dict[str, object]) -> None:
    for k, v in data.items():
        if not hasattr(instance, k):
            continue
        current = getattr(instance, k)
        if hasattr(current, "__dataclass_fields__") and isinstance(v, dict):
            _merge_dataclass(current, v)
        else:
            setattr(instance, k, v)


def tokens_from_dict(data: dict[str, object]) -> DesignSystemTokens:
    tokens = DesignSystemTokens()
    _merge_dataclass(tokens, data)
    colors_section = data.get("colors")
    if isinstance(colors_section, dict):
        overrides = colors_section.get("overrides")
        if isinstance(overrides, dict):
            tokens.color_overrides = {str(k): str(v).lstrip("#") for k, v in overrides.items()}
    return tokens
