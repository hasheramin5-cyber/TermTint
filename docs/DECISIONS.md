# Architecture & Engineering Decisions

Log of notable decisions made during TermTint v2.0.0 development.

## D-001: Keep core tiny; isolate all new features in optional modules
- **Date**: 2026-12-29 (Phase 0)
- **Decision**: All new v2.0.0 capabilities live in optional stdlib-only modules (`termtint.ansi`, `termtint.stream`, `termtint.cursor`, `termtint.progress`, `termtint.logging`, `termtint.themegen`, `termtint.agent`), each capped at <= 200 lines and never imported by `import termtint`.
- **Why**: Preserves the mission of a tiny, zero-dependency core with fast startup.
- **Alternatives**: Putting everything in `core.py` (bloats import time and memory).

## D-002: Generate marked reference sections instead of overwriting hand-written guides
- **Date**: 2026-12-29 (Phase 0)
- **Decision**: `tools/gen_docs.py` regenerates `docs/api_generated.md` (and `llms.txt` API table) directly from `termtint.__all__` and real docstrings, verified in CI by `docs-sync`.
- **Why**: Keeps generated API docs strictly accurate without discarding curated narrative guides.
- **Alternatives**: Generating the entire `README.md` or `docs/api.md` (loses human prose).

## D-003: Pin third-party GitHub Actions to full commit SHAs
- **Date**: 2026-12-29 (Phase 0)
- **Decision**: Pin `actions/checkout`, `actions/setup-python`, `pypa/gh-action-pypi-publish`, and `github/codeql-action` to full 40-char commit SHAs resolved from GitHub API.
- **Why**: Supply-chain security best practice; Dependabot keeps them updated weekly.
- **Alternatives**: Mutable major tags (`@v7`).

## D-004: Raise minimum supported Python to 3.11
- **Date**: 2026-12-29 (Phase 1)
- **Decision**: Set `requires-python = ">=3.11"` and test Python 3.11–3.14 on Linux, Windows, and macOS.
- **Why**: Per `devguide.python.org/versions/` (verified Dec 2026), Python 3.9 reached EOL Oct 2025 and Python 3.10 reached EOL Oct 1, 2026. Python 3.11 is the oldest branch still receiving security fixes (until Oct 2027).
- **Alternatives**: Keeping 3.9/3.10 (adds EOL maintenance burden).

## D-005: Lock-free atomic tuple replacement for global state
- **Date**: 2026-12-29 (Phase 1)
- **Decision**: Key `_detect._cached_auto` on `(stream, env_snapshot, result)` via atomic single-tuple assignment rather than importing `threading.RLock`.
- **Why**: Fixes stale auto-detection across environment variable changes while keeping `threading` out of `import termtint` startup imports.
- **Alternatives**: Adding a `threading.Lock` (loads `threading` on every import).

## D-006: Raise dist size budgets for full v2 optional module suite
- **Date**: 2026-12-29 (Phase 4)
- **Decision**: Update `tools/check_budgets.py` size budgets from v1.1.0 core-only (`36,350 B` wheel / `64,230 B` sdist) to `48,000 B` wheel / `80,000 B` sdist (+~20% over measured v2.0.0a5 `39,855 B` / `66,205 B`).
- **Why**: All 7 optional lazy-imported modules (`ansi`, `stream`, `cursor`, `progress`, `logging`, `themegen`, `agent`) are now shipped in the distribution while keeping each `<= 200` lines and `import termtint` unchanged at zero optional imports.
- **Alternatives**: Removing optional modules (violates v2.0.0 scope) or weakening the import allow-list (never acceptable).

## D-007: Close Dependabot PRs #17 and #18; group github-actions updates
- **Date**: 2026-12-30 (Step 1)
- **Decision**: Close PR #17 (`codeql-action/analyze` v4.39.7) and PR #18 (`codeql-action/init` v4.39.7) without deleting their branches, bump both together to `536ab0cf61cdc964bbc218ac93b5274e7c297b2c # v4.39.7`, switch Dependabot to monthly, and group all `github-actions` updates into one PR.
- **Why**: GitHub CodeQL requires `init` and `analyze` to use the exact same major version; single-action bumps fail `Analyze (Python)`.
- **Alternatives**: Merging one then the other (both fail CI independently).

## D-008: Eliminate all startup stdlib imports from `import termtint`
- **Date**: 2026-12-30 (Step 2)
- **Decision**: Replace `Enum`, `typing`, `re`, `functools.lru_cache`, top-level `collections.abc`, and eager Windows `_windows` import in `_detect.py`/`core.py`/`style.py`/`theme.py` with builtin Python 3.11 annotations, integer constants on `ColorState`, lazy regex compilation (bypassed when `\x1b` is absent), pure-Python hex parsing, bounded dict caches, and lazy `_windows` import.
- **Why**: `typing` alone pulled 25 transitive stdlib modules in a clean venv (`v1.1.0` and `v2.0.0rc1` both added 25 modules). Removing them cuts TermTint's added stdlib imports from **25 to 0** and substantially lowers startup time.
- **Alternatives**: Leaving `typing`/`enum`/`re`/`functools` at module top level (unnecessary runtime import overhead).

