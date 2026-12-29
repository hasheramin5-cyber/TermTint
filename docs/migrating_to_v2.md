# Migrating from TermTint v1.x to v2.0.0

TermTint v2.0.0 is designed to be backward compatible with v1.x. Any intentional breaking changes introduced during the v2.0.0 pre-release series will be documented here.

## Summary of Breaking Changes

_None in `2.0.0a1` (Foundation)._

## Minimum Python Version

To be confirmed and updated in Phase 1 (`2.0.0a2`).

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
