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
- Stable release `2.0.0` (done): [#28](https://github.com/hasheramin5-cyber/TermTint/pull/28) / [v2.0.0](https://github.com/hasheramin5-cyber/TermTint/releases/tag/v2.0.0) — all 6 gates passed, see [`docs/AUDIT-2.0.0.md`](AUDIT-2.0.0.md).
- Branch `1.x` (`origin/1.x`) created at tag `v1.1.0` (`7a8c4af4ac7ed56fb898cedba5b23474fea54d69`) via GitHub Git Refs API after direct push hit GH007 email privacy (`D-009`).

## Post-2.0.0 Maintenance & Performance (`v2.0.1`)

- Task 1 (Dependabot PR [#26](https://github.com/hasheramin5-cyber/TermTint/pull/26), merged): verified upstream SHAs for `configure-pages v6.0.0`, `upload-pages-artifact v5.0.1`, `deploy-pages v5.0.1`; `Deploy GitHub Pages` run `52678443287` succeeded in 21s.
- Task 2 (`codeql.yml` SHA check, verified): `github/codeql-action` tag `v4.39.7` (`faf3e3d...`) dereferences to `536ab0cf61cdc964bbc218ac93b5274e7c297b2c`, matching both `init` and `analyze`.
- Task 3 (macOS on `main`): PR [#29](https://github.com/hasheramin5-cyber/TermTint/pull/29) added `workflow_dispatch` (14/14 green). Dispatched `ci.yml` on `main` (`52680326430`): **12/12 green**, including `macos-latest, Python 3.11` (36s) and `3.14` (39s).
- Task 4 (Hot-path perf PR [#30](https://github.com/hasheramin5-cyber/TermTint/pull/30), merged): restored hot-path speed (`colored` `10.433` → `0.900 µs`, `styled` `11.139` → `0.873 µs`, `Style.apply` `11.935` → `0.749 µs`, `should_color` `8.746` → `0.568 µs`, import median `9.39 ms`, `0` added stdlib) — see `D-010`. 14/14 checks green.
- Task 5 (`v2.0.1` release): done — [#31](https://github.com/hasheramin5-cyber/TermTint/pull/31) / [v2.0.1](https://github.com/hasheramin5-cyber/TermTint/releases/tag/v2.0.1).
- Live browser playground PR (`site/live-playground`, in progress): progressive-enhancement `try.html` + `index.html` "Try it" widget using Pyodide `314.0.8` in a Web Worker on Run only, same-origin wheel (`D-011`, `D-012`).

## Budget Snapshot

- Current measured (10x alternating fresh venvs vs v1.1.0): import median `9.39 ms` (`min 4.74 ms`) vs v1.1.0 `17.43 ms` (`min 14.70 ms`), `colored()` median `0.900 µs` vs v1.1.0 `1.073 µs`, `0` added stdlib modules.
- Source of truth: `docs/metrics.json`, synced by `tools/gen_docs.py` and enforced by `tools/check_budgets.py`.

## Pending follow-ups

- [x] (Phase 3) macOS matrix in `ci.yml`: only oldest (`3.11`) and newest (`3.14`) Python supported by `requires-python`; Linux and Windows keep the full `3.11`–`3.14` matrix.
- [x] (Phase 3) Add `concurrency: group: ${{ github.workflow }}-${{ github.ref }}` with `cancel-in-progress: true` to `ci.yml`.
- [x] (Phase 3) Add `timeout-minutes: 30` to every job in `ci.yml`.
