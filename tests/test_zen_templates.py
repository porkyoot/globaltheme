"""Unit tests for Zen Browser CSS and user.js template builders."""

from __future__ import annotations

from pathlib import Path

from globaltheme.plugins.zen_templates import (
    build_chrome_css,
    build_content_css,
    inject_css_import,
    update_user_js,
)
from globaltheme.tokens import DesignSystemTokens


def test_zen_templates_build_and_inject(sample_tokens: DesignSystemTokens, tmp_path: Path) -> None:
    assert "--zen-primary-color:" in build_chrome_css(sample_tokens)
    assert "--in-content-page-background:" in build_content_css(sample_tokens)
    css_file = tmp_path / "userChrome.css"
    assert "themes/a.css" in inject_css_import(css_file, "themes/a.css")
    js_file = tmp_path / "user.js"
    assert "zen.theme.accent-color" in update_user_js(js_file, sample_tokens)
