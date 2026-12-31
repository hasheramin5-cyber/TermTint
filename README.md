# TermTint

> A lightweight, zero-dependency Python library for simple colored and styled terminal output.

[![CI](https://github.com/hasheramin5-cyber/TermTint/actions/workflows/ci.yml/badge.svg)](https://github.com/hasheramin5-cyber/TermTint/actions/workflows/ci.yml)
[![CodeQL](https://github.com/hasheramin5-cyber/TermTint/actions/workflows/codeql.yml/badge.svg)](https://github.com/hasheramin5-cyber/TermTint/actions/workflows/codeql.yml)
[![PyPI version](https://img.shields.io/pypi/v/termtint.svg)](https://pypi.org/project/termtint/)
[![Python versions](https://img.shields.io/pypi/pyversions/termtint.svg)](https://pypi.org/project/termtint/)
[![Downloads](https://img.shields.io/pypi/dm/termtint.svg)](https://pypi.org/project/termtint/)
[![License](https://img.shields.io/pypi/l/termtint.svg)](LICENSE)
[![GitHub stars](https://img.shields.io/github/stars/hasheramin5-cyber/TermTint.svg)](https://github.com/hasheramin5-cyber/TermTint)

[![Dependencies: 0](https://img.shields.io/badge/dependencies-0-brightgreen.svg)](pyproject.toml)
[![Typed: PEP 561](https://img.shields.io/badge/typed-PEP_561-blue.svg)](src/termtint/py.typed)
[![Checked with mypy](https://img.shields.io/badge/checked_with-mypy-blue.svg)](pyproject.toml)
[![Code style: ruff](https://img.shields.io/badge/code_style-ruff-261230.svg)](pyproject.toml)
[![Docs site](https://img.shields.io/badge/docs-site-black.svg)](https://hasheramin5-cyber.github.io/TermTint/)

TermTint focuses on one job: emitting ANSI-styled terminal text from Python's standard library with zero runtime dependencies, zero import-time side effects, and predictable fallback behaviour when output is redirected or colour is disabled.

## Install and quick start

Install from PyPI (requires Python `>=3.11`; zero runtime dependencies):

```bash
pip install termtint
```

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

**Text colour showcase** (GitHub strips inline CSS from Markdown, so colours are shown using diff syntax; see the [live static colour reference](https://hasheramin5-cyber.github.io/TermTint/colors.html) for real library ANSI output rendered to HTML):

```diff
+ PASS   colored("Success!", "bright_green")
! WARN   styled("Heads up", color="bright_yellow", style="bold")
- ERROR  styled("Failed", color="#ff5555", fallback=True)
# INFO   styled("Info", theme="info")
```

## Features

**Colours and styles.** Supports 8 standard names (`black`, `red`, `green`, `yellow`, `blue`, `magenta`, `cyan`, `white`), 8 bright names (`bright_black`..`bright_white`), hex (`#rgb` / `#rrggbb`), 256-color indices (`color256=`), and 24-bit RGB tuples (`rgb=`) for both foreground and background (`bg=`, `bg_rgb=`, `bg_color256=`). Styles are `normal`, `bold`, `bright`, `dim`, `italic`, `underline`, `reverse`, and `strikethrough`. Setting `fallback=True` degrades RGB/hex values cleanly for 256-color or 16-color terminals.

**Immutable `Style` and semantic `Theme`.** Build reusable, `__slots__`-backed `Style` objects that compose and print directly, or define named roles with `Theme` (`DEFAULT_THEME` provides `success`, `error`, `warning`, `info`, and `muted`). Global theme and colour-state helpers are thread-safe.

**Automatic detection precedence.** Evaluated per stream in order (first match wins): `enable_color()` / `disable_color()` → `NO_COLOR` (non-empty disables) → `FORCE_COLOR=0` → `FORCE_COLOR` (`1`/`2`/`3`/`true`/`TRUE`) → `CLICOLOR_FORCE` (`1`/`true`/`TRUE`) → `CLICOLOR=0` → TTY check → `TERM=dumb` → Windows VT / `WT_SESSION` / `COLORTERM` → enabled. Auto-detection caches are keyed by stream and environment snapshot so changes take effect immediately. See [docs/usage.md](docs/usage.md) for the full table.

**Comparison (PyPI checked 2026-12-30).**

| Aspect | TermTint | colorama `0.4.6` | termcolor `3.4.0` |
|:-------|:---------|:-----------------|:------------------|
| Python requirement | `>=3.11` | `>=2.7` (excl. 3.0–3.6) | `>=3.11` |
| Runtime dependencies | Zero (stdlib) | Zero | Zero |
| API style | Functional, `Style`, `Theme` | ANSI constants & stream wrap | `colored()`, `cprint()`, `fg`/`bg` |
| True-color / RGB | Hex, RGB, 256 + `fallback=True` | Basic ANSI constants | RGB tuples (`rgb`/`fg.rgb`/`bg.rgb`) |
| `NO_COLOR` / `FORCE_COLOR` | Built in (precedence table) | Not built in | Supported (`NO_COLOR`, `FORCE_COLOR`, `ANSI_COLORS_DISABLED`, `TERM=dumb`, `isatty()`) |
| Optional ANSI/cursor/logging | Lazy stdlib modules (`<= 200` lines) | No | No |

**When not to use TermTint.** If you need full-screen layouts, interactive widgets, rich tables, Markdown rendering, or syntax highlighting, use **Rich** or **Textual**. TermTint stays deliberately small and does not sanitise untrusted text (use `strip_ansi()` before displaying untrusted input; see [docs/security.md](docs/security.md)).

## Optional modules

None of these modules are imported by `import termtint`. Import only what you need (each stays `<= 200` lines, stdlib only):

- **`termtint.ansi`**: single-pass `tokenize()`, `wrap_ansi()`, `truncate_ansi()`, `ljust_visible()`, `rjust_visible()`, and HTML-escaped `ansi_to_html()`.
- **`termtint.stream`**: `StreamWrapper` / `wrap_stream()` keeping or stripping ANSI per stream detection.
- **`termtint.cursor`**: TTY-safe cursor movement, clearing, save/restore, `hidden_cursor()`, and `saved_cursor()`.
- **`termtint.progress`**: minimal `ProgressBar` and `Spinner` with plain-line non-TTY fallback.
- **`termtint.logging`**: `ColorFormatter` with level colours, `color_logger`, structured `fields`, and `json_mode`.
- **`termtint.themegen`**: `contrast_ratio()`, `adjust_for_contrast()`, and `generate_theme()` (WCAG 2.1).
- **`termtint.agent`**: `is_ci_or_agent()` and `configure_for_agent()`.
- **`python -m termtint`**: `--demo`, `--list-json`, `--schema`, and `--version`.

## Verification status

Numbers below are generated from [`docs/metrics.json`](docs/metrics.json) via `tools/gen_docs.py` and checked by CI (`docs-sync` and `budgets`). Full breakdown and top `-X importtime` entries are in [docs/performance.md](docs/performance.md).

<!-- BEGIN:METRICS -->
| Metric | v1.1.0 | Current (2.0) |
|:-------|-------:|--------------:|
| Import time median (10x, 3.12.10 (win32)) | 17.43 ms (min 14.70) | 9.39 ms (min 4.74, -46.1%) |
| Stdlib modules added over `python -c pass` | 25 | 0 |
| `colored('x', 'green')` median (10x, AUTO) | 1.073 µs (min 0.642) | 0.900 µs (min 0.755, -16.1%) |
| `styled('x', color='green')` median (AUTO) | 1.966 µs | 0.873 µs |
| `Style('green', style='bold').apply('x')` median (AUTO) | 2.769 µs | 0.749 µs |
| `should_color()` median (AUTO) | 0.165 µs | 0.568 µs |
| `print_green('x')` redirected median (AUTO) | 2.487 µs | 1.778 µs |
| Wheel size | — | 38,139 B (37.2 KB) |
| Sdist size | — | 61,694 B (60.2 KB) |
| Tests / coverage | — | 228 passed, 1 skipped / 99.31% |
| Optional module line cap | — | <= 200 lines each |
<!-- END:METRICS -->

**CI coverage.** Linux (`ubuntu-latest`) and Windows (`windows-latest`) run Python `3.11`–`3.14`; macOS (`macos-latest`) runs Python `3.11` and `3.14` on pull requests and weekly schedule. Every run executes `ruff`, `mypy --strict`, `pytest --cov` (`>= 95%`), and `python -m build`. CodeQL (`v4.39.7`) runs on push and pull requests. The docs site makes zero external requests on load; pressing Run in the optional vanilla-JS [Playground](https://hasheramin5-cyber.github.io/TermTint/try.html) downloads Pyodide `314.0.8` from `cdn.jsdelivr.net` inside a Web Worker and installs the same-origin `termtint` wheel.

**Still unverified.** Rendering quirks in specific terminal emulators (Terminal.app, iTerm2, GNOME Terminal, Windows Terminal, ConEmu, tmux, screen), macOS Python `3.12` and `3.13` (excluded from the macOS matrix to avoid runner queueing), Linux ARM architectures, and terminal-specific ZWJ emoji / grapheme cluster display widths.

## Documentation

- **Site:** [hasheramin5-cyber.github.io/TermTint](https://hasheramin5-cyber.github.io/TermTint/) ([Playground](https://hasheramin5-cyber.github.io/TermTint/try.html) · [Colour reference](https://hasheramin5-cyber.github.io/TermTint/colors.html))
- **Reference:** [API](docs/api.md) · [Generated API](docs/api_generated.md) · [Usage & Recipes](docs/usage.md) · [Architecture](docs/architecture.md)
- **Upgrade:** [Migrating to v2.0.0](docs/migrating_to_v2.md) · [Migrating from Colorama](docs/colorama_migration.md)
- **Assurance:** [Performance & Budgets](docs/performance.md) · [Security](docs/security.md) · [SECURITY.md](SECURITY.md)
- **Project:** [Phases](docs/PHASES.md) · [Decisions](docs/DECISIONS.md) · [Development](docs/development.md) · [Publishing](docs/publishing.md)
- **AI / Agents:** [llms.txt](llms.txt) · [llms-full.txt](llms-full.txt) · [AGENTS.md](AGENTS.md)

## Contributing and license

Bug reports and focused pull requests are welcome; see [GOVERNANCE.md](GOVERNANCE.md) and [docs/development.md](docs/development.md). Keep core runtime dependencies at zero and optional modules lazy and `<= 200` lines.

MIT License (see [LICENSE](LICENSE)).
