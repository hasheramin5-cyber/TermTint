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
