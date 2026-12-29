"""Build the static black-and-white TermTint docs site into ``site/``."""

import html
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

import termtint  # noqa: E402
from termtint import (  # noqa: E402
    Style,
    colored,
    enable_color,
    reset_color_state,
    styled,
)
from termtint.ansi import ansi_to_html  # noqa: E402
from termtint.core import COLORS, STYLES  # noqa: E402
from termtint.theme import DEFAULT_THEME  # noqa: E402

NAV = (
    ("index.html", "Home"),
    ("install.html", "Install"),
    ("quickstart.html", "Quickstart"),
    ("api.html", "API"),
    ("guides.html", "Guides"),
    ("changelog.html", "Changelog"),
    ("migration.html", "Migration"),
    ("security.html", "Security"),
)

STYLE_CSS = """\
:root { color-scheme: dark light; }
body {
  background: #fff; color: #000;
  font: 15px/1.6 ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
  max-width: 820px; margin: 0 auto; padding: 24px 16px;
}
nav { border-bottom: 1px solid #000; padding-bottom: 10px; margin-bottom: 24px; }
nav a { color: #000; margin-right: 14px; text-decoration: none; }
nav a:hover, nav a.active { text-decoration: underline; font-weight: bold; }
h1, h2 { border-bottom: 1px solid #000; padding-bottom: 4px; }
pre, code { background: #f4f4f4; padding: 2px 4px; }
pre { padding: 12px; overflow-x: auto; border: 1px solid #000; }
pre.terminal { background: #000; color: #fff; border: 1px solid #000; }
table { border-collapse: collapse; width: 100%; margin: 12px 0; }
th, td { border: 1px solid #000; padding: 6px 8px; text-align: left; }
footer {
  border-top: 1px solid #000; margin-top: 32px;
  padding-top: 12px; font-size: 13px;
}
"""


def _page(title: str, active: str, body: str) -> str:
    parts = []
    for href, label in NAV:
        cls = ' class="active"' if href == active else ""
        parts.append(f'<a href="{href}"{cls}>{label}</a>')
    links = " ".join(parts)
    return (
        "<!DOCTYPE html>\n"
        '<html lang="en">\n<head>\n'
        '<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width,initial-scale=1">\n'
        f"<title>{html.escape(title)} — TermTint</title>\n"
        '<link rel="stylesheet" href="style.css">\n'
        "</head>\n<body>\n"
        f"<nav>{links}</nav>\n"
        f"<main>\n{body}\n</main>\n"
        f"<footer>TermTint {html.escape(termtint.__version__)} — "
        "zero runtime dependencies, MIT license.</footer>\n"
        "</body>\n</html>\n"
    )


def _terminal_demo() -> str:
    enable_color()
    try:
        lines = [
            colored("PASS  ", "bright_green", style="bold") + "unit tests (220+)",
            colored("WARN  ", "bright_yellow", style="bold") + "fallback to 256-color",
            colored("ERROR ", "bright_red", style="bold") + "missing config file",
            styled("BRAND ", color="#66aaff", style="bold") + "TermTint terminal demo",
            "Styles: " + " ".join(styled(s, style=s) for s in sorted(STYLES)),
            "Theme:  "
            + " ".join(styled(r, theme=r) for r in sorted(DEFAULT_THEME._roles)),
        ]
    finally:
        reset_color_state()
    return "\n".join(ansi_to_html(line) for line in lines)


def _md_pre(path: Path) -> str:
    return f"<pre>{html.escape(path.read_text(encoding='utf-8'))}</pre>"


