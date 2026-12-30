# Performance & Resource Budgets

Single source of truth: [`docs/metrics.json`](metrics.json) (synced automatically by `tools/gen_docs.py`).

## Verified Comparison (30x Alternating Fresh Venvs)

<!-- BEGIN:METRICS -->
| Metric | v1.1.0 | Current (2.0) |
|:-------|-------:|--------------:|
| Import time median (30x, 3.12.10 (win32)) | 44.65 ms (min 29.07) | 9.23 ms (min 4.94, -79.3%) |
| Stdlib modules added over `python -c pass` | 25 | 0 |
| Wheel size | — | 35,404 B (34.6 KB) |
| Sdist size | — | 57,045 B (55.7 KB) |
| Tests / coverage | — | 227 passed, 1 skipped / 99.31% |
| Optional module line cap | — | <= 200 lines each |
<!-- END:METRICS -->

## CI Budgets (+20% Over Measured Current Artifacts)

| Budget | Limit |
|:-------|------:|
| Stdlib modules added over `python -c pass` | `0` (strict allow-list) |
| Wheel size (`dist/termtint-*.whl`) | 42,485 bytes (measured 35,404 B + 20%) |
| Sdist size (`dist/termtint-*.tar.gz`) | 68,454 bytes (measured 57,045 B + 20%) |
| Static docs site (`site/`) | 64,000 bytes (measured 53,242 B + ~20%) |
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

Removing all of them from startup (Decision `D-008`) reduced TermTint's added stdlib modules from **25 to 0** and cut median import time from **44.65 ms to 9.23 ms (-79.3%)** on Windows Python 3.12.10.
