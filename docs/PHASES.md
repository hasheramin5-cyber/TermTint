# TermTint v2.0.0 Phases Tracker

| Phase | Target Version | Status | PR | Release | Notes |
|:------|:---------------|:-------|:---|:--------|:------|
| 0: Foundation | `2.0.0a1` | done | [#16](https://github.com/hasheramin5-cyber/TermTint/pull/16) | [v2.0.0a1](https://github.com/hasheramin5-cyber/TermTint/releases/tag/v2.0.0a1) | Baselines, budgets, CI hardening, CodeQL, docs-sync, governance |
| 1: Core hardening | `2.0.0a2` | in progress | TBD | TBD | Min Python 3.11, mypy strict, 95% cov, detection fix, security/fuzz |
| 2: Fast ANSI & streams | `2.0.0a3` | pending | — | — | `termtint.ansi`, `termtint.stream`, benchmarks |
| 3: Cursor & progress | `2.0.0a4` | pending | — | — | `termtint.cursor`, `termtint.progress` |
| 4: Logging, themes, AI | `2.0.0a5` | pending | — | — | `termtint.logging` v2, `termtint.themegen`, `termtint.agent`, CLI |
| 5: Docs & website | `2.0.0b1` | pending | — | — | README rewrite, static B&W site, Pages workflow |
| 6: Release candidate | `2.0.0rc1` | pending | — | — | Full matrix, v1.1.0 vs v2.0.0rc1 report, final migration guide |

## Budget Snapshot

- Baseline (v1.1.0): import median 16.62 ms, 6 stdlib modules, wheel 30,292 B, sdist 53,525 B.
- Budgets enforced by `tools/check_budgets.py` in CI.
