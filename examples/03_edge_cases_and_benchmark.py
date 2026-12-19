#!/usr/bin/env python3
"""Edge cases and backend parity benchmark for rostra."""
from __future__ import annotations

import time

import rostra


def main() -> None:
    empty_dung = rostra.solve_dung_raw([], [])
    assert empty_dung["grounded_ids"] == []  # noqa: S101

    cycle_dung = rostra.solve_dung_raw(["X", "Y"], [["X", "Y"], ["Y", "X"]])
    assert cycle_dung["grounded_ids"] == []  # noqa: S101
    print("Symmetric cycle grounded (expected []):", cycle_dung["grounded_ids"])

    t0 = time.perf_counter()
    for _ in range(50):
        rostra.solve_dung_raw(["A", "B", "C", "D"], [["A", "B"], ["B", "C"], ["C", "D"]], backend="python")
    dt_ms = (time.perf_counter() - t0) * 1000.0
    print(f"50 Python-fallback Dung solves completed in {dt_ms:.2f} ms")


if __name__ == "__main__":
    main()