def _api_html() -> str:
    rows = "\n".join(
        f"<tr><td><code>{html.escape(name)}</code></td>"
        f"<td>{html.escape(type(getattr(termtint, name)).__name__)}</td></tr>"
        for name in termtint.__all__
    )
    colors = ", ".join(f"<code>{c}</code>" for c in sorted(COLORS))
    styles = ", ".join(f"<code>{s}</code>" for s in sorted(STYLES))
    return (
        "<h1>API Reference</h1>\n"
        f"<p>Version: <code>{html.escape(termtint.__version__)}</code></p>\n"
        "<h2>Core Exports (<code>termtint.__all__</code>)</h2>\n"
        f"<table><tr><th>Name</th><th>Type</th></tr>\n{rows}</table>\n"
        f"<h2>Colors</h2><p>{colors}</p>\n"
        f"<h2>Styles</h2><p>{styles}</p>\n"
        "<h2>Optional Lazy Modules</h2>\n"
        "<ul>"
        "<li><code>termtint.ansi</code> — tokenize, wrap, truncate, justify, html</li>"
        "<li><code>termtint.stream</code> — ANSI-aware stream wrapper</li>"
        "<li><code>termtint.cursor</code> — TTY-safe cursor control</li>"
        "<li><code>termtint.progress</code> — minimal ProgressBar &amp; Spinner</li>"
        "<li><code>termtint.logging</code> — ColorFormatter (fields &amp; JSON)</li>"
        "<li><code>termtint.themegen</code> — WCAG-checked theme generator</li>"
        "<li><code>termtint.agent</code> — CI &amp; AI-agent detection</li>"
        "</ul>"
    )


def build_site(out_dir: Path | None = None) -> Path:
    """Generate the complete static site into ``out_dir`` (default: ``site/``)."""
    dest = out_dir if out_dir is not None else ROOT / "site"
    dest.mkdir(parents=True, exist_ok=True)
    (dest / "style.css").write_text(STYLE_CSS, encoding="utf-8")

    demo_html = _terminal_demo()
    _ = Style  # exported check

    pages: dict[str, tuple[str, str]] = {
        "index.html": (
            "Home",
            "<h1>TermTint</h1>\n"
            "<p>A lightweight, zero-dependency Python library for simple colored "
            "and styled terminal output.</p>\n"
            f'<pre class="terminal">{demo_html}</pre>\n'
            "<p>See <a href=\"install.html\">Install</a>, "
            "<a href=\"quickstart.html\">Quickstart</a>, or "
            "<a href=\"api.html\">API Reference</a>.</p>",
        ),
        "install.html": (
            "Install",
            "<h1>Install</h1>\n"
            "<pre>pip install termtint</pre>\n"
            "<p>Requires Python &gt;= 3.11. Zero runtime dependencies.</p>",
        ),
        "quickstart.html": (
            "Quickstart",
            "<h1>Quickstart</h1>\n"
            "<pre>from termtint import Style, colored, styled\n\n"
            'print(colored("OK", "green"))\n'
            'print(styled("Alert", color="#ff8800", style="bold", fallback=True))\n'
            'Style("black", bg="bright_yellow", style="bold").print("WARN")</pre>',
        ),
        "api.html": ("API", _api_html()),
        "guides.html": (
            "Guides",
            "<h1>Guides</h1>\n"
            "<p>Full Markdown guides live in the repository under "
            "<code>docs/</code>.</p>\n"
            + _md_pre(ROOT / "llms.txt"),
        ),
        "changelog.html": (
            "Changelog",
            "<h1>Changelog</h1>\n" + _md_pre(ROOT / "CHANGELOG.md"),
        ),
        "migration.html": (
            "Migration",
            "<h1>Migrating to v2.0.0</h1>\n"
            + _md_pre(ROOT / "docs" / "migrating_to_v2.md"),
        ),
        "security.html": (
            "Security",
            "<h1>Security</h1>\n" + _md_pre(ROOT / "SECURITY.md"),
        ),
    }

    for filename, (title, body) in pages.items():
        (dest / filename).write_text(_page(title, filename, body), encoding="utf-8")

    return dest


def main() -> int:
    dest = build_site()
    total = sum(p.stat().st_size for p in dest.glob("*"))
    print(f"Built static site in {dest} ({total} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
