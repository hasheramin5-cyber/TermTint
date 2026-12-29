# Performance & Resource Budgets

Measured on **Python 3.12.10 (win32)** against **v1.1.0** (Phase 0 baseline, 2026-12-29).

## Baselines (v1.1.0)

| Metric | Baseline | CI Budget (+20%) |
|:-------|---------:|-----------------:|
| Import time (median of 20) | 16.62 ms (min 11.50, max 38.85) | advisory |
| Stdlib modules loaded by `import termtint` | 6 (`_typing`, `collections.abc`, `contextlib`, `typing`, `typing.io`, `typing.re`) | allow-list enforced |
| Wheel size (`dist/termtint-*.whl`) | 30,292 bytes | 36,350 bytes (core baseline) |
| Sdist size (`dist/termtint-*.tar.gz`) | 53,525 bytes | 64,230 bytes (core baseline) |
| Optional module line cap | n/a (68 lines for `logging.py`) | <= 200 lines each |
| `tracemalloc` import (current / peak) | 832,029 B / 847,540 B | advisory |
| `tracemalloc` 10k `colored()` (current / peak) | 832,117 B / 832,218 B | advisory |

## Micro-Benchmark (100,000 iterations, `benchmarks/benchmark.py`)

| Test Case | Total Time | Throughput |
|:----------|-----------:|-----------:|
| `colored('hello world', 'green')` | 0.1053 s | 949,867 ops/sec |
| `colored('hello world', 'green', style='bold')` | 0.1679 s | 595,514 ops/sec |
| `colored('hello world', rgb=(255, 80, 80))` | 0.2751 s | 363,464 ops/sec |
| `colored('hello world', color256=196)` | 0.1256 s | 796,198 ops/sec |
| Raw ANSI string baseline | 0.0055 s | 18,130,394 ops/sec |
| Colorama `Fore.GREEN + text + RESET` | 0.0154 s | 6,496,670 ops/sec |

## Core File Line Counts (v1.1.0)

| File | Lines |
|:-----|------:|
| `__init__.py` | 74 |
| `__main__.py` | 79 |
| `_detect.py` | 221 |
| `_windows.py` | 39 |
| `core.py` | 1,136 |
| `logging.py` | 68 |
| `style.py` | 616 |
| `theme.py` | 403 |

## Measurement Notes

- Import allow-list is enforced in a clean subprocess with a copy of `os.environ` (preserving `SYSTEMROOT` on Windows).
- Optional modules (`ansi`, `stream`, `cursor`, `progress`, `logging`, `themegen`, `agent`) must never be imported by `import termtint` and each must stay <= 200 lines.
- Wheel/sdist budgets for Phase 0 are baseline +20%; as new optional modules are added in Phases 2–4, size budgets are tracked honestly in this table alongside core-only import measurements.

## Phase 2 Additions (`termtint.ansi`, `termtint.stream`)

- `src/termtint/ansi.py`: 200/200 lines (incl. `ansi_to_html`), 100% test coverage.
- `src/termtint/stream.py`: 79/200 lines, 100% test coverage.
- Neither module is imported by `import termtint` (still 6 modules on Windows, 25 transitive stdlib modules on Linux Python 3.12).

## Honest Comparison: v1.1.0 vs v2.0.0rc1

Measured on the same host (Python 3.12.10, win32):

| Metric | v1.1.0 Baseline | v2.0.0rc1 |
|:-------|----------------:|----------:|
| Import time (median of 20) | 16.62 ms | 28.94 ms (min 18.18, max 95.80) |
| Stdlib modules at import (win32) | 6 | 6 (unchanged; 0 optional modules) |
| `tracemalloc` import (cur / peak) | 832,029 / 847,540 B | 840,980 / 857,469 B |
| Wheel size | 30,292 B | 34,606 B (all 7 optional modules) |
| Sdist size | 53,525 B | 56,007 B (`docs/gallery/` removed) |
| `colored('hello world', 'green')` | 0.1053 s | 0.1494 s |
| `colored(..., style='bold')` | 0.1679 s | 0.2322 s |
| `colored(..., rgb=(255, 80, 80))` | 0.2751 s | 0.2662 s |
| `colored(..., color256=196)` | 0.1256 s | 0.1177 s |
| Static docs site size | n/a | 32,174 B (8 pages, zero JS/images) |

Note: Import time and micro-benchmark numbers fluctuate with CPU load; `colored()` overhead reflects the extra env-snapshot tuple in `_detect.should_color()` that fixes stale auto-detection across environment changes.
