"""Build the static black-and-white TermTint docs site into ``site/``."""

import html
import json
import sys
import tomllib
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

REPO_URL = "https://github.com/hasheramin5-cyber/TermTint"
PYPI_URL = "https://pypi.org/project/termtint/"
RELEASES_URL = f"{REPO_URL}/releases"
LICENSE_URL = f"{REPO_URL}/blob/main/LICENSE"

NAV = (
    ("index.html", "Home"),
    ("colors.html", "Colors"),
    ("api.html", "API"),
    ("changelog.html", "Changelog"),
    ("migration.html", "Migration"),
    ("security.html", "Security"),
)

STYLE_CSS = """\
:root { color-scheme: light; }
* { box-sizing: border-box; }
body {
  background: #fff; color: #000;
  font: 14px/1.55 ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
  max-width: 860px; margin: 0 auto; padding: 24px 16px;
}
header { border-bottom: 1px solid #000; padding-bottom: 12px; margin-bottom: 16px; }
h1 { margin: 0 0 6px 0; font-size: 24px; }
h2 { border-bottom: 1px solid #000; padding-bottom: 4px; margin-top: 26px; }
h3 { margin: 18px 0 6px 0; font-size: 15px; }
.subtitle { margin: 0 0 10px 0; }
nav.links { display: flex; flex-wrap: wrap; gap: 6px 14px; font-size: 13px; }
nav.links a { color: #000; text-decoration: none; }
nav.links a:hover, nav.links a.active { text-decoration: underline; font-weight: bold; }
.chips { display: flex; flex-wrap: wrap; gap: 6px; margin: 12px 0; }
.chip {
  border: 1px solid #000; padding: 2px 7px; font-size: 12px;
  background: #fff; color: #000; white-space: nowrap;
}
.notice {
  border: 1px solid #000; padding: 8px 10px; margin: 12px 0 18px 0;
  background: #fff; font-size: 12px;
}
pre, code { background: #fff; font-family: inherit; }
code { border: 1px solid #000; padding: 0 3px; font-size: 13px; }
pre {
  border: 1px solid #000; padding: 10px 12px; overflow-x: auto;
  margin: 10px 0; line-height: 1.45;
}
pre.terminal { background: #000; color: #fff; border: 1px solid #000; }
.grid-256 {
  background: #000; color: #fff; border: 1px solid #000;
  padding: 10px; overflow-x: auto; font-size: 12px; line-height: 1.6;
  white-space: pre;
}
table { border-collapse: collapse; width: 100%; margin: 10px 0; font-size: 13px; }
th, td { border: 1px solid #000; padding: 5px 8px; text-align: left; }
th { font-weight: bold; }
td.swatch { background: #000; color: #fff; white-space: nowrap; }
a { color: #000; }
footer {
  border-top: 1px solid #000; margin-top: 32px;
  padding-top: 10px; font-size: 12px;
}
"""


def _load_meta() -> tuple[dict[str, object], dict[str, object]]:
    with (ROOT / "pyproject.toml").open("rb") as fh:
        pyproject = tomllib.load(fh)
    metrics = json.loads((ROOT / "docs" / "metrics.json").read_text(encoding="utf-8"))
    return pyproject, metrics


def _chips_html(pyproject: dict[str, object], metrics: dict[str, object]) -> str:
    project = pyproject["project"]
    assert isinstance(project, dict)
    cur = metrics["current"]
    assert isinstance(cur, dict)
    items = [
        f"version {project['version']}",
        f"python {project['requires-python']}",
        f"license {project['license']}",
        "dependencies 0",
        f"added stdlib {cur['added_stdlib_count']}",
        "typed PEP 561",
        f"coverage {metrics['coverage_pct']:.2f}%",
    ]
    spans = "".join(f'<span class="chip">{html.escape(item)}</span>' for item in items)
    return f'<div class="chips">{spans}</div>'


