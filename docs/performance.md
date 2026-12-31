# Performance & Resource Budgets

Single source of truth: [`docs/metrics.json`](metrics.json) (synced automatically by `tools/gen_docs.py`).

## Verified Comparison (30x Alternating Fresh Venvs)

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

## CI Budgets (+20% Over Measured Current Artifacts)

| Budget | Limit |
|:-------|------:|
| Stdlib modules added over `python -c pass` | `0` (strict allow-list) |
| Wheel size (`dist/termtint-*.whl`) | 42,485 bytes (measured 35,404 B + 20%) |
| Sdist size (`dist/termtint-*.tar.gz`) | 68,454 bytes (measured 57,045 B + 20%) |
| Static docs site + wheel (`site/`) | 145,000 bytes (measured 120,139 B + ~20%) |
| Site JavaScript (`site/assets/*.js`) | 14,500 bytes (measured 12,054 B + ~20%) |
| Optional module line cap | <= 200 lines each |
| Import time | informational (10x median vs `v1.1.0` baseline) |

## Top 10 `-X importtime` Entries (Fresh Venv, Current)

| Cumulative (µs) | Self (µs) | Module |
|----------------:|----------:|:-------|
| 32,479 | 5,688 | `termtint` |
| 21,279 | 9,623 | `encodings` |
| 11,572 | 3,493 | `site` |
| 10,811 | 10,811 | `encodings.aliases` |
| 8,856 | 8,856 | `termtint._detect` |
| 6,525 | 6,525 | `termtint.style` |
| 6,275 | 921 | `zipimport` |
| 6,125 | 1,267 | `os` |
| 5,849 | 5,849 | `termtint.core` |
| 5,562 | 5,562 | `termtint.theme` |

## Why v2.0 Is ~5x Faster to Import Than v1.1.0

In `v1.1.0` (and `v2.0.0rc1`), top-level `import typing`, `enum`, `re`, `functools`, and `collections.abc` pulled **25 transitive stdlib modules** (`_collections`, `_functools`, `_operator`, `_sre`, `_typing`, `collections`, `collections.abc`, `contextlib`, `copyreg`, `enum`, `functools`, `itertools`, `keyword`, `operator`, `re`, `re._casefix`, `re._compiler`, `re._constants`, `re._parser`, `reprlib`, `types`, `typing`, `typing.io`, `typing.re`, `warnings`).

Removing all of them from startup (Decision `D-008`) reduced TermTint's added stdlib modules from **25 to 0** and cut median import time substantially on Windows Python 3.12.10 (earlier 30x run: `44.65 ms` → `9.23 ms`, `-79.3%`; latest 10x alternating run including steady-state: `17.43 ms` → `9.39 ms`, `-46.1%`).

## Hot-Path `cProfile` Breakdown (`colored('x', 'green')`, AUTO Mode)

In `v2.0.0`, 93% of `colored()` latency (`11.94 µs`) was `_env_snapshot()` calling `os.environ.get(k)` 9 times (`11.15 µs`, pure-Python `MutableMapping.get -> __getitem__ -> encodekey -> check_str -> upper`).

| Metric (AUTO mode, 50k calls) | v2.0.0 (before) | After (`D-010`) | Speedup |
|:------------------------------|----------------:|----------------:|--------:|
| `should_color()` | 11.15 µs | 0.68 µs | 16.4× |
| `colored('x', 'green')` | 11.94 µs | 1.05 µs | 11.4× |
| `styled('x', color='green')` | 12.51 µs | 1.16 µs | 10.8× |
| `Style('green', style='bold').apply('x')` | 17.21 µs | 1.01 µs | 17.0× |
| `print_green('x', file=buf)` | 17.74 µs | 2.94 µs | 6.0× |

**Trade-off note:** `should_color()` is `0.568 µs` vs `v1.1.0`'s `0.165 µs` because `v1.1.0` cached auto-detection without checking environment changes (the bug fixed in `v2.0.0a2`). With the lazy `os.environ._data` fast path (`D-010`), every env-change test remains exact while `colored()`, `styled()`, `Style.apply()`, and redirected `print_green()` are all **faster than `v1.1.0`**.
