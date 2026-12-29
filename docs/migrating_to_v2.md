# Migrating from TermTint v1.x to v2.0.0

TermTint v2.0.0 is designed to be backward compatible with v1.x. Any intentional breaking changes introduced during the v2.0.0 pre-release series will be documented here.

## Summary of Breaking Changes

- **Minimum Python version is now 3.11** (Python 3.9 and 3.10 reached EOL in Oct 2025 and Oct 2026 respectively).

## Minimum Python Version

`requires-python = ">=3.11"` (verified against `devguide.python.org/versions/` in December 2026).

## New Optional Modules

Added across Phases 2–4. None are imported by `import termtint`:

- `termtint.ansi`: `tokenize()`, `wrap_ansi()`, `truncate_ansi()`, `ljust_visible()`, `rjust_visible()`, `ansi_to_html()`
- `termtint.stream`: `StreamWrapper`, `wrap_stream()`
- `termtint.cursor`: TTY-safe cursor movement, clearing, save/restore, `hidden_cursor()`, `saved_cursor()`
- `termtint.progress`: `ProgressBar`, `Spinner`
- `termtint.logging`: `ColorFormatter` (with `color_logger`, `fields`, `json_mode`)
- `termtint.themegen`: `contrast_ratio()`, `adjust_for_contrast()`, `generate_theme()`
- `termtint.agent`: `is_ci_or_agent()`, `configure_for_agent()`

## Detection Changes

- `_detect._cached_auto` is now keyed on `(stream, env_snapshot, result)` so changing `NO_COLOR`, `FORCE_COLOR`, `CLICOLOR`, `CLICOLOR_FORCE`, `TERM`, `COLORTERM`, `WT_SESSION`, `ANSICON`, or `ConEmuANSI` takes effect immediately.
- `FORCE_COLOR=0` and `CLICOLOR=0` now explicitly disable color in auto mode.

## Deprecations

None.
