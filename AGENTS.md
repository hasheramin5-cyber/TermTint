# AGENTS.md

Guidelines for coding agents working in the TermTint repository.

## Setup, Test & Lint

```bash
python -m venv .venv
pip install -e ".[dev]"
pytest -q
ruff check .
python benchmarks/benchmark.py
```

When running scripts directly without editable install, set `PYTHONPATH=src`.

## Design Principles & Hard Rules

1. **Zero runtime dependencies**: Standard library only.
2. **Minimal core & lazy imports**: No import-time side effects (no env reads, I/O, or `ctypes` at import). `import termtint` adds **0** stdlib modules beyond `python -c pass` (keep `typing`, `enum`, `re`, `functools`, `unicodedata`, `difflib`, `ctypes`, `logging`, `argparse`, `json`, `threading`, `colorsys` out of startup).
3. **Python 3.11–3.14 compatible**: Native `X | Y` unions and builtin generics; no `typing` imports in core modules.
4. **Backward compatibility**: Never rename, remove, or change behavior of existing public API. Existing tests must keep passing unchanged.
5. **Code style**: `ruff` with `line-length = 88`, `target-version = "py311"`, rules `E`, `F`, `W`, `I`, `UP`. Strict `mypy` enabled on `src/termtint`.
6. **Public API hygiene**: Export every new public name in `src/termtint/__init__.py` and `__all__`, include a docstring with example, and add tests in `tests/`.
7. **Capability cache rule**: NEVER cache stream/env/TTY/color-toggle detection across unrelated streams or state changes (v1.0.0 fixed a stream-redirection cache bug). Only cache pure functions.

## Module Responsibilities

- `src/termtint/__init__.py`: Public exports, `__all__`, and `__version__`.
- `src/termtint/core.py`: Color/style tables (`COLORS`, `BG_COLORS`, `STYLES`), validation, hex parsing, color conversion, `colored()`, `styled()`, `strip_ansi()`, `visible_len()`, `print_*()` helpers.
- `src/termtint/style.py`: Immutable, `__slots__`-backed `Style` class and chaining/composition.
- `src/termtint/theme.py`: `Theme`, `DEFAULT_THEME`, and global theme state (`get_theme`, `set_theme`, `reset_theme`).
- `src/termtint/_detect.py`: `ColorState`, `NO_COLOR`/`FORCE_COLOR`/`CLICOLOR_FORCE` checks, TTY and capability queries (`supports_color`, `supports_256color`, `supports_truecolor`).
- `src/termtint/_windows.py`: Win32 Virtual Terminal processing via `ctypes` (imported only on Windows).
- `src/termtint/logging.py`: Optional `ColorFormatter` (structured fields & JSON mode; not imported by `import termtint`).
- `src/termtint/ansi.py`, `stream.py`, `cursor.py`, `progress.py`, `themegen.py`, `agent.py`: Optional lazy-imported modules (<= 200 lines each, not imported by `import termtint`).
- `src/termtint/__main__.py`: Optional `python -m termtint` CLI (`--demo`, `--list-json`, `--schema`, `--version`).
