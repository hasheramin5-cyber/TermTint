# Security Policy

## Supported versions

Security fixes are applied to the latest released stable version and active v2 pre-releases.

| Version | Supported |
|:--------|:----------|
| 2.0.x    | Yes       |
| 1.1.x   | Yes       |
| < 1.1   | No        |

## Reporting a vulnerability

Please do **not** report security problems in a public issue.

Use GitHub's private reporting instead:

1. Open the [Security tab](https://github.com/hasheramin5-cyber/TermTint/security) of this repository.
2. Click **Report a vulnerability**.
3. Describe the problem, the affected version, and reproduction steps if possible.

You can expect an acknowledgement within a few days. Once a fix is ready, it will be
released and the report will be credited unless you prefer to stay anonymous.

## Scope & Threat Model

TermTint is a zero-runtime-dependency library that builds ANSI escape sequences
and reads terminal environment variables (`NO_COLOR`, `FORCE_COLOR`, `CLICOLOR_FORCE`,
`COLORTERM`, `TERM`).

- **Untrusted text**: TermTint does **not** sanitize untrusted input containing raw ANSI
  escape sequences. When displaying or logging untrusted text, pass it through
  `strip_ansi()` first.
- **In-scope reports**: crashes, hangs, or ReDoS caused by crafted input to
  `strip_ansi()`, `visible_len()`, or validation functions; unsafe behaviour in the
  Windows console (`ctypes`) integration.
