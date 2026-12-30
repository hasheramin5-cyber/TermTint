# TermTint v2.0.0 Phases Tracker

| Phase | Target Version | Status | PR | Release | Notes |
|:------|:---------------|:-------|:---|:--------|:------|
| 0: Foundation | `2.0.0a1` | done | [#16](https://github.com/hasheramin5-cyber/TermTint/pull/16) | [v2.0.0a1](https://github.com/hasheramin5-cyber/TermTint/releases/tag/v2.0.0a1) | Baselines, budgets, CI hardening, CodeQL, docs-sync, governance |
| 1: Core hardening | `2.0.0a2` | done | [#19](https://github.com/hasheramin5-cyber/TermTint/pull/19) | [v2.0.0a2](https://github.com/hasheramin5-cyber/TermTint/releases/tag/v2.0.0a2) | Min Python 3.11, mypy strict, 99.48% cov, detection fix, security/fuzz |
| 2: Fast ANSI & streams | `2.0.0a3` | done | [#20](https://github.com/hasheramin5-cyber/TermTint/pull/20) | [v2.0.0a3](https://github.com/hasheramin5-cyber/TermTint/releases/tag/v2.0.0a3) | `termtint.ansi`, `termtint.stream` (macOS 3.12 skipped due to queueing) |
| 3: Cursor & progress | `2.0.0a4` | done | [#21](https://github.com/hasheramin5-cyber/TermTint/pull/21) | [v2.0.0a4](https://github.com/hasheramin5-cyber/TermTint/releases/tag/v2.0.0a4) | `termtint.cursor`, `termtint.progress`, CI concurrency/timeouts |
| 4: Logging, themes, AI | `2.0.0a5` | done | [#22](https://github.com/hasheramin5-cyber/TermTint/pull/22) | [v2.0.0a5](https://github.com/hasheramin5-cyber/TermTint/releases/tag/v2.0.0a5) | `termtint.logging` v2, `termtint.themegen`, `termtint.agent`, `--schema` (macOS 3.11 skipped due to queueing) |
| 5: Docs & website | `2.0.0b1` | done | [#23](https://github.com/hasheramin5-cyber/TermTint/pull/23) | [v2.0.0b1](https://github.com/hasheramin5-cyber/TermTint/releases/tag/v2.0.0b1) | README rewrite, gallery removed, static B&W site enabled (macOS queued/skipped) |
| 6: Release candidate | `2.0.0rc1` | done | [#24](https://github.com/hasheramin5-cyber/TermTint/pull/24) | [v2.0.0rc1](https://github.com/hasheramin5-cyber/TermTint/releases/tag/v2.0.0rc1) | Final benchmarks, v1.1.0 vs v2.0.0rc1 report, migration guide, RC release |

## Post-RC Audit & Hardening

- Dependabot PRs #17 and #18 closed (version mismatch between `init` and `analyze`); `codeql.yml` bumped together to `v4.39.7` and `dependabot.yml` switched to monthly + grouped `github-actions`.
- Architecture audit and hardening PR ([#25](https://github.com/hasheramin5-cyber/TermTint/pull/25), merged): removed startup stdlib imports (`0` added over `python -c pass`), hardened `ansi_to_html()`, reconciled budgets and generated metrics from `docs/metrics.json`, moved macOS CI to `pull_request` + weekly schedule, removed `release` trigger from `pages.yml`.
- README and CuRust-style website PR ([#27](https://github.com/hasheramin5-cyber/TermTint/pull/27), merged): 2 verified badge rows, `<= 6` `##` headings, verified `colorama 0.4.6` / `termcolor 3.4.0` comparison, monochrome site with `colors.html` (all 16 colors fg/bg, 8 styles, 5 roles, 256-color grid, true-color gradient), `SITE_BUDGET_BYTES = 64,000`.
- Stable release `2.0.0` (in progress): all 6 gates passed — see [`docs/AUDIT-2.0.0.md`](AUDIT-2.0.0.md).
- Branch `1.x` (`origin/1.x`) created at tag `v1.1.0` (`7a8c4af4ac7ed56fb898cedba5b23474fea54d69`) via GitHub Git Refs API after direct push hit GH007 email privacy (`D-009`).

## Budget Snapshot

- Current measured (30x alternating fresh venvs vs v1.1.0): import median `9.23 ms` (`min 4.94 ms`) vs v1.1.0 `44.65 ms` (`min 29.07 ms`), `0` added stdlib modules, wheel `35,404 B`, sdist `57,045 B`.
- Source of truth: `docs/metrics.json`, synced by `tools/gen_docs.py` and enforced by `tools/check_budgets.py`.

## Pending follow-ups

- [x] (Phase 3) macOS matrix in `ci.yml`: only oldest (`3.11`) and newest (`3.14`) Python supported by `requires-python`; Linux and Windows keep the full `3.11`–`3.14` matrix.
- [x] (Phase 3) Add `concurrency: group: ${{ github.workflow }}-${{ github.ref }}` with `cancel-in-progress: true` to `ci.yml`.
- [x] (Phase 3) Add `timeout-minutes: 30` to every job in `ci.yml`.
