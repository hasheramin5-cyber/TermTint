"""Enforce TermTint resource and architecture budgets.

Checks:
1. Stdlib modules imported by ``import termtint`` (clean subprocess, allow-list).
2. Wheel and sdist sizes against baseline +20% budgets.
3. Optional module line cap (<= 200 lines each).
"""

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC_PKG = ROOT / "src" / "termtint"
DIST_DIR = ROOT / "dist"

ALLOWED_IMPORT_MODULES = {
    "_collections",
    "_functools",
    "_operator",
    "_sre",
    "_typing",
    "collections",
    "collections.abc",
    "contextlib",
    "copyreg",
    "enum",
    "functools",
    "itertools",
    "keyword",
    "operator",
    "re",
    "re._casefix",
    "re._compiler",
    "re._constants",
    "re._parser",
    "reprlib",
    "sys",
    "types",
    "typing",
    "typing.io",
    "typing.re",
    "warnings",
}

FORBIDDEN_IMPORT_MODULES = {
    "argparse",
    "colorsys",
    "ctypes",
    "difflib",
    "json",
    "logging",
    "threading",
    "unicodedata",
}

OPTIONAL_MODULES = (
    "ansi.py",
    "stream.py",
    "cursor.py",
    "progress.py",
    "logging.py",
    "themegen.py",
    "agent.py",
)

WHEEL_BUDGET_BYTES = 48_000  # v2.0.0a5 (all 7 optional modules) 39,855 B + ~20%
SDIST_BUDGET_BYTES = 80_000  # v2.0.0a5 (all 7 optional modules) 66,205 B + ~20%
OPTIONAL_LINE_CAP = 200


def check_import_allowlist() -> list[str]:
    """Verify ``import termtint`` loads only allow-listed stdlib modules."""
    env = os.environ.copy()
    env["PYTHONPATH"] = str(ROOT / "src")
    code = (
        "import sys; b=set(sys.modules); import termtint; "
        "a=sorted(m for m in set(sys.modules)-b if not m.startswith('termtint')); "
        "print('\\n'.join(a))"
    )
    out = subprocess.check_output([sys.executable, "-c", code], env=env, text=True)
    loaded = {line.strip() for line in out.splitlines() if line.strip()}
    errors: list[str] = []

    forbidden = sorted(loaded & FORBIDDEN_IMPORT_MODULES)
    if forbidden:
        errors.append(f"Forbidden modules loaded at import: {forbidden}")

    unexpected = sorted(loaded - ALLOWED_IMPORT_MODULES)
    if unexpected:
        errors.append(f"Unexpected modules loaded at import: {unexpected}")

    print(f"Import modules ({len(loaded)}): {', '.join(sorted(loaded))}")
    return errors


def check_optional_line_caps() -> list[str]:
    """Verify each optional module stays within the 200-line cap."""
    errors: list[str] = []
    for name in OPTIONAL_MODULES:
        path = SRC_PKG / name
        if not path.exists():
            continue
        lines = len(path.read_text(encoding="utf-8").splitlines())
        print(f"Optional module {name}: {lines}/{OPTIONAL_LINE_CAP} lines")
        if lines > OPTIONAL_LINE_CAP:
            errors.append(
                f"{name} has {lines} lines (cap is {OPTIONAL_LINE_CAP})."
            )
    return errors


def check_dist_sizes() -> list[str]:
    """Verify built wheel and sdist stay within size budgets."""
    errors: list[str] = []
    if not DIST_DIR.exists():
        print("dist/ missing; skipping size check.")
        return errors

    wheels = sorted(DIST_DIR.glob("*.whl"))
    sdists = sorted(DIST_DIR.glob("*.tar.gz"))

    if wheels:
        whl = wheels[-1]
        size = whl.stat().st_size
        print(f"Wheel {whl.name}: {size}/{WHEEL_BUDGET_BYTES} bytes")
        if size > WHEEL_BUDGET_BYTES:
            errors.append(
                f"Wheel {whl.name} is {size} bytes (budget {WHEEL_BUDGET_BYTES})."
            )
    if sdists:
        sdist = sdists[-1]
        size = sdist.stat().st_size
        print(f"Sdist {sdist.name}: {size}/{SDIST_BUDGET_BYTES} bytes")
        if size > SDIST_BUDGET_BYTES:
            errors.append(
                f"Sdist {sdist.name} is {size} bytes (budget {SDIST_BUDGET_BYTES})."
            )
    return errors


def main() -> int:
    errors: list[str] = []
    errors.extend(check_import_allowlist())
    errors.extend(check_optional_line_caps())
    errors.extend(check_dist_sizes())
    if errors:
        for err in errors:
            print(f"BUDGET ERROR: {err}", file=sys.stderr)
        return 1
    print("All budgets passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
