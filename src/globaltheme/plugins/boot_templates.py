"""Boot-target template builders for Plymouth and Limine."""

from __future__ import annotations

from dataclasses import dataclass

from globaltheme.tokens import DesignSystemTokens


@dataclass(frozen=True)
class LimineRenderSpec:
    """Parameters needed to render a Limine theme configuration block."""

    theme_name: str
    vt_colors: list[str]
    has_wall: bool
    wall_ext: str


def build_plymouth_content(tokens: DesignSystemTokens, tty_pal: dict[str, str]) -> str:
    theme_name = tokens.theme_name
    ty = tokens.typography
    return (
        f"[Plymouth Theme]\nName={theme_name} (M3 Expressive)\n"
        f"Description=Material Design 3 Expressive boot splash ({theme_name})\nModuleName=two-step\n\n"
        f"[two-step]\nFont={ty.plain_family} {ty.scaled(ty.ui_size_pt)}\n"
        f"TitleFont={ty.brand_family} Bold {ty.scaled(ty.title_large)}\n"
        "ImageDir=/usr/share/plymouth/themes/cachyos-bootanimation\n"
        "DialogHorizontalAlignment=.5\nDialogVerticalAlignment=.75\n"
        "TitleHorizontalAlignment=.5\nTitleVerticalAlignment=.382\n"
        "HorizontalAlignment=.5\nVerticalAlignment=.5\n"
        "WatermarkHorizontalAlignment=.5\nWatermarkVerticalAlignment=.96\n"
        "Transition=none\nTransitionDuration=0.0\n"
        f"BackgroundStartColor=0x{tty_pal['background']}\n"
        f"BackgroundEndColor=0x{tty_pal['surfaceContainerLow']}\n"
        f"ProgressBarBackgroundColor=0x{tty_pal['surfaceContainerHighest']}\n"
        f"ProgressBarForegroundColor=0x{tty_pal['primary']}\n"
        "MessageBelowAnimation=true\n\n"
        "[boot-up]\nUseEndAnimation=false\n\n[shutdown]\nUseEndAnimation=false\n\n"
        "[reboot]\nUseEndAnimation=false\n\n[updates]\nSuppressMessages=false\n"
        "ProgressBarShowPercentComplete=true\nUseProgressBar=true\n"
        "Title=Installing System Updates...\nSubTitle=Do not turn off your computer\n\n"
        "[system-upgrade]\nSuppressMessages=false\nProgressBarShowPercentComplete=true\n"
        "UseProgressBar=true\nTitle=Upgrading System...\nSubTitle=Do not turn off your computer\n"
    )


def build_limine_block(tokens: DesignSystemTokens, spec: LimineRenderSpec) -> str:
    pal = tokens.colours
    bg_alpha = "d8" if spec.has_wall else "ff"
    lines = [
        "### BEGIN GLOBALTHEME ###",
        f"# Theme: {spec.theme_name} (Material Design 3 Expressive)",
        f"interface_branding: CachyOS // {spec.theme_name}",
        "interface_branding_color: 4",
        f"term_palette: {';'.join(spec.vt_colors[0:8])}",
        f"term_palette_bright: {';'.join(spec.vt_colors[8:16])}",
        f"term_background: {bg_alpha}{pal['background']}",
        f"term_foreground: {pal['onBackground']}",
        f"term_background_bright: {pal['surfaceContainerHigh']}",
        f"term_foreground_bright: {pal['primary']}",
        f"term_margin: {max(16, tokens.padding.scaled(tokens.padding.large) * 2)}",
    ]
    if spec.has_wall:
        lines.extend(
            [
                f"wallpaper: boot():/themes/{spec.theme_name}/wallpaper{spec.wall_ext}",
                f"wallpaper_style: {tokens.wallpaper.style}",
                f"backdrop: {pal['background']}",
            ]
        )
    lines.append("### END GLOBALTHEME ###\n")
    return "\n".join(lines)