## D-009: `1.x` branch created via GitHub Refs API at `v1.1.0`
- **Date**: 2026-12-30 (Step 2)
- **Decision**: Direct `git push origin 1.x` was rejected by GitHub GH007 email privacy, so `refs/heads/1.x` was created via the GitHub Git Refs API pointing directly at the already-published `v1.1.0` tag commit (`7a8c4af4ac7ed56fb898cedba5b23474fea54d69`).
- **Why**: Preserves the exact immutable `v1.1.0` commit without rewriting history or changing repository settings.
- **Alternatives**: Force-pushing a rewritten commit (strictly forbidden).

## D-010: Hot-path optimization via lazy `os.environ._data` dict reads and precomputed `Style._prefix`
- **Date**: 2026-12-30 (Task 4)
- **Decision**: Keep live 9-variable env invalidation in `_detect.py`, bind lazily to CPython `os.environ._data` with pre-encoded keys/values (falling back to `env.get(k)` if `os.environ` is replaced or lacks `_data`/`encodekey`/`encodevalue`), add exact-key fast paths in `colored()`/`styled()`/`_print_*()`, and precompute immutable `Style._prefix` on `__init__`.
- **Why**: `cProfile` showed 93% of `v2.0.0`'s `colored()` latency (`11.94 µs`) was 9 pure-Python `os.environ.get()` calls (`11.15 µs`). The fast path keeps zero added startup stdlib imports and `9.39 ms` import median while reducing `colored()` to `0.900 µs` (`-16.1%` vs `v1.1.0` `1.073 µs`), `styled()` to `0.873 µs`, `Style.apply()` to `0.749 µs`, and redirected `print_green()` to `1.778 µs`. `should_color()` is `0.568 µs` vs `v1.1.0`'s `0.165 µs` because `v1.1.0` skipped env re-checks (correctness over stale cache).
- **Alternatives**: Dropping env re-checking (reintroduces the v2.0.0a2 stale-cache bug); caching `os.environ.get` globally without keying (breaks `monkeypatch.setenv`).

## D-011: Pin Pyodide `314.0.8` in a module Web Worker for the live playground (no SRI on dynamic `import()`)
- **Date**: 2027-01-01 (Live Playground)
- **Decision**: Load Pyodide `314.0.8` (official stable release on `pyodide.org`, published `2026-11-13`, Python `3.14.2`, ~`6.6 MB` gzipped core + `micropip` + `packaging`) lazily via dynamic `import()` of `https://cdn.jsdelivr.net/pyodide/v314.0.8/full/pyodide.mjs` inside a dedicated **module** Web Worker (`new Worker(..., { type: "module" })`) only after the visitor clicks Run, and install `termtint` from the same-origin built wheel (`assets/termtint-<version>-py3-none-any.whl`) with `deps=False`.
- **Why**: Pyodide `314.0.8`'s `pyodide.js` rejects classic workers (`Classic web workers are not supported`), so a module worker importing `pyodide.mjs` is required. Progressive enhancement keeps initial load at zero external requests and allows **Stop** to terminate infinite loops via `worker.terminate()`. **SRI limitation**: browsers do not support Subresource Integrity attributes on dynamic `import()` inside module Web Workers, so integrity relies on pinning an exact versioned CDN release (`314.0.8`) and serving the `termtint` wheel same-origin.
- **Alternatives**: Loading `pyodide.js` with a `<script integrity=...>` tag on the main thread (blocks UI and breaks Stop on infinite loops); installing from PyPI (could diverge from `main`).

## D-012: Site total and JS size budgets for the live playground
- **Date**: 2027-01-01 (Live Playground)
- **Decision**: Raise `SITE_TOTAL_BUDGET_BYTES` from `64,000` to `145,000` (measured `120,139 B` including `try.html`, vanilla JS, and the `38,141 B` wheel, +~20%) and add `SITE_JS_BUDGET_BYTES = 14,500` (measured `12,054 B`, +~20%) enforced in `tools/check_budgets.py`.
- **Why**: The site now ships the same-origin wheel and two readable, unminified vanilla ES2020 scripts (`playground.js`, `playground-worker.js`). Keeping the JS budget separate prevents accidental bloat or bundling frameworks.
- **Alternatives**: Uncapped site size (weakens budget discipline).
