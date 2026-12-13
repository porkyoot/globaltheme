"""Caelestia wallpaper state and lock-screen QML synchronization helpers."""

from __future__ import annotations

import contextlib
from enum import StrEnum
from pathlib import Path

from PIL import Image

from globaltheme.state import atomic_write


class WallpaperSyncMode(StrEnum):
    """Mode controlling wallpaper state updates for Caelestia."""

    SKIP_EXISTING = "skip_existing"
    FORCE = "force"
    DRY_RUN = "dry_run"


def sync_wallpaper_state(
    state_dir: Path,
    wall_src: Path,
    mode: WallpaperSyncMode = WallpaperSyncMode.SKIP_EXISTING,
) -> list[str]:
    if not wall_src.is_file():
        return []
    wall_dir = state_dir / "wallpaper"
    path_txt = wall_dir / "path.txt"
    link_path = wall_dir / "current"
    thumb_path = wall_dir / "thumbnail.jpg"
    if mode != WallpaperSyncMode.FORCE and (path_txt.is_file() or link_path.exists()):
        return []
    wall_resolved = wall_src.resolve()
    if mode != WallpaperSyncMode.DRY_RUN:
        wall_dir.mkdir(parents=True, exist_ok=True)
        atomic_write(path_txt, str(wall_resolved))
        link_path.unlink(missing_ok=True)
        link_path.symlink_to(wall_resolved)
        with contextlib.suppress(Exception), Image.open(wall_resolved) as img:
            rgb = img.convert("RGB")
            rgb.thumbnail((128, 128), Image.Resampling.NEAREST)
            rgb.save(thumb_path, "JPEG")
    return [str(path_txt), str(link_path)]


def _symlink_entries(src_dir: Path, dst_dir: Path, skip: set[str]) -> None:
    dst_dir.mkdir(parents=True, exist_ok=True)
    for item in src_dir.iterdir():
        if item.name in skip:
            continue
        target = dst_dir / item.name
        if target.is_symlink():
            if target.resolve() == item.resolve():
                continue
            target.unlink()
        elif target.is_file():
            target.unlink()
        elif target.is_dir():
            continue
        target.symlink_to(item)


def _prune_stale_lock_entries(lock_src: Path, lock_dst: Path) -> None:
    if not lock_dst.is_dir():
        return
    for existing in list(lock_dst.rglob("*")):
        if not (existing.is_file() or existing.is_symlink()):
            continue
        rel = existing.relative_to(lock_dst)
        if not (lock_src / rel).exists():
            existing.unlink()


def _sync_lock_qml_entry(qml_file: Path, lock_src: Path, lock_dst: Path) -> None:
    rel = qml_file.relative_to(lock_src)
    dest = lock_dst / rel
    if qml_file.is_dir():
        dest.mkdir(parents=True, exist_ok=True)
        return
    if qml_file.name == "Clock.qml":
        return
    if dest.is_symlink() and dest.resolve() == qml_file.resolve():
        return
    if dest.exists() or dest.is_symlink():
        dest.unlink()
    dest.symlink_to(qml_file)


def sync_lock_clock_qml(cfg_home: Path, dry_run: bool) -> list[str]:
    sys_qs = Path("/etc/xdg/quickshell/caelestia")
    sys_clock = sys_qs / "modules/lock/center/Clock.qml"
    if not sys_clock.is_file():
        return []

    user_qs = cfg_home / "quickshell/caelestia"
    user_clock = user_qs / "modules/lock/center/Clock.qml"
    raw_clock = sys_clock.read_text(encoding="utf-8")
    updated_clock = raw_clock.replace(
        "scale(7 * root.centerScale)",
        "scale(6.2 * root.centerScale)",
    ).replace(
        "scale((Units.twelveHourClock ? 3.8 : 7) * root.centerScale)",
        "scale(3.2 * root.centerScale)",
    )

    if not dry_run:
        _symlink_entries(sys_qs, user_qs, {"modules"})
        _symlink_entries(sys_qs / "modules", user_qs / "modules", {"lock"})
        lock_dst = user_qs / "modules/lock"
        lock_src = sys_qs / "modules/lock"
        _prune_stale_lock_entries(lock_src, lock_dst)
        for qml_file in lock_src.rglob("*"):
            _sync_lock_qml_entry(qml_file, lock_src, lock_dst)
        atomic_write(user_clock, updated_clock)

    return [str(user_clock)]


def _fmt_osc_rgb(hex_str: str) -> str:
    h = hex_str.lstrip("#")[:6].ljust(6, "0")
    return f"rgb:{h[0:2]}/{h[2:4]}/{h[4:6]}"


def build_osc_sequences(c: dict[str, str]) -> str:
    st = "\x1b\\"
    parts = [
        f"\x1b]10;{_fmt_osc_rgb(c['onSurface'])}{st}",
        f"\x1b]11;{_fmt_osc_rgb(c['surface'])}{st}",
        f"\x1b]12;{_fmt_osc_rgb(c['secondary'])}{st}",
        f"\x1b]17;{_fmt_osc_rgb(c['primary'])}{st}",
    ]
    for idx in range(16):
        parts.append(f"\x1b]4;{idx};{_fmt_osc_rgb(c.get(f'term{idx}', '000000'))}{st}")
    parts.append(f"\x1b]4;16;{_fmt_osc_rgb(c['primary'])}{st}")
    parts.append(f"\x1b]4;17;{_fmt_osc_rgb(c['secondary'])}{st}")
    parts.append(f"\x1b]4;18;{_fmt_osc_rgb(c['tertiary'])}{st}")
    return "".join(parts)
