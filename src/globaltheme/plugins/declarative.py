"""Declarative TOML plugin loader and token template renderer."""

from __future__ import annotations

import json
import re
from pathlib import Path

from globaltheme.plugins.base import PluginResult, ThemeTargetPlugin
from globaltheme.state import (
    atomic_write,
    get_user_home,
    get_xdg_config_home,
    get_xdg_data_home,
    get_xdg_state_home,
)
from globaltheme.tokens import DesignSystemTokens


def _resolve_special_placeholder(expr: str, tokens: DesignSystemTokens) -> str | None:
    prefix = expr[0]
    key = expr[1:].strip()
    if prefix == "$":
        if key in tokens.colours:
            return tokens.colours[key]
        if key == "mode":
            return tokens.mode
        if key == "theme_name":
            return tokens.theme_name
    elif prefix == "#" and key in tokens.colours:
        return f"#{tokens.colours[key]}"
    return None


def _resolve_dotted_placeholder(expr: str, token_dict: dict[str, object]) -> str | None:
    curr: object = token_dict
    for part in expr.split("."):
        if isinstance(curr, dict) and part in curr:
            curr = curr[part]
        else:
            return None
    if isinstance(curr, str | int | float | bool):
        return str(curr)
    return json.dumps(curr)


def render_token_template(template_str: str, tokens: DesignSystemTokens) -> str:
    """Render a template string containing `{{ path.to.token }}` or `{{ $colour }}` placeholders."""
    token_dict = tokens.to_dict()
    token_dict["theme_name"] = tokens.theme_name
    token_dict["mode"] = tokens.mode
    token_dict["icon_theme"] = tokens.icon_theme

    def _repl(match: re.Match[str]) -> str:
        expr = match.group(1).strip()
        if expr.startswith(("$", "#")):
            special = _resolve_special_placeholder(expr, tokens)
            if special is not None:
                return special
        resolved = _resolve_dotted_placeholder(expr, token_dict)
        return resolved if resolved is not None else match.group(0)

    return re.sub(r"\{\{\s*([^{}]+?)\s*\}\}", _repl, template_str)


def expand_target_path(raw_path: str, tokens: DesignSystemTokens) -> Path:
    """Expand placeholders and environment variables in plugin file paths."""
    expanded = (
        raw_path.replace("{theme_name}", tokens.theme_name)
        .replace("{mode}", tokens.mode)
        .replace("{config_dir}", str(get_xdg_config_home()))
        .replace("{data_dir}", str(get_xdg_data_home()))
        .replace("{state_dir}", str(get_xdg_state_home()))
        .replace("{home}", str(get_user_home()))
    )
    return Path(expanded).expanduser()


def _as_str_list(raw: object) -> list[str]:
    if not isinstance(raw, list):
        return []
    return [str(item) for item in raw]


def _as_output_list(raw: object) -> list[dict[str, object]]:
    if not isinstance(raw, list):
        return []
    return [item for item in raw if isinstance(item, dict)]


class DeclarativeTomlPlugin(ThemeTargetPlugin):
    """Zero-code plugin loaded from a `.toml` file."""

    def __init__(self, toml_path: Path, spec: dict[str, object]) -> None:
        raw_meta = spec.get("plugin")
        meta: dict[str, object] = raw_meta if isinstance(raw_meta, dict) else {}
        self.toml_path = toml_path
        self.name = str(meta.get("name", toml_path.stem))
        self.category = str(meta.get("category", "app"))
        self.description = str(meta.get("description", f"Declarative plugin from {toml_path.name}"))
        self.requires_root = bool(meta.get("requires_root", False))
        self.detect_commands = _as_str_list(meta.get("detect_commands"))
        self.detect_paths = _as_str_list(meta.get("detect_paths"))
        self.outputs = _as_output_list(spec.get("outputs"))
        self.reload_command = _as_str_list(meta.get("reload_command"))

    def is_available(self) -> bool:
        if not self.detect_commands and not self.detect_paths:
            return True
        if any(self.has_cmd(c) for c in self.detect_commands):
            return True
        cfg_str = str(get_xdg_config_home())
        data_str = str(get_xdg_data_home())
        home_str = str(get_user_home())
        for p in self.detect_paths:
            path = Path(
                p.replace("{config_dir}", cfg_str).replace("{data_dir}", data_str).replace("{home}", home_str)
            ).expanduser()
            if path.exists():
                return True
        return False

    def apply(self, tokens: DesignSystemTokens, dry_run: bool = False) -> PluginResult:
        if not self.is_available():
            return PluginResult(self.name, "skipped", "Target not installed")

        written: list[str] = []
        for out in self.outputs:
            target_file = expand_target_path(str(out["target"]), tokens)
            if "template_file" in out:
                tpath = (self.toml_path.parent / str(out["template_file"])).resolve()
                raw_tpl = tpath.read_text(encoding="utf-8")
            else:
                raw_tpl = str(out.get("template", ""))

            rendered = render_token_template(raw_tpl, tokens)
            if not dry_run:
                atomic_write(target_file, rendered)
            written.append(str(target_file))

        if not dry_run and self.reload_command:
            self.run_quiet(self.reload_command)

        return PluginResult(
            self.name,
            "dry_run" if dry_run else "applied",
            f"Generated {len(written)} file(s) for theme '{tokens.theme_name}'",
            written,
        )
