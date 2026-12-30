# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [2.0.1] - 2026-12-30

### Performance
- **Hot-path speed restored without regressing import time** (`D-010`, PR #30):
  - Lazy C-level `os.environ._data` dict lookup with pre-encoded keys/values in `termtint._detect` (falls back cleanly to `env.get(k)` if `os.environ` is replaced or lacks `_data`/`encodekey`/`encodevalue`), keeping live 9-variable env invalidation.
  - Exact-key fast paths in `colored()`, `styled()`, `_render_ansi()`, `_print_color()`, `print_rgb()`, and `print_256()` (no `["0"]` allocation or generator sums).
  - Precomputed immutable `Style._prefix` in `__slots__` with a fast path in `Style.apply()`.
  - Measured (10x alternating fresh venvs, Windows Python `3.12.10`, `0` added stdlib modules):
    - `colored('x', 'green')`: `10.433 µs` → **`0.900 µs`** (`-16.1%` vs `v1.1.0` `1.073 µs`).
    - `styled('x', color='green')`: `11.139 µs` → **`0.873 µs`** (vs `v1.1.0` `1.966 µs`).
    - `Style('green', style='bold').apply('x')`: `11.935 µs` → **`0.749 µs`** (vs `v1.1.0` `2.769 µs`).
    - `print_green('x')` redirected: `17.216 µs` → **`1.778 µs`** (vs `v1.1.0` `2.487 µs`).
    - `should_color()`: `8.746 µs` → **`0.568 µs`** (vs `v1.1.0` `0.165 µs`, which skipped env re-checks).
    - Import median: **`9.39 ms`** (min `4.74 ms`, `+1.7%` vs `v2.0.0` `9.23 ms`).

### Changed
- Added steady-state AUTO-mode latency benchmarks to `benchmarks/benchmark.py` and generated them from `docs/metrics.json` into `docs/performance.md`, `README.md`, and the static docs site.
- Upgraded `actions/configure-pages` (`v6.0.0`), `actions/upload-pages-artifact` (`v5.0.1`), and `actions/deploy-pages` (`v5.0.1`) in `pages.yml` (PR #26).
- Added `workflow_dispatch` (including macOS `3.11`/`3.14`) to `ci.yml` (PR #29).

---

## [2.0.0] - 2026-12-30

### Highlights
- **Zero added startup stdlib imports**: Removed top-level `typing`, `enum`, `re`, `functools`, and `collections.abc` imports from the core package (`25` → `0` added stdlib modules over `python -c pass`), cutting median fresh-venv import time from `44.65 ms` to `9.23 ms` (`-79.3%`) on Windows Python `3.12.10`.
- **Minimum Python 3.11** (`requires-python = ">=3.11"`), strict `mypy`, `ruff`, and `>= 95%` test coverage enforced across Linux/Windows `3.11`–`3.14` and macOS `3.11`/`3.14` PR CI.
- **7 optional lazy modules** (`<= 200` lines each, never loaded by `import termtint`): `termtint.ansi` (with HTML-escaped `ansi_to_html()`), `termtint.stream`, `termtint.cursor`, `termtint.progress`, `termtint.logging` (structured fields & JSON), `termtint.themegen` (WCAG contrast), and `termtint.agent`.
- **Detection & thread safety**: Fixed env-keyed auto-detection cache, explicit `FORCE_COLOR=0` / `CLICOLOR=0` handling, and thread-safe global theme and colour-state toggles.
- **Docs & static site**: CuRust-style `README.md`, single-source-of-truth metrics (`docs/metrics.json` + `tools/gen_docs.py`), and strictly black-and-white static docs site with live `colors.html` reference (`SITE_BUDGET_BYTES = 64,000`).
- **Maintenance & security**: CodeQL `v4.39.7`, pinned action SHAs, monthly grouped Dependabot updates, Hypothesis fuzz tests, `docs/security.md`, and `origin/1.x` branch at `v1.1.0`.

See [`docs/AUDIT-2.0.0.md`](docs/AUDIT-2.0.0.md) for the release gate audit and [`docs/migrating_to_v2.md`](docs/migrating_to_v2.md) for migration notes.

---

## [2.0.0rc1] - 2026-12-29

### Changed
- **Release Candidate**: Recorded honest **v1.1.0 vs v2.0.0rc1** import-time, `tracemalloc`, size, and micro-benchmark comparison in `docs/performance.md`.
- Finalized `docs/migrating_to_v2.md`, `SECURITY.md`, and `docs/PHASES.md` ahead of maintainer review for final `2.0.0`.

---

## [2.0.0b1] - 2026-12-29

### Added
- **`ansi_to_html()`** in `termtint.ansi`: converts ANSI SGR text into HTML-escaped `<span>` markup for terminal demo blocks.
- **Static Docs Website**: Added `tools/build_site.py` generating a strictly black-and-white (`#000`/`#fff`, monospace, zero JS/images) static site with real TermTint terminal demos, `.github/workflows/pages.yml` (pinned SHAs), and `tests/test_site.py`.

### Changed
- **README Rewrite**: Replaced image showcase with a text-only colour showcase, added honest `colorama` and `termcolor` comparison (including when not to use TermTint), added "Why it is light" citing measured budgets, and updated documentation links.
- **CI**: Extended `docs-sync` job to also run `tools/build_site.py`.

### Removed
- Removed unreferenced `docs/gallery/` image files.

---

## [2.0.0a5] - 2026-12-29

### Added
- **`termtint.logging` v2**: Structured logging support in `ColorFormatter` (`color_logger`, `fields`, `json_mode`) using lazy `json`, without mutating `LogRecord` or coloring JSON/non-TTY output.
- **`termtint.themegen`** (optional, lazy-imported, <= 200 lines): `contrast_ratio()`, `adjust_for_contrast()`, and `generate_theme()` producing WCAG-checked semantic themes from a base color via stdlib `colorsys`.
- **`termtint.agent`** (optional, lazy-imported, <= 200 lines): `is_ci_or_agent()` checking only officially documented CI/agent env vars and `configure_for_agent()`.
- **CLI `--schema`**: Added JSON Schema output to `python -m termtint`, plus `optional_modules` in `--list-json`.
- **AI Docs**: Auto-generated `llms-full.txt` in `tools/gen_docs.py`; updated `llms.txt` and `AGENTS.md`.

---

## [2.0.0a4] - 2026-12-29

### Added
- **`termtint.cursor`** (optional, lazy-imported, <= 200 lines): TTY-safe `hide`, `show`, `move_up`, `move_down`, `move_right`, `move_left`, `move_to`, `clear_line`, `clear_screen`, `save`, `restore`, plus `hidden_cursor` and `saved_cursor` context managers (always restores on exceptions and `KeyboardInterrupt`).
- **`termtint.progress`** (optional, lazy-imported, <= 200 lines): minimal `ProgressBar` (iterable, manual updates, context manager) and `Spinner` (daemon thread with clean shutdown; plain-line fallback on non-TTY).

### Changed
- **CI**: Added workflow `concurrency` (`cancel-in-progress: true`), `timeout-minutes: 30` on all jobs, and narrowed `macos-latest` matrix to oldest (`3.11`) and newest (`3.14`) Python while keeping full `3.11`–`3.14` on Linux and Windows.
- Rewrote `README.md` Limitations section to accurately reflect optional modules.

---

## [2.0.0a3] - 2026-12-29

### Added
- **`termtint.ansi`** (optional, lazy-imported, <= 200 lines): Single-pass `tokenize()`, ANSI-aware `wrap_ansi()`, `truncate_ansi()`, `ljust_visible()`, and `rjust_visible()`.
- **`termtint.stream`** (optional, lazy-imported, <= 200 lines): `StreamWrapper` and `wrap_stream()` that keep or strip ANSI codes according to per-stream color detection.

---

## [2.0.0a2] - 2026-12-29

### Changed
- **Minimum Python 3.11**: Updated `requires-python` to `>=3.11` (Python 3.9 and 3.10 are EOL), updated classifiers and Ruff target to `py311`, and added `macos-latest` to the CI matrix.
- **Type Checking & Coverage**: Added strict `mypy` configuration and a 95% coverage threshold in `pyproject.toml` and CI.
- **Tests**: Replaced hard-coded version assertion with `importlib.metadata.version("termtint")`.

### Fixed
- **Detection Cache Key**: Keyed `_detect._cached_auto` on `(stream, env_snapshot, result)` so changes to `NO_COLOR`, `FORCE_COLOR`, `CLICOLOR`, `CLICOLOR_FORCE`, `TERM`, `COLORTERM`, `WT_SESSION`, `ANSICON`, or `ConEmuANSI` invalidate the cached result immediately.
- **Environment Conventions**: Added `FORCE_COLOR=0` and `CLICOLOR=0` disable handling in auto mode, documented the full precedence table in `docs/usage.md`, and added tests for every row.

### Added
- **Security & Fuzzing**: Added `docs/security.md` (threat model and regex ReDoS review) and Hypothesis fuzz tests in `tests/test_security_fuzz.py` (`dev`-only dependency).

---

## [2.0.0a1] - 2026-12-29

### Added
- **Phase 0 Foundation**: Recorded v1.1.0 baselines and +20% CI budgets in `docs/performance.md`.
- **Budget & Docs Tooling**: Added `tools/check_budgets.py` (import allow-list, dist size budget, optional module 200-line cap) and `tools/gen_docs.py` (generates `docs/api_generated.md` and executes README Python snippets).
- **CI Hardening**: Pinned all third-party GitHub Actions to full commit SHAs, added least-privilege `permissions:`, added CodeQL workflow (`.github/workflows/codeql.yml`), added `budgets` and `docs-sync` CI jobs, and switched Dependabot to weekly schedules.
- **Governance & Repo Files**: Added `GOVERNANCE.md`, `.github/CODEOWNERS`, `.coderabbit.yaml`, `docs/PHASES.md`, `docs/DECISIONS.md`, and `docs/migrating_to_v2.md`.

### Changed
- Refreshed `SECURITY.md` with supported versions (`2.0.0a1`, `1.1.x`) and explicit untrusted-text threat model note (`strip_ansi()`).
- Updated `docs/publishing.md` with a pre-release and release checklist.

---

## [1.1.0] - 2026-12-21

### Added
- **Bright Colors**: `bright_black`–`bright_white` for foreground (ANSI 90–97) and background `bg=` (ANSI 100–107) across `colored()`, `styled()`, `Style`, `Theme`, and `print_*()` helpers.
- **Hex Colors**: `#rgb` and `#rrggbb` strings in `color=` and `bg=`, routed through the RGB path so `fallback=True` works automatically; invalid hex raises `ValueError`.
- **Actionable Error Suggestions**: Invalid color, background, and style names now include a `"Did you mean '...'?"` hint via lazy-imported `difflib.get_close_matches`.
- **Optional Logging Formatter**: `termtint.logging.ColorFormatter` colors log records by level using the active theme roles, respects stream detection, and never mutates `LogRecord`. Not imported by `import termtint`.
- **Optional CLI**: `python -m termtint` (`--demo`, `--list-json`, `--version`). Not imported by `import termtint`.
- **AI & Developer Documentation**: Added `llms.txt`, `AGENTS.md`, and usage recipes in `docs/usage.md`.

### Changed
- **Lighter Core & Architecture**: Lazy-loaded `unicodedata` inside `visible_len()` and kept `termtint._windows` out of non-Windows imports; added `__slots__` to `Style`; consolidated named foreground/background validation into shared helpers.
- **Performance**: Fast-pathed simple ANSI rendering in `_render_ansi()`, replaced generator sums in `colored()`, moved lookup constants to module level, and applied `functools.lru_cache` to pure color conversion helpers (`_rgb_to_ansi_cached`, `_rgb_to_256_cached`, `_color256_to_ansi_cached`).

### Fixed
- **Thread-Safe Auto Cache**: Combined `_cached_auto_result` and `_cached_auto_stream` in `_detect.py` into a single atomic tuple.
- **Documentation Accuracy**: Updated `README.md` (`v1.0.0` stability status, `CLICOLOR_FORCE` and `FORCE_COLOR` values), removed nonexistent `"brand"` role from `DEFAULT_THEME` listings in `docs/api.md` and `docs/usage.md`, and corrected Windows 10 build number (`14393`) in `docs/api.md`.

---

## [1.0.0] - 2026-12-14

### Fixed & Stabilized
- **Stream Redirection Cache**: Invalidated cached `sys.stdout` auto-detection results when `sys.stdout` is replaced or redirected (e.g., via `contextlib.redirect_stdout`), and avoided TOCTOU races in `should_color()`.
- **Unicode Display Width in `visible_len()`**: Added `unicodedata`-based width calculation for wide/fullwidth East Asian characters (width 2) and zero-width combining, format, and control characters (width 0), with an ASCII printable fast path.
- **Style Normalization & Validation**: Normalized `Style` token casing and deduplicated style tuples in `Style.__init__`; validated `theme` argument type in `Style.from_role()`; rejected non-sequence iterables (sets, dicts, generators) in RGB validation; rejected comma-only empty style strings in `_normalize_styles()`.
- **Internal Deduplication**: Consolidated foreground/background color and fallback resolution into a shared internal helper across `styled()`, `Style.apply()`, and `Theme.styled()`.
- **Documentation & Tests**: Added targeted regression tests for Unicode width, ANSI edge cases, `sys.stdout` redirection, environment-variable precedence, `Style` normalization/hashability, and concurrent usage; corrected `DEFAULT_THEME` role examples and print helper signatures in docs.

---

## [0.5.0] - 2026-11-03

### Added
- **Background Color Support**: Full background color rendering across all public APIs:
  - Standard named background colors (`bg="blue"`, supporting 8 ANSI colors: `black`, `red`, `green`, `yellow`, `blue`, `magenta`, `cyan`, `white`).
  - 24-bit True Color backgrounds (`bg_rgb=(r, g, b)`).
  - 256-color ANSI backgrounds (`bg_color256=n`).
  - Integration with `colored()`, `styled()`, `Style`, `Theme`, and all convenience `print_*()` functions.
- **Background Color Fallback**: Automatic graceful background color degradation when `fallback=True`:
  - 24-bit True Color backgrounds degrade to ANSI 256-color or standard ANSI 16-color on limited terminals.
  - 256-color backgrounds degrade to nearest ANSI 16-color standard background.
  - Consistent color distance matching with foreground color fallback.
- **Fluent Style Chaining for Backgrounds**: Added `.with_bg()`, `.with_bg_rgb()`, and `.with_bg_color256()` to the `Style` class.
- **Theme Background Support**: Allowed `bg`, `bg_rgb`, and `bg_color256` in `Theme` role definitions, `Theme.styled()`, and `Theme.get_style()`.
- **ANSI Utility Functions**:
  - `strip_ansi(text)`: Strips all ANSI SGR escape codes and OSC hyperlinks, returning clean unformatted text.
  - `visible_len(text)`: Measures displayed terminal character width by discounting ANSI escape bytes, enabling table column and border alignment.
- Comprehensive test suites in `tests/test_background.py` and `tests/test_utilities.py`.

### Changed
- Updated `Style.__add__()` to properly merge and override theme and background definitions.
- Updated `README.md`, `docs/api.md`, `docs/usage.md`, and `docs/architecture.md` with complete documentation and recipes.

---

## [0.4.0] - 2026-10-25

### Added
- **Reusable `Style` Class**: Immutable styling definitions with fluent chaining methods (`.bold()`, `.italic()`, `.underline()`, `.reverse()`, `.strikethrough()`, `.dim()`, `.with_*()`), direct call execution `style("text")`, and operator composition (`+`).
- **Terminal Capability Detection**: Stream-aware capability query functions:
  - `supports_color(stream=None)`
  - `supports_256color(stream=None)`
  - `supports_truecolor(stream=None)`
- **Intelligent Color Fallback**: Automatic degradation of True Color and 256-color to supported terminal palettes via `fallback=True`.
- **Color Conversion Utilities**: `rgb_to_ansi()`, `rgb_to_256()`, and `color256_to_ansi()`.
- **Theme Integration**: `Theme` roles now accept `Style` instances, and `Theme.get_style()` returns reusable `Style` objects.

---

## [0.3.0] - 2026-09-14

### Added
- **Fluent Styling (`styled`)**: Formats text with single or multiple styles as strings, lists, or tuples.
- **Semantic Theme System**:
  - `Theme` class for role-based terminal styling.
  - Pre-configured `DEFAULT_THEME` with `"success"`, `"error"`, `"warning"`, `"info"`, and `"muted"`.
  - Global theme state functions: `get_theme()`, `set_theme()`, and `reset_theme()`.

---

## [0.2.0] - 2026-08-01

### Added
- 24-bit True Color (`rgb=(r, g, b)`) support in `colored()`.
- 256-color ANSI (`color256=n`) support in `colored()`.
- Convenience print helpers: `print_rgb()` and `print_256()`.

---

## [0.1.0] - 2026-07-01

### Added
- Initial release of TermTint.
- 8 standard terminal foreground colors (`black`, `red`, `green`, `yellow`, `blue`, `magenta`, `cyan`, `white`).
- 8 text styles (`normal`, `bold`, `bright`, `dim`, `italic`, `underline`, `reverse`, `strikethrough`).
- Core formatting functions: `colored()`.
- Direct convenience functions: `print_black()`, `print_red()`, `print_green()`, `print_yellow()`, `print_blue()`, `print_magenta()`, `print_cyan()`, `print_white()`.
- Stream-aware output avoiding ANSI codes when redirected.
- `NO_COLOR` standard and `FORCE_COLOR` support.
- Windows 10/11 native Virtual Terminal processing via standard library `ctypes`.
- Explicit state control: `enable_color()`, `disable_color()`, `is_color_enabled()`, and `reset_color_state()`.
