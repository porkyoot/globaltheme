# globaltheme

**Single Source of Truth for Material Design 3 (M3) Expressive System-Wide Theming on Linux.**

`globaltheme` synchronizes colors, typography, shape/rounding, spacing, padding, elevation/opacity/blur/shadow, motion physics, cursors, icons, and wallpapers across your entire Linux system — from early-boot kernel VT, Plymouth, Limine bootloader, and Astra Airlock (`greetd`) to Hyprland, Caelestia Shell, GTK 3/4, Thunar, Qt 5/6 (`qtengine` & `kdeglobals`), Kitty, Equibop (native & Flatpak), Zen Browser (Flatpak & native), Prism Launcher (native & Flatpak), Materialgram (native & Flatpak), WayVR (`wlx-overlay-s`), and desktop/TUI companion apps.

## Key Design Principles

1. **Non-Destructive Named Themes**: Never overwrites a target tool's `default` theme. Instead, creates a dedicated theme matching `profile.name` (default: `globaltheme`) in every tool and points the tool's config to it.
2. **Material Design 3 Expressive Token Hierarchy**:
   - **Color (`scheme`)**: Full HCT dynamic extraction from wallpaper (`materialyoucolor` + `Pillow`), hex seeds, or Caelestia presets across all 9 M3 variants (`expressive`, `tonalspot`, `vibrant`, `fidelity`, `content`, `neutral`, `monochrome`, `rainbow`, `fruitsalad`) and contrast levels (`-1.0` to `+1.0`).
   - **Typography (`typography`)**: Brand/display, plain/UI, monospace, icon, clock, and console fonts + M3 Expressive variable font axes (`wght`, `wdth`, `grad`, `rond`, `opsz`) and typescale roles.
   - **Shape (`shape`)**: 10-step corner rounding scale (`none` to `full`) + squircle power.
   - **Layout (`spacing`, `padding`, `elevation`)**: Spatial gaps, container padding, 6-level M3 tonal elevation, window/terminal opacity, compositor blur, and drop shadows.
   - **Motion (`motion`)**: M3 Expressive spatial & effects spring-approximated cubic-bezier curves and duration tokens.
3. **Highly Modular Plugin Architecture**:
   - **Python Plugins**: Subclass `ThemeTargetPlugin` and decorate with `@register_plugin` in `src/globaltheme/plugins/`, `/etc/globaltheme/plugins/`, or `~/.config/globaltheme/plugins/`.
   - **Zero-Code Declarative TOML Plugins**: Drop a `<tool>.toml` file into `/etc/globaltheme/plugins/` or `~/.config/globaltheme/plugins/` (or scaffold one via `globaltheme new-plugin <tool> --type toml`).
4. **Unprivileged Execution & Atomic File I/O**:
   - All user-space files are written atomically (`tempfile` + `fsync` + `os.replace`) under an advisory `flock`.
   - Boot/greeter targets (`limine`, `astra_airlock`, `tty`) are staged safely in `~/.local/state/globaltheme/system-stage/` with no privileged helper or `sudoers` escalation.

## Usage (with `uv` or system CLI)

```bash
# Show current M3 Expressive tokens, palette swatches, and plugin status
globaltheme status

# Synchronize all enabled targets
globaltheme sync

# Launch interactive Charm Gum TUI
globaltheme tui

# Switch M3 variant, mode, or wallpaper
globaltheme scheme --variant expressive --mode dark
globaltheme wallpaper /path/to/wallpaper.png

# Scaffold a new modular plugin (e.g. for a future XR or Wayland app)
globaltheme new-plugin myapp --type toml
globaltheme new-plugin myapp --type py

# Run diagnostics across all targets
globaltheme doctor
```
