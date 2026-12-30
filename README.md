# TermTint

> A lightweight, zero-dependency Python library for simple colored and styled terminal output.

[![CI](https://github.com/hasheramin5-cyber/TermTint/actions/workflows/ci.yml/badge.svg)](https://github.com/hasheramin5-cyber/TermTint/actions/workflows/ci.yml)
[![PyPI version](https://img.shields.io/pypi/v/termtint.svg)](https://pypi.org/project/termtint/)
[![Python Versions](https://img.shields.io/pypi/pyversions/termtint.svg)](https://pypi.org/project/termtint/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

Documentation site: <https://hasheramin5-cyber.github.io/TermTint/>

## Install

```bash
pip install termtint
```

Requires Python `>=3.11`. Zero runtime dependencies (standard library only).

## 30-Second Example

```python
from termtint import Style, colored, strip_ansi, styled, visible_len

print(colored("Success!", "bright_green"))
print(styled("Alert!", color="#ff5555", style=["bold", "underline"], fallback=True))
print(styled("Deployed", theme="success"))

badge = Style("black", bg="bright_yellow", style="bold")
badge.print("WARN")

out = styled("Hi", color="cyan", style="bold")
assert strip_ansi(out) == "Hi" and visible_len(out) == 2
```

## Text Colour Showcase

```diff
+ PASS   unit tests (green / bright_green)
! WARN   falling back to 256-color (yellow / bright_yellow)
- ERROR  missing config file (red / bright_red)
# INFO   styled("...", color="#66aaff", style="bold", fallback=True)
```

Supported colours: 8 standard (`black`..`white`), 8 bright (`bright_black`..`bright_white`), hex (`#rgb` / `#rrggbb`), 256-color (`color256=`), and 24-bit RGB (`rgb=`), all for foreground and background (`bg=`, `bg_rgb=`, `bg_color256=`).

Supported styles: `normal`, `bold`, `bright`, `dim`, `italic`, `underline`, `reverse`, `strikethrough`.

## Why It Is Light

Measured against **v1.1.0** in fresh virtualenvs (full report in [docs/performance.md](docs/performance.md), source of truth in `docs/metrics.json`):

<!-- BEGIN:METRICS -->
| Metric | v1.1.0 | Current (2.0) |
|:-------|-------:|--------------:|
| Import time median (30x, 3.12.10 (win32)) | 44.65 ms (min 29.07) | 9.23 ms (min 4.94, -79.3%) |
| Stdlib modules added over `python -c pass` | 25 | 0 |
| Wheel size | — | 35,404 B (34.6 KB) |
| Sdist size | — | 57,045 B (55.7 KB) |
| Tests / coverage | — | 226 passed, 1 skipped / 99.31% |
| Optional module line cap | — | <= 200 lines each |
<!-- END:METRICS -->

- **Zero runtime dependencies**: standard library only.
- **No import-time side effects**: no env reads, I/O, or `ctypes` at import.
- **Strict optional isolation**: `termtint.ansi`, `termtint.stream`, `termtint.cursor`, `termtint.progress`, `termtint.logging`, `termtint.themegen`, and `termtint.agent` are each `<= 200` lines and never loaded by `import termtint`.

## Detection Precedence

Evaluated in order (first match wins): `enable_color()`/`disable_color()` -> `NO_COLOR` (non-empty disables) -> `FORCE_COLOR=0` -> `FORCE_COLOR` (`1`/`2`/`3`/`true`/`TRUE`) -> `CLICOLOR_FORCE` (`1`/`true`/`TRUE`) -> `CLICOLOR=0` -> TTY check -> `TERM=dumb` -> Windows VT / `WT_SESSION` / `COLORTERM` -> enabled. See [docs/usage.md](docs/usage.md) for the full table.

## Optional Lazy Modules

- `termtint.ansi`: single-pass `tokenize()`, `wrap_ansi()`, `truncate_ansi()`, `ljust_visible()`, `rjust_visible()`, `ansi_to_html()`.
- `termtint.stream`: `StreamWrapper` / `wrap_stream()` keeping or stripping ANSI per stream detection.
- `termtint.cursor`: TTY-safe cursor movement, clearing, save/restore, `hidden_cursor()`, `saved_cursor()`.
- `termtint.progress`: minimal `ProgressBar` and `Spinner` with plain-line non-TTY fallback.
- `termtint.logging`: `ColorFormatter` with level colors, `color_logger`, `fields`, and `json_mode`.
- `termtint.themegen`: `contrast_ratio()`, `adjust_for_contrast()`, `generate_theme()` (WCAG 2.1).
- `termtint.agent`: `is_ci_or_agent()` and `configure_for_agent()`.
- `python -m termtint`: `--demo`, `--list-json`, `--schema`, `--version`.

## Comparison: TermTint vs colorama vs termcolor

| Aspect | TermTint | colorama | termcolor |
|:-------|:---------|:---------|:----------|
| Runtime dependencies | Zero (stdlib) | Zero | Zero |
| API style | Functional, immutable `Style`, `Theme` | ANSI constants & stream wrap | `colored()` / `cprint()` |
| Hex / RGB / 256 + fallback | Built in (`fallback=True`) | Basic ANSI constants | 8/16 colors |
| `NO_COLOR` / `FORCE_COLOR` | Built in (with precedence table) | Not built in | Supported |
| Optional ANSI/cursor/logging | Lazy stdlib modules (<=200 lines) | No | No |

**When NOT to use TermTint**: if you need a full-screen TUI framework, rich tables, markdown rendering, or syntax highlighting, use **Rich** or **Textual**.

## Limitations

TermTint keeps its core intentionally small and focused on colored and styled text. Optional lazy-imported modules cover ANSI layout, stream wrapping, cursor control, minimal progress bars/spinners, structured logging, WCAG theme generation, and CI/agent detection. It is **not** a full TUI framework (no full-screen layouts, tables, markdown, or syntax highlighting).

## Documentation

- [Static Docs Site](https://hasheramin5-cyber.github.io/TermTint/)
- [API Reference](docs/api.md) | [Generated API](docs/api_generated.md)
- [Usage Guide & Recipes](docs/usage.md)
- [Migrating to v2.0.0](docs/migrating_to_v2.md)
- [Migrating from Colorama](docs/colorama_migration.md)
- [Architecture Overview](docs/architecture.md)
- [Performance & Budgets](docs/performance.md)
- [Security & Threat Model](docs/security.md) | [SECURITY.md](SECURITY.md)
- [Phases Tracker](docs/PHASES.md) | [Decisions](docs/DECISIONS.md)
- [Development Guide](docs/development.md) | [Publishing Guide](docs/publishing.md)
- [AI Reference (`llms.txt`)](llms.txt) | [Full (`llms-full.txt`)](llms-full.txt) | [Agents (`AGENTS.md`)](AGENTS.md)

## License

MIT License — see [LICENSE](LICENSE).
