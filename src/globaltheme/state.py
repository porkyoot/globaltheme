"""State, Configuration, Atomic File I/O, and Security Validation for globaltheme.

Provides:
- Atomic file writes (temp file + fsync + os.replace)
- Advisory file locking (fcntl.flock) to prevent concurrent theme corruption
- Strict input validation (theme names, hex colors, safe paths)
- TOML loading and saving of DesignSystemTokens
"""

from __future__ import annotations

import fcntl
import json
import logging
import os
import re
import tempfile
import tomllib
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

from globaltheme.palette import populate_tokens_palette
from globaltheme.serializer import format_toml
from globaltheme.tokens import DesignSystemTokens, tokens_from_dict

logger = logging.getLogger(__name__)

__all__ = [
    "SYSTEM_CONFIG_PATH",
    "SYSTEM_PLUGINS_DIR",
    "atomic_write",
    "atomic_write_json",
    "format_toml",
    "get_user_config_dir",
    "get_user_config_path",
    "get_user_home",
    "get_user_plugins_dir",
    "get_user_state_dir",
    "get_xdg_config_home",
    "get_xdg_data_home",
    "get_xdg_state_home",
    "load_tokens",
    "save_resolved_state",
    "save_tokens",
    "theme_lock",
    "validate_hex_color",
    "validate_theme_name",
]

_SAFE_NAME_RE = re.compile(r"^[a-zA-Z0-9][a-zA-Z0-9._-]{0,63}$")
_SAFE_HEX_RE = re.compile(r"^#?[0-9a-fA-F]{6}([0-9a-fA-F]{2})?$")

SYSTEM_CONFIG_PATH = Path("/etc/globaltheme/theme.toml")
SYSTEM_PLUGINS_DIR = Path("/etc/globaltheme/plugins")


def get_user_home() -> Path:
    return Path(os.environ.get("HOME", str(Path.home())))


def get_xdg_config_home() -> Path:
    return Path(os.environ.get("XDG_CONFIG_HOME", str(get_user_home() / ".config")))


def get_xdg_data_home() -> Path:
    return Path(os.environ.get("XDG_DATA_HOME", str(get_user_home() / ".local/share")))


def get_xdg_state_home() -> Path:
    return Path(os.environ.get("XDG_STATE_HOME", str(get_user_home() / ".local/state")))


def get_user_config_dir() -> Path:
    return get_xdg_config_home() / "globaltheme"


def get_user_config_path() -> Path:
    return get_user_config_dir() / "theme.toml"


def get_user_plugins_dir() -> Path:
    return get_user_config_dir() / "plugins"


def get_user_state_dir() -> Path:
    return get_xdg_state_home() / "globaltheme"


def _get_resolved_state_path() -> Path:
    return get_user_state_dir() / "resolved-tokens.json"


def validate_theme_name(name: str) -> str:
    if not _SAFE_NAME_RE.match(name):
        raise ValueError(f"Invalid theme name '{name}': must match {_SAFE_NAME_RE.pattern}")
    return name


def validate_hex_color(color: str) -> str:
    if not _SAFE_HEX_RE.match(color):
        raise ValueError(f"Invalid hex color '{color}': expected 6 or 8 hex digits")
    return color.lstrip("#").lower()


def atomic_write(path: Path, content: str, mode: int = 0o644) -> None:
    """Atomically write text content to path via a sibling temporary file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(
        prefix=f".{path.name}.",
        suffix=".tmp",
        dir=str(path.parent),
        text=True,
    )
    tmp_path = Path(tmp_name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(content)
            f.flush()
            os.fsync(f.fileno())
        os.chmod(tmp_path, mode)
        os.replace(tmp_path, path)
    except BaseException:
        tmp_path.unlink(missing_ok=True)
        raise


def atomic_write_json(path: Path, data: object, indent: int = 4, mode: int = 0o644) -> None:
    atomic_write(path, json.dumps(data, indent=indent) + "\n", mode=mode)


@contextmanager
def theme_lock() -> Iterator[None]:
    """Acquire an exclusive lock across theme sync invocations."""
    state_dir = get_user_state_dir()
    state_dir.mkdir(parents=True, exist_ok=True)
    lock_path = state_dir / "sync.lock"
    with open(lock_path, "w", encoding="utf-8") as lock_fd:
        fcntl.flock(lock_fd.fileno(), fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(lock_fd.fileno(), fcntl.LOCK_UN)


def _deep_merge(base: dict[str, object], override: dict[str, object]) -> dict[str, object]:
    merged: dict[str, object] = dict(base)
    for k, v in override.items():
        existing = merged.get(k)
        if isinstance(existing, dict) and isinstance(v, dict):
            merged[k] = _deep_merge(existing, v)
        else:
            merged[k] = v
    return merged


def _read_toml_safe(path: Path) -> dict[str, object]:
    if not path.is_file():
        return {}
    try:
        return tomllib.loads(path.read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError) as exc:
        logger.warning("Ignoring unreadable TOML config %s: %s", path, exc)
        return {}


def load_tokens(config_path: Path | None = None, ensure_user_config: bool = True) -> DesignSystemTokens:
    """Load and merge system and user TOML configuration and resolve M3 palette."""
    if config_path is not None:
        raw_data = _read_toml_safe(config_path)
    else:
        raw_data = _read_toml_safe(SYSTEM_CONFIG_PATH)
        user_cfg = get_user_config_path()
        if user_cfg.is_file():
            raw_data = _deep_merge(raw_data, _read_toml_safe(user_cfg))
        elif ensure_user_config:
            save_tokens(tokens_from_dict(raw_data), user_cfg)

    tokens = tokens_from_dict(raw_data)
    validate_theme_name(tokens.profile.name)
    populate_tokens_palette(tokens)
    return tokens


def save_tokens(tokens: DesignSystemTokens, path: Path | None = None) -> Path:
    """Validate and atomically write DesignSystemTokens to TOML."""
    validate_theme_name(tokens.profile.name)
    target_path = path or get_user_config_path()
    atomic_write(target_path, format_toml(tokens))
    return target_path


def save_resolved_state(tokens: DesignSystemTokens) -> Path:
    """Save the fully resolved tokens + palette JSON for fast inspection."""
    populate_tokens_palette(tokens)
    state_path = _get_resolved_state_path()
    atomic_write_json(state_path, tokens.to_dict())
    return state_path
