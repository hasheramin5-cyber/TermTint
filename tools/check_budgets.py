"""Enforce TermTint resource and architecture budgets.

Checks:
1. Stdlib modules added by ``import termtint`` vs ``python -c pass`` (must be 0).
2. Wheel and sdist sizes against measured baseline + 20% budgets.
3. Optional module line cap (<= 200 lines each).
4. Informational import-time median (10 runs) compared to v1.1.0 baseline.
"""

import json
import os
import statistics
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC_PKG = ROOT / "src" / "termtint"
DIST_DIR = ROOT / "dist"
METRICS_PATH = ROOT / "docs" / "metrics.json"

ALLOWED_IMPORT_MODULES: set[str] = set()

FORBIDDEN_IMPORT_MODULES = {
    "argparse",
    "collections",
    "colorsys",
    "ctypes",
    "difflib",
    "enum",
    "functools",
    "json",
    "logging",
    "re",
    "threading",
    "typing",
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

WHEEL_BUDGET_BYTES = 42_485  # measured 35,404 B + 20%
SDIST_BUDGET_BYTES = 68_454  # measured 57,045 B + 20%
SITE_TOTAL_BUDGET_BYTES = 145_000  # measured 120,139 B (incl. wheel) + ~20%
SITE_JS_BUDGET_BYTES = 14_500  # measured 12,054 B + ~20%
OPTIONAL_LINE_CAP = 200


def check_import_allowlist() -> list[str]:
    """Verify ``import termtint`` adds zero stdlib modules over ``pass``."""
    env = os.environ.copy()
    env["PYTHONPATH"] = str(ROOT / "src")
    m_pass = "import sys; print(chr(10).join(sys.modules))"
    m_imp = "import sys, termtint; print(chr(10).join(sys.modules))"
    base = set(
        subprocess.check_output([sys.executable, "-c", m_pass], env=env, text=True)
        .splitlines()
    )
    after = set(
        subprocess.check_output([sys.executable, "-c", m_imp], env=env, text=True)
        .splitlines()
    )
    added = sorted(m for m in (after - base) if not m.startswith("termtint"))
    loaded = set(added)
    errors: list[str] = []

    forbidden = sorted(loaded & FORBIDDEN_IMPORT_MODULES)
    if forbidden:
        errors.append(f"Forbidden modules loaded at import: {forbidden}")

    unexpected = sorted(loaded - ALLOWED_IMPORT_MODULES)
    if unexpected:
        errors.append(f"Unexpected modules added at import: {unexpected}")

    print(f"Stdlib modules added over 'pass' ({len(added)}): {added}")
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
            errors.append(f"{name} has {lines} lines (cap is {OPTIONAL_LINE_CAP}).")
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


def check_site_budgets() -> list[str]:
    """Verify generated site (with wheel) and JS assets stay within budgets."""
    errors: list[str] = []
    if not DIST_DIR.exists() or not list(DIST_DIR.glob("*.whl")):
        print("dist wheel missing; skipping site budget check.")
        return errors

    sys.path.insert(0, str(ROOT / "tools"))
    from build_site import build_site

    with tempfile.TemporaryDirectory(prefix="tt_site_budget_") as tmp:
        dest = build_site(Path(tmp), require_wheel=True)
        total = sum(p.stat().st_size for p in dest.rglob("*") if p.is_file())
        js_total = sum(p.stat().st_size for p in (dest / "assets").glob("*.js"))
        print(f"Site total (with wheel): {total}/{SITE_TOTAL_BUDGET_BYTES} bytes")
        print(f"Site JS assets: {js_total}/{SITE_JS_BUDGET_BYTES} bytes")
        if total > SITE_TOTAL_BUDGET_BYTES:
            errors.append(
                f"Site total is {total} bytes (budget {SITE_TOTAL_BUDGET_BYTES})."
            )
        if js_total > SITE_JS_BUDGET_BYTES:
            errors.append(
                f"Site JS is {js_total} bytes (budget {SITE_JS_BUDGET_BYTES})."
            )
    return errors


def report_import_time() -> None:
    """Print informational import-time median (10 runs) vs v1.1.0 baseline."""
    env = os.environ.copy()
    env["PYTHONPATH"] = str(ROOT / "src")
    code = (
        "import time; t0=time.perf_counter(); import termtint; "
        "print((time.perf_counter()-t0)*1000)"
    )
    samples = [
        float(
            subprocess.check_output([sys.executable, "-c", code], env=env, text=True)
            .strip()
        )
        for _ in range(10)
    ]
    med = statistics.median(samples)
    baseline_note = ""
    if METRICS_PATH.exists():
        data = json.loads(METRICS_PATH.read_text(encoding="utf-8"))
        base_med = data.get("v1_1_0", {}).get("median_ms")
        if base_med:
            pct = ((med - base_med) / base_med) * 100
            baseline_note = f" (vs v1.1.0 {base_med:.2f} ms: {pct:+.1f}%)"
    print(
        f"Import time info (10x): min={min(samples):.2f} ms, "
        f"median={med:.2f} ms{baseline_note}"
    )


def main() -> int:
    errors: list[str] = []
    errors.extend(check_import_allowlist())
    errors.extend(check_optional_line_caps())
    errors.extend(check_dist_sizes())
    errors.extend(check_site_budgets())
    report_import_time()
    if errors:
        for err in errors:
            print(f"BUDGET ERROR: {err}", file=sys.stderr)
        return 1
    print("All budgets passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
