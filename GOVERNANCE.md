# Governance

## Maintainers

- **Lead Maintainer**: `@hasheramin5-cyber`

## Mission Guardrails

All decisions and pull requests must preserve TermTint's core mission:

- Zero runtime dependencies (Python standard library only).
- Tiny `import termtint` with no import-time side effects.
- New capabilities live in optional lazy-imported modules (<= 200 lines each).
- Backward compatibility within major versions.

## How Outside Pull Requests Are Reviewed

1. CI checks (tests, lint, type checks, docs-sync, budgets, CodeQL) must pass.
2. Changes must include tests and matching documentation updates.
3. Maintainer reviews API surface, dependency rules, and backward compatibility.
4. Accepted PRs are merged with a merge commit (preserving commit history) or squash when requested.

## Succession

If the lead maintainer is inactive for an extended period (6+ months) and unresponsive to GitHub issues, a regular contributor with a track record of reviewed PRs may request co-maintainership via a GitHub issue.
