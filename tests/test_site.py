"""Tests for the static docs site and live Pyodide playground builder."""

import html
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

from build_site import (  # noqa: E402
    PLAYGROUND_EXAMPLES,
    PYODIDE_VERSION,
    build_site,
    render_example_html,
)

from termtint.core import COLORS, STYLES  # noqa: E402
from termtint.theme import DEFAULT_THEME  # noqa: E402

SITE_TOTAL_BUDGET_BYTES = 145_000  # Measured 120,139 B (incl. wheel) + ~20%
SITE_JS_BUDGET_BYTES = 14_500  # Measured 12,054 B + ~20%
ALLOWED_PYODIDE_URL = f"https://cdn.jsdelivr.net/pyodide/v{PYODIDE_VERSION}/full/"
URL_RE = re.compile(r"https?://[^\s'\"`<>)]+")

EXPECTED_PAGES = (
    "index.html",
    "try.html",
    "colors.html",
    "api.html",
    "changelog.html",
    "migration.html",
    "security.html",
)
JS_ALLOWED_PAGES = {"index.html", "try.html"}


class _Inspector(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.links: list[str] = []
        self.forbidden: list[str] = []
        self.external_assets: list[str] = []
        self.scripts: list[str] = []
        self.inline_script: bool = False
        self._in_script: bool = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = dict(attrs)
        if tag == "img":
            self.forbidden.append(tag)
        if tag == "script":
            self._in_script = True
            src = attr_map.get("src") or ""
            if src:
                self.scripts.append(src)
            else:
                self.inline_script = True
        if tag == "link":
            href = attr_map.get("href") or ""
            if href.startswith(("http://", "https://", "//")):
                self.external_assets.append(href)
        if tag == "a":
            href = attr_map.get("href") or ""
            if href:
                self.links.append(href)

    def handle_data(self, data: str) -> None:
        if self._in_script and data.strip():
            self.inline_script = True

    def handle_endtag(self, tag: str) -> None:
        if tag == "script":
            self._in_script = False


def test_build_site_links_markup_and_size(tmp_path: Path) -> None:
    dest = build_site(tmp_path)
    html_files = sorted(p.name for p in dest.glob("*.html"))
    assert tuple(html_files) == tuple(sorted(EXPECTED_PAGES))

    total_bytes = sum(p.stat().st_size for p in dest.rglob("*") if p.is_file())
    assert total_bytes <= SITE_TOTAL_BUDGET_BYTES, (
        f"Site is {total_bytes} bytes (budget {SITE_TOTAL_BUDGET_BYTES})"
    )

    js_files = sorted((dest / "assets").glob("*.js"))
    assert [p.name for p in js_files] == ["playground-worker.js", "playground.js"]
    js_bytes = sum(p.stat().st_size for p in js_files)
    assert js_bytes <= SITE_JS_BUDGET_BYTES, (
        f"Site JS is {js_bytes} bytes (budget {SITE_JS_BUDGET_BYTES})"
    )

    for name in html_files:
        raw = (dest / name).read_text(encoding="utf-8")
        assert "https://cdn.jsdelivr.net" not in raw, (
            f"External CDN URL leaked into HTML page {name}"
        )
        parser = _Inspector()
        parser.feed(raw)
        assert not parser.forbidden, f"Forbidden tags in {name}: {parser.forbidden}"
        assert not parser.inline_script, f"Inline <script> not allowed in {name}"
        assert not parser.external_assets, (
            f"External assets in {name}: {parser.external_assets}"
        )
        if name in JS_ALLOWED_PAGES:
            assert parser.scripts == ["assets/playground.js"], (
                f"Unexpected scripts in {name}: {parser.scripts}"
            )
            assert (dest / "assets/playground.js").exists()
        else:
            assert not parser.scripts, f"Unexpected scripts on {name}: {parser.scripts}"
        for href in parser.links:
            if href.startswith(("http://", "https://", "#")):
                continue
            target = dest / href
            assert target.exists(), f"Broken link {href} in {name}"


def test_playground_js_safety_and_external_url_isolation(tmp_path: Path) -> None:
    dest = build_site(tmp_path)
    pg_js = (dest / "assets" / "playground.js").read_text(encoding="utf-8")
    worker_js = (dest / "assets" / "playground-worker.js").read_text(encoding="utf-8")

    for name, src in (("playground.js", pg_js), ("playground-worker.js", worker_js)):
        assert "eval(" not in src, f"eval() forbidden in {name}"
        assert "new Function" not in src, f"new Function forbidden in {name}"
        assert "document.write" not in src, f"document.write forbidden in {name}"

    assert not URL_RE.findall(pg_js), "External URLs forbidden in playground.js"
    worker_urls = URL_RE.findall(worker_js)
    assert worker_urls == [ALLOWED_PYODIDE_URL], (
        f"Unexpected external URLs in playground-worker.js: {worker_urls}"
    )


def test_playground_static_fallbacks_match_library(tmp_path: Path) -> None:
    dest = build_site(tmp_path)
    try_html = (dest / "try.html").read_text(encoding="utf-8")
    index_html = (dest / "index.html").read_text(encoding="utf-8")

    for ex_id, label, code in PLAYGROUND_EXAMPLES:
        assert f'data-id="{ex_id}"' in try_html
        assert f'data-label="{html.escape(label)}"' in try_html
        assert html.escape(code.rstrip()) in try_html
        expected_out = render_example_html(code, strict=True)
        assert f'<pre class="terminal pg-output">{expected_out}</pre>' in try_html

    first_id, _, first_code = PLAYGROUND_EXAMPLES[0]
    assert f'data-id="{first_id}"' in index_html
    assert render_example_html(first_code, strict=True) in index_html


def test_colors_page_lists_all_colors_styles_and_roles(tmp_path: Path) -> None:
    dest = build_site(tmp_path)
    content = (dest / "colors.html").read_text(encoding="utf-8")
    for name in COLORS:
        assert f"<code>{name}</code>" in content, f"Missing color {name}"
    for style in STYLES:
        assert f"<code>{style}</code>" in content, f"Missing style {style}"
    for role in DEFAULT_THEME._roles:
        assert f"<code>{role}</code>" in content, f"Missing role {role}"
    assert "256-Color Grid" in content
    assert "True-Color RGB Gradient" in content
