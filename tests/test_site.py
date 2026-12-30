"""Tests for the static black-and-white documentation site builder."""

import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

from build_site import build_site  # noqa: E402

from termtint.core import COLORS, STYLES  # noqa: E402
from termtint.theme import DEFAULT_THEME  # noqa: E402

SITE_BUDGET_BYTES = 64_000  # Measured 53,242 B + ~20% margin
EXPECTED_PAGES = (
    "index.html",
    "colors.html",
    "api.html",
    "changelog.html",
    "migration.html",
    "security.html",
)


class _Inspector(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.links: list[str] = []
        self.forbidden: list[str] = []
        self.external_assets: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in ("img", "script"):
            self.forbidden.append(tag)
        attr_map = dict(attrs)
        if tag == "link":
            href = attr_map.get("href") or ""
            if href.startswith(("http://", "https://", "//")):
                self.external_assets.append(href)
        if tag == "a":
            href = attr_map.get("href") or ""
            if href:
                self.links.append(href)


def test_build_site_links_markup_and_size(tmp_path: Path) -> None:
    dest = build_site(tmp_path)
    html_files = sorted(p.name for p in dest.glob("*.html"))
    assert tuple(html_files) == tuple(sorted(EXPECTED_PAGES))

    total_bytes = sum(p.stat().st_size for p in dest.glob("*"))
    assert total_bytes <= SITE_BUDGET_BYTES, (
        f"Site is {total_bytes} bytes (budget {SITE_BUDGET_BYTES})"
    )

    for name in html_files:
        parser = _Inspector()
        parser.feed((dest / name).read_text(encoding="utf-8"))
        assert not parser.forbidden, f"Forbidden tags in {name}: {parser.forbidden}"
        assert not parser.external_assets, (
            f"External assets in {name}: {parser.external_assets}"
        )
        for href in parser.links:
            if href.startswith(("http://", "https://", "#")):
                continue
            target = dest / href
            assert target.exists(), f"Broken link {href} in {name}"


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
