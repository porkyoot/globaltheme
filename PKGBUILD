# Maintainer: etoile <etoile@localhost>
pkgname=globaltheme
pkgver=1.0.0
pkgrel=6
pkgdesc="Material Design 3 Expressive single source of truth system-wide theme synchronizer (Caelestia, Hyprland, GTK, Thunar, Qt, Kitty, Equibop, Zen, WayVR, Limine, Astra Airlock, TTY/Plymouth)"
arch=('any')
url="https://local/globaltheme"
license=('MIT')
depends=(
    'python'
    'python-pillow'
    'python-materialyoucolor'
)
optdepends=(
    'gum: Interactive TUI dashboard (globaltheme tui)'
    'caelestia-shell: Caelestia desktop shell integration'
    'caelestia-cli: Caelestia scheme and wallpaper integration'
    'astra-airlock: Greetd display manager integration'
    'limine: Bootloader theme integration'
    'plymouth: Boot splash theme integration'
    'papirus-folders: Dynamic Papirus folder accent colors'
    'sass: SCSS compilation for Equibop/Vencord theme'
)
backup=('etc/globaltheme/theme.toml')
install=globaltheme.install
source=()
sha256sums=()

package() {
    local _projdir="${startdir}"
    local _site_packages
    _site_packages="$(/usr/bin/python3 -c 'import site; print(site.getsitepackages()[0])')"

    # 1. Install Python package into system site-packages
    install -d "${pkgdir}${_site_packages}"
    cp -r "${_projdir}/src/globaltheme" "${pkgdir}${_site_packages}/"
    find "${pkgdir}${_site_packages}/globaltheme" -name "__pycache__" -type d -exec rm -rf {} +
    /usr/bin/python3 -m compileall -q -s "${pkgdir}" -p / "${pkgdir}${_site_packages}/globaltheme"

    # 2. Install CLI entrypoint
    install -Dm755 "${_projdir}/bin/globaltheme" "${pkgdir}/usr/bin/globaltheme"

    # 3. Install default M3 Expressive configuration and built-in declarative TOML plugins
    install -Dm644 "${_projdir}/etc/globaltheme/theme.toml" "${pkgdir}/etc/globaltheme/theme.toml"
    install -d "${pkgdir}/etc/globaltheme/plugins"
    for f in "${_projdir}"/etc/globaltheme/plugins/*.toml; do
        [[ -f "$f" ]] && install -Dm644 "$f" "${pkgdir}/etc/globaltheme/plugins/$(basename "$f")"
    done

    # 4. Install Limine post-update hook (runs before 90-limine-enroll-config) & systemd VT palette service
    install -Dm755 "${_projdir}/etc/boot/hooks/post.d/50-globaltheme-limine" \
        "${pkgdir}/etc/boot/hooks/post.d/50-globaltheme-limine"
    install -Dm644 "${_projdir}/etc/systemd/system/globaltheme-vconsole.service" \
        "${pkgdir}/usr/lib/systemd/system/globaltheme-vconsole.service"

    # 5. Install shell completions & documentation
    install -Dm644 "${_projdir}/completions/globaltheme.fish" \
        "${pkgdir}/usr/share/fish/vendor_completions.d/globaltheme.fish"
    install -Dm644 "${_projdir}/README.md" \
        "${pkgdir}/usr/share/doc/${pkgname}/README.md"
}