def _page(title: str, active: str, body: str) -> str:
    parts = []
    for href, label in NAV:
        cls = ' class="active"' if href == active else ""
        parts.append(f'<a href="{href}"{cls}>{label}</a>')
    nav_html = " ".join(parts)
    return (
        "<!DOCTYPE html>\n"
        '<html lang="en">\n<head>\n'
        '<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width,initial-scale=1">\n'
        f"<title>{html.escape(title)} — TermTint</title>\n"
        '<link rel="stylesheet" href="style.css">\n'
        "</head>\n<body>\n"
        f'<header><nav class="links">{nav_html}</nav></header>\n'
        f"<main>\n{body}\n</main>\n"
        f"<footer>TermTint {html.escape(termtint.__version__)} — "
        'zero runtime dependencies, MIT license. '
        f'<a href="{REPO_URL}">GitHub</a> · '
        f'<a href="{PYPI_URL}">PyPI</a>.</footer>\n'
        "</body>\n</html>\n"
    )


def _terminal_demo() -> str:
    enable_color()
    try:
        lines = [
            colored("PASS  ", "bright_green", style="bold") + "unit tests green",
            colored("WARN  ", "bright_yellow", style="bold") + "fallback to 256-color",
            colored("ERROR ", "bright_red", style="bold") + "missing config file",
            styled("HEX   ", color="#66aaff", style="bold") + "styled('#66aaff')",
            "Styles: " + " ".join(styled(s, style=s) for s in sorted(STYLES)),
            "Theme:  "
            + " ".join(styled(r, theme=r) for r in sorted(DEFAULT_THEME._roles)),
        ]
    finally:
        reset_color_state()
    return "\n".join(ansi_to_html(line) for line in lines)


def _metrics_table_html(metrics: dict[str, object]) -> str:
    v1 = metrics["v1_1_0"]
    cur = metrics["current"]
    assert isinstance(v1, dict) and isinstance(cur, dict)
    whl = int(metrics["wheel_bytes"])  # type: ignore[arg-type]
    sdist = int(metrics["sdist_bytes"])  # type: ignore[arg-type]
    rows: list[tuple[str, str, str]] = [
        (
            f"Import time median ({metrics['runs']}x, {metrics['python']})",
            f"{v1['median_ms']:.2f} ms (min {v1['min_ms']:.2f})",
            f"{cur['median_ms']:.2f} ms (min {cur['min_ms']:.2f}, "
            f"{metrics['delta_median_pct']:+.1f}%)",
        ),
        (
            "Stdlib modules added over python -c pass",
            str(v1["added_stdlib_count"]),
            str(cur["added_stdlib_count"]),
        ),
    ]
    ss = metrics.get("steady_state_us")
    if isinstance(ss, dict):
        sv = ss["v1_1_0"]
        sc = ss["current"]
        assert isinstance(sv, dict) and isinstance(sc, dict)
        pct_c = (
            (sc["colored_median"] - sv["colored_median"]) / sv["colored_median"]
        ) * 100
        rows.extend(
            [
                (
                    f"colored('x', 'green') median ({ss['runs']}x, AUTO)",
                    f"{sv['colored_median']:.3f} µs (min {sv['colored_min']:.3f})",
                    f"{sc['colored_median']:.3f} µs (min {sc['colored_min']:.3f}, "
                    f"{pct_c:+.1f}%)",
                ),
                (
                    "styled('x', color='green') median (AUTO)",
                    f"{sv['styled_median']:.3f} µs",
                    f"{sc['styled_median']:.3f} µs",
                ),
                (
                    "Style('green', style='bold').apply('x') median (AUTO)",
                    f"{sv['style_apply_median']:.3f} µs",
                    f"{sc['style_apply_median']:.3f} µs",
                ),
                (
                    "should_color() median (AUTO)",
                    f"{sv['should_color_median']:.3f} µs",
                    f"{sc['should_color_median']:.3f} µs",
                ),
                (
                    "print_green('x') redirected median (AUTO)",
                    f"{sv['print_green_redir_median']:.3f} µs",
                    f"{sc['print_green_redir_median']:.3f} µs",
                ),
            ]
        )
    rows.extend(
        [
            ("Wheel size", "—", f"{whl:,} B ({whl / 1024:.1f} KB)"),
            ("Sdist size", "—", f"{sdist:,} B ({sdist / 1024:.1f} KB)"),
            (
                "Tests / coverage",
                "—",
                f"{metrics['tests_passed']} passed, {metrics['tests_skipped']} skipped "
                f"/ {metrics['coverage_pct']:.2f}%",
            ),
            (
                "Optional module line cap",
                "—",
                f"&lt;= {metrics['optional_line_cap']} lines",
            ),
        ]
    )
    body = "\n".join(
        f"<tr><td>{html.escape(k)}</td><td>{html.escape(a)}</td><td>{b}</td></tr>"
        for k, a, b in rows
    )
    return (
        "<table><tr><th>Metric</th><th>v1.1.0</th><th>Current (2.0)</th></tr>\n"
        f"{body}</table>"
    )


