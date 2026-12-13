# Fish shell completions for globaltheme
complete -c globaltheme -f

set -l subcommands sync status get set scheme wallpaper font cursor icons size plugins new-plugin doctor tui

complete -c globaltheme -n "not __fish_seen_subcommand_from $subcommands" -a sync -d "Synchronize all enabled targets with the global theme"
complete -c globaltheme -n "not __fish_seen_subcommand_from $subcommands" -a status -d "Display current design tokens, M3 palette, and plugins"
complete -c globaltheme -n "not __fish_seen_subcommand_from $subcommands" -a get -d "Get a design token value by dot-path"
complete -c globaltheme -n "not __fish_seen_subcommand_from $subcommands" -a set -d "Set one or more design tokens by dot-path"
complete -c globaltheme -n "not __fish_seen_subcommand_from $subcommands" -a scheme -d "Configure Material Design 3 Expressive color scheme"
complete -c globaltheme -n "not __fish_seen_subcommand_from $subcommands" -a wallpaper -d "Set system wallpaper and sync M3 Expressive colors"
complete -c globaltheme -n "not __fish_seen_subcommand_from $subcommands" -a font -d "Set system-wide typography families and sizes"
complete -c globaltheme -n "not __fish_seen_subcommand_from $subcommands" -a cursor -d "Set system-wide cursor theme and size"
complete -c globaltheme -n "not __fish_seen_subcommand_from $subcommands" -a icons -d "Set system-wide icon theme and folder color"
complete -c globaltheme -n "not __fish_seen_subcommand_from $subcommands" -a size -d "Adjust M3 Expressive shape/rounding, spacing, padding, and opacity"
complete -c globaltheme -n "not __fish_seen_subcommand_from $subcommands" -a plugins -d "List all registered target plugins"
complete -c globaltheme -n "not __fish_seen_subcommand_from $subcommands" -a new-plugin -d "Scaffold a new modular plugin (TOML or Python)"
complete -c globaltheme -n "not __fish_seen_subcommand_from $subcommands" -a doctor -d "Run health checks on all themed applications"
complete -c globaltheme -n "not __fish_seen_subcommand_from $subcommands" -a tui -d "Launch interactive Charm Gum TUI"

complete -c globaltheme -n "__fish_seen_subcommand_from scheme" -s m -l mode -a "dark light" -d "Color mode"
complete -c globaltheme -n "__fish_seen_subcommand_from scheme" -s v -l variant -a "expressive tonalspot vibrant fidelity content neutral monochrome rainbow fruitsalad" -d "M3 Variant"
complete -c globaltheme -n "__fish_seen_subcommand_from scheme" -s s -l source -a "wallpaper seed preset" -d "Seed source"
complete -c globaltheme -n "__fish_seen_subcommand_from sync" -s t -l target -a "caelestia hyprland gtk thunar qt kitty equibop zen wayvr limine astra_airlock tty fuzzel btop zed micro cava spicetify prismlauncher materialgram nvtop" -d "Specific target plugin"
complete -c globaltheme -n "__fish_seen_subcommand_from sync" -l user-only -d "Skip system/root targets"
complete -c globaltheme -n "__fish_seen_subcommand_from sync" -l dry-run -d "Preview without writing"
