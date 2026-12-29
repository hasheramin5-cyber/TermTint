# Migrating from TermTint v1.x to v2.0.0

TermTint v2.0.0 is designed to be backward compatible with v1.x. Any intentional breaking changes introduced during the v2.0.0 pre-release series will be documented here.

## Summary of Breaking Changes

- **Minimum Python version is now 3.11** (Python 3.9 and 3.10 reached EOL in Oct 2025 and Oct 2026 respectively).

## Minimum Python Version

`requires-python = ">=3.11"` (verified against `devguide.python.org/versions/` in December 2026).

## New Optional Modules

Added progressively across Phases 2–4. None are imported by `import termtint`:

- `termtint.ansi` (Phase 2)
- `termtint.stream` (Phase 2)
- `termtint.cursor` (Phase 3)
- `termtint.progress` (Phase 3)
- `termtint.logging` (expanded in Phase 4)
- `termtint.themegen` (Phase 4)
- `termtint.agent` (Phase 4)

## Deprecations

_None yet._
