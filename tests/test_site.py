"""Tests for the static black-and-white documentation site builder."""

import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

from build_site import build_site  # noqa: E402


class _Inspector(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.links: list[str] = []
        self.forbidden: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in ("img", "script"):
            self.forbidden.append(tag)
        if tag == "a":
            for k, v in attrs:
                if k == "href" and v:
                    self.links.append(v)


def test_build_site_links_markup_and_size(tmp_path: Path) -> None:
    dest = build_site(tmp_path)
    html_files = sorted(dest.glob("*.html"))
    assert len(html_files) == 8

    total_bytes = sum(p.stat().st_size for p in dest.glob("*"))
    assert total_bytes < 250_000

    for page in html_files:
        parser = _Inspector()
        parser.feed(page.read_text(encoding="utf-8"))
        assert not parser.forbidden, (
            f"Forbidden tags in {page.name}: {parser.forbidden}"
        )
        for href in parser.links:
            if href.startswith(("http://", "https://", "#")):
                continue
            target = dest / href
            assert target.exists(), f"Broken link {href} in {page.name}"
