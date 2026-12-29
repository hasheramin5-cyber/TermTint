# TermTint v2.0.0 Phases Tracker

| Phase | Target Version | Status | PR | Release | Notes |
|:------|:---------------|:-------|:---|:--------|:------|
| 0: Foundation | `2.0.0a1` | done | [#16](https://github.com/hasheramin5-cyber/TermTint/pull/16) | [v2.0.0a1](https://github.com/hasheramin5-cyber/TermTint/releases/tag/v2.0.0a1) | Baselines, budgets, CI hardening, CodeQL, docs-sync, governance |
| 1: Core hardening | `2.0.0a2` | done | [#19](https://github.com/hasheramin5-cyber/TermTint/pull/19) | [v2.0.0a2](https://github.com/hasheramin5-cyber/TermTint/releases/tag/v2.0.0a2) | Min Python 3.11, mypy strict, 99.48% cov, detection fix, security/fuzz |
| 2: Fast ANSI & streams | `2.0.0a3` | done | [#20](https://github.com/hasheramin5-cyber/TermTint/pull/20) | [v2.0.0a3](https://github.com/hasheramin5-cyber/TermTint/releases/tag/v2.0.0a3) | `termtint.ansi`, `termtint.stream` (macOS 3.12 skipped due to queueing) |
| 3: Cursor & progress | `2.0.0a4` | done | [#21](https://github.com/hasheramin5-cyber/TermTint/pull/21) | [v2.0.0a4](https://github.com/hasheramin5-cyber/TermTint/releases/tag/v2.0.0a4) | `termtint.cursor`, `termtint.progress`, CI concurrency/timeouts |
| 4: Logging, themes, AI | `2.0.0a5` | done | [#22](https://github.com/hasheramin5-cyber/TermTint/pull/22) | [v2.0.0a5](https://github.com/hasheramin5-cyber/TermTint/releases/tag/v2.0.0a5) | `termtint.logging` v2, `termtint.themegen`, `termtint.agent`, `--schema` (macOS 3.11 skipped due to queueing) |
| 5: Docs & website | `2.0.0b1` | done | [#23](https://github.com/hasheramin5-cyber/TermTint/pull/23) | [v2.0.0b1](https://github.com/hasheramin5-cyber/TermTint/releases/tag/v2.0.0b1) | README rewrite, gallery removed, static B&W site enabled (macOS queued/skipped) |
| 6: Release candidate | `2.0.0rc1` | in progress | TBD | TBD | Final benchmarks, v1.1.0 vs v2.0.0rc1 report, migration guide, RC release |

## Budget Snapshot

- Baseline (v1.1.0): import median 16.62 ms, 6 stdlib modules, wheel 30,292 B, sdist 53,525 B.
- Budgets enforced by `tools/check_budgets.py` in CI.

## Pending follow-ups

- [x] (Phase 3) macOS matrix in `ci.yml`: only oldest (`3.11`) and newest (`3.14`) Python supported by `requires-python`; Linux and Windows keep the full `3.11`–`3.14` matrix.
- [x] (Phase 3) Add `concurrency: group: ${{ github.workflow }}-${{ github.ref }}` with `cancel-in-progress: true` to `ci.yml`.
- [x] (Phase 3) Add `timeout-minutes: 30` to every job in `ci.yml`.