def _colors_html() -> str:
    std_names = [
        "black",
        "red",
        "green",
        "yellow",
        "blue",
        "magenta",
        "cyan",
        "white",
    ]
    bright_names = [f"bright_{n}" for n in std_names]
    all_names = std_names + bright_names

    enable_color()
    try:
        fg_rows = []
        for name in all_names:
            fg_demo = (
                styled(name, color=name, bg="white")
                if name == "black"
                else colored(name, name)
            )
            bg_demo = styled(f" {name} ", color="white", bg=name)
            if name in ("white", "bright_white", "yellow", "bright_yellow"):
                bg_demo = styled(f" {name} ", color="black", bg=name)
            fg_rows.append(
                f"<tr><td><code>{name}</code></td>"
                f'<td class="swatch">{ansi_to_html(fg_demo)}</td>'
                f'<td class="swatch">{ansi_to_html(bg_demo)}</td></tr>'
            )

        style_rows = [
            f"<tr><td><code>{name}</code></td>"
            f'<td class="swatch">{ansi_to_html(styled(name, style=name))}</td></tr>'
            for name in sorted(STYLES)
        ]

        role_rows = [
            f"<tr><td><code>{role}</code></td>"
            f'<td class="swatch">{ansi_to_html(styled(role, theme=role))}</td></tr>'
            for role in sorted(DEFAULT_THEME._roles)
        ]

        grid_lines = []
        for i in range(0, 256, 16):
            cells = []
            for code in range(i, i + 16):
                dark_bg = code < 7 or code == 8 or (
                    16 <= code < 232 and ((code - 16) // 6) % 6 < 3
                ) or (code >= 232 and code < 244)
                fg = "white" if dark_bg else "black"
                cells.append(
                    ansi_to_html(styled(f"{code:3d}", color=fg, bg_color256=code))
                )
            grid_lines.append("".join(cells))

        grad_cells = []
        for step in range(48):
            r = int(255 * (1 - step / 47))
            g = int(255 * abs(1 - 2 * step / 47))
            b = int(255 * step / 47)
            grad_cells.append(ansi_to_html(styled(" ", bg_rgb=(r, g, b))))
        gradient_html = "".join(grad_cells)
    finally:
        reset_color_state()

    grid_html = "\n".join(grid_lines)
    return (
        "<h1>Color Reference</h1>\n"
        "<p>Generated directly from TermTint's live ANSI output via "
        "<code>termtint.ansi.ansi_to_html()</code>. All text is HTML-escaped.</p>\n"
        "<h2>Standard &amp; Bright Colors (Foreground &amp; Background)</h2>\n"
        "<table><tr><th>Name</th><th>Foreground</th><th>Background</th></tr>\n"
        + "\n".join(fg_rows)
        + "</table>\n"
        "<h2>Styles</h2>\n"
        "<table><tr><th>Style</th><th>Sample</th></tr>\n"
        + "\n".join(style_rows)
        + "</table>\n"
        "<h2>Default Theme Roles</h2>\n"
        "<table><tr><th>Role</th><th>Sample</th></tr>\n"
        + "\n".join(role_rows)
        + "</table>\n"
        "<h2>256-Color Grid (0–255)</h2>\n"
        f'<div class="grid-256">{grid_html}</div>\n'
        "<h2>True-Color RGB Gradient</h2>\n"
        f'<pre class="terminal">{gradient_html}</pre>'
    )


def _index_html(
    pyproject: dict[str, object],
    metrics: dict[str, object],
    chips: str,
    demo_html: str,
) -> str:
    project = pyproject["project"]
    assert isinstance(project, dict)
    desc = html.escape(str(project["description"]))
    link_bar = " · ".join(
        [
            f'<a href="{REPO_URL}">GitHub</a>',
            f'<a href="{PYPI_URL}">PyPI</a>',
            f'<a href="{RELEASES_URL}">Releases</a>',
            '<a href="colors.html">Colors</a>',
            '<a href="api.html">API</a>',
            '<a href="changelog.html">Changelog</a>',
            '<a href="migration.html">Migration</a>',
            '<a href="security.html">Security</a>',
            f'<a href="{LICENSE_URL}">License</a>',
        ]
    )
    return (
        f"<h1>TermTint</h1>\n"
        f'<p class="subtitle">{desc}</p>\n'
        f'<p>{link_bar}</p>\n'
        f"{chips}\n"
        '<div class="notice">Static HTML page — black-and-white chrome, '
        "no JavaScript, no images, no external requests. Only terminal demo blocks "
        "contain colors, generated from TermTint's real ANSI output.</div>\n"
        "<h2>What TermTint Is</h2>\n"
        "<p>TermTint provides simple functions, an immutable <code>Style</code> class, "
        "and semantic <code>Theme</code> roles for ANSI-colored terminal output using "
        "only Python's standard library. Importing <code>termtint</code> has no "
        "import-time side effects and adds zero stdlib modules beyond "
        "<code>python -c pass</code>. Optional features live in separate lazy modules "
        "capped at 200 lines each.</p>\n"
        "<h2>Install</h2>\n"
        "<pre>pip install termtint</pre>\n"
        "<p>Requires Python <code>&gt;=3.11</code>. Zero runtime dependencies.</p>\n"
        "<h2>Examples</h2>\n"
        "<pre>from termtint import Style, colored, styled\n\n"
        'print(colored("Success!", "bright_green"))\n'
        'print(styled("Alert!", color="#ff5555", style="bold", fallback=True))\n'
        'Style("black", bg="bright_yellow", style="bold").print("WARN")</pre>\n'
        f'<pre class="terminal">{demo_html}</pre>\n'
        "<h2>Verification Status</h2>\n"
        f"{_metrics_table_html(metrics)}\n"
        "<p><strong>Still unverified:</strong> rendering quirks in specific terminal "
        "emulators (Terminal.app, iTerm2, GNOME Terminal, Windows Terminal, ConEmu, "
        "tmux, screen), macOS Python 3.12 and 3.13, Linux ARM architectures, and "
        "terminal-specific ZWJ emoji / grapheme cluster display widths.</p>\n"
        "<h2>Links</h2>\n"
        "<ul>"
        f'<li><a href="{REPO_URL}">Source repository on GitHub</a></li>'
        f'<li><a href="{PYPI_URL}">Package page on PyPI</a></li>'
        f'<li><a href="colors.html">Complete color &amp; style reference</a></li>'
        f'<li><a href="api.html">API reference</a></li>'
        f'<li><a href="migration.html">Migrating from v1.x to v2.0.0</a></li>'
        f'<li><a href="security.html">Security policy</a></li>'
        "</ul>"
    )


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
    for stale in dest.glob("*.html"):
        stale.unlink()
    (dest / "style.css").write_text(STYLE_CSS, encoding="utf-8")

    pyproject, metrics = _load_meta()
    chips = _chips_html(pyproject, metrics)
    demo_html = _terminal_demo()
    _ = Style  # exported check

    pages: dict[str, tuple[str, str]] = {
        "index.html": ("Home", _index_html(pyproject, metrics, chips, demo_html)),
        "colors.html": ("Colors", _colors_html()),
        "api.html": ("API", _api_html()),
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
