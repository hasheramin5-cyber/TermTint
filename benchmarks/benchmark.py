"""Benchmark script comparing TermTint throughput and steady-state latency."""

import contextlib
import io
import sys
import time
import timeit

from termtint import (
    Style,
    colored,
    enable_color,
    print_green,
    reset_color_state,
    styled,
)
from termtint._detect import should_color

try:
    import colorama

    HAS_COLORAMA = True
except ImportError:
    HAS_COLORAMA = False


def benchmark(name: str, func, iterations: int = 100_000) -> float:
    """Run a function for N iterations and measure throughput."""
    start = time.perf_counter()
    for _ in range(iterations):
        func()
    elapsed = time.perf_counter() - start
    ops_per_sec = iterations / elapsed if elapsed > 0 else 0
    print(f"| {name:<38} | {elapsed:>8.4f}s | {ops_per_sec:>12,.0f} ops/sec |")
    return elapsed


def benchmark_steady_state(iterations: int = 50_000) -> None:
    """Measure steady-state per-call latency in AUTO detection mode."""
    reset_color_state()
    st = Style("green", style="bold")
    buf = io.StringIO()

    print("\n--- Steady-State Latency (AUTO mode, µs/call) ---")
    print("| Call                                   |     µs/call |")
    print("|----------------------------------------|-------------|")

    def _row(label: str, fn, count: int = iterations) -> None:
        us = timeit.timeit(fn, number=count) / count * 1e6
        print(f"| {label:<38} | {us:>8.3f} µs |")

    _row("should_color()", should_color)
    _row("colored('x', 'green')", lambda: colored("x", "green"))
    _row("styled('x', color='green')", lambda: styled("x", color="green"))
    _row("Style('green', style='bold').apply()", lambda: st.apply("x"))
    with contextlib.redirect_stdout(buf):
        redir_us = timeit.timeit(lambda: print_green("x"), number=20_000) / 20_000 * 1e6
    label = "print_green('x') [redirected]"
    print(f"| {label:<38} | {redir_us:>8.3f} µs |")


def main() -> None:
    iterations = 100_000
    enable_color()

    print("\n============================================================")
    print(f" TermTint Micro-Benchmark ({iterations:,} iterations)")
    print(f" Python Version: {sys.version.split()[0]} on {sys.platform}")
    print("============================================================\n")

    print("| Test Case                              | Total Time |     Throughput |")
    print("|----------------------------------------|------------|----------------|")

    benchmark(
        "TermTint colored('text', 'green')",
        lambda: colored("hello world", "green"),
        iterations,
    )
    benchmark(
        "TermTint colored(..., style='bold')",
        lambda: colored("hello world", "green", style="bold"),
        iterations,
    )
    benchmark(
        "TermTint colored(..., rgb=(255,80,80))",
        lambda: colored("hello world", rgb=(255, 80, 80)),
        iterations,
    )
    benchmark(
        "TermTint colored(..., color256=196)",
        lambda: colored("hello world", color256=196),
        iterations,
    )
    benchmark(
        "Raw ANSI string baseline",
        lambda: "\033[32mhello world\033[0m",
        iterations,
    )

    if HAS_COLORAMA:
        colorama.init(autoreset=False)
        benchmark(
            "Colorama Fore.GREEN + text + RESET",
            lambda: f"{colorama.Fore.GREEN}hello world{colorama.Style.RESET_ALL}",
            iterations,
        )
    else:
        print(
            "| Colorama (not installed)               |        N/A |            N/A |"
        )

    benchmark_steady_state()

    print("\n------------------------------------------------------------")
    print(" Note: Micro-benchmarks vary based on OS, Python version,")
    print(" hardware, and workload. TermTint prioritizes zero runtime")
    print(" dependencies, correctness, and clean functional API.")
    print("------------------------------------------------------------\n")


if __name__ == "__main__":
    main()
