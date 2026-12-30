# TermTint 2.0.0 Release Audit

**Date:** 2026-12-30  
**Commit audited:** `f907d15` (`main`, after PR #25 and PR #27)  
**Decision:** **PASS — Release `2.0.0` (stable)**

## Gate Results

| # | Gate | Status | Evidence |
|:-:|:-----|:-------|:---------|
| 1 | All required CI checks green on `main` (including `docs-sync` and `budgets`) | PASS | `CI` run `52674031597` (Ubuntu/Windows 3.11–3.14, Budgets `0` added stdlib, Docs sync), `CodeQL` run `52674031564`, `Deploy GitHub Pages` run `52674031524` all green. macOS 3.11 & 3.14 passed on PR #25 with identical runtime code; macOS is excluded on `push` to `main` per workflow policy. |
| 2 | Median import cost within `+15%` of `v1.1.0` (same method) | PASS | 30x alternating fresh virtualenvs on Windows Python `3.12.10`: `v1.1.0` median `44.65 ms` (min `29.07 ms`) vs current `9.23 ms` (min `4.94 ms`), **`-79.3%`**. Added stdlib modules reduced from `25` to **`0`**. |
| 3 | README and site numbers generated and true; comparison cells verified | PASS | Metrics synced from `docs/metrics.json` and `pyproject.toml` via `tools/gen_docs.py` and `tools/build_site.py` (enforced by `docs-sync`). Comparison verified against PyPI on 2026-12-30 (`colorama 0.4.6`, `termcolor 3.4.0`). |
| 4 | No open high or critical code-scanning alerts | PASS | `gh api "repos/hasheramin5-cyber/TermTint/code-scanning/alerts?state=open"` returned `[]` (0 open alerts). |
| 5 | Dependabot PRs #17 and #18 resolved | PASS | Both closed with explanation (CodeQL `init`/`analyze` v3/v4 mismatch; branches preserved). Both bumped together to `v4.39.7` in `codeql.yml`, and `.github/dependabot.yml` switched to monthly + grouped `github-actions` (`D-007`). Note: new grouped Dependabot PR #26 is open for post-release review. |
| 6 | Branch `1.x` exists; `docs/migrating_to_v2.md` complete with `requires-python >=3.11` | PASS | Remote branch `origin/1.x` points at `v1.1.0` (`7a8c4af4ac7ed56fb898cedba5b23474fea54d69`), created via GitHub Git Refs API (`D-009`). `docs/migrating_to_v2.md` documents `requires-python = ">=3.11"`, all optional modules, and detection changes. |

## Follow-up Notes

- New grouped Dependabot PR **#26** (`github-actions`) is open for maintainer review after `v2.0.0`.
- Specific terminal emulators (Terminal.app, iTerm2, GNOME Terminal, Windows Terminal, ConEmu, tmux, screen), macOS Python `3.12`/`3.13`, Linux ARM, and ZWJ emoji widths remain listed under **Still unverified** in `README.md` and the docs site.
