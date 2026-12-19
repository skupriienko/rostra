#!/usr/bin/env python3
"""Quickstart example for rostra: Dung AF solver, rationale debate, and collaborative review."""

from __future__ import annotations

import rostra


def main() -> None:
    dung = rostra.solve_dung_raw(["A", "B", "C"], [["A", "B"], ["B", "C"]])
    assert dung["grounded_ids"] == ["A", "C"]
    assert dung["rejected_ids"] == ["B"]
    print("Dung grounded:", dung["grounded_ids"], "rejected:", dung["rejected_ids"])

    verdict = rostra.debate_rationale_layers(
        motion="Adopt line-delimited JSON worker over raw C-ABI",
        options=[
            {
                "name": "SafeRustWorker",
                "scores": {"safety": 9.5, "latency": 8.5, "simplicity": 8.0},
                "complexity": 2.0,
                "evidence": "Zero raw-pointer blocks; latency < 1 ms p99 across 200 calls.",
                "risk": "Pipe serialization adds ~80 us per call.",
                "falsifier": "Rollback if pipe latency > 5 ms p99.",
            },
            {
                "name": "RawFFI",
                "scores": {"safety": 4.0, "latency": 9.5, "simplicity": 4.5},
                "complexity": 6.0,
                "evidence": "Direct ABI saves 80 us but introduces memory-safety surface.",
                "risk": "Segfault or ABI mismatch aborts host process.",
                "falsifier": "Abort if any crash or sanitizer violation occurs.",
            },
        ],
    )
    assert verdict["winner"] == "SafeRustWorker"
    print(
        "Debate winner:",
        verdict["winner"],
        verdict["consensus_status"],
        verdict["receipt_sha256"][:12],
    )

    review = rostra.run_collaborative_review(
        "API Gateway v2",
        medium="roundtable",
        target_kind="tool",
        brief="Zero-downtime rollout with rollback telemetry.",
    )
    assert review["verdict"]
    print(
        "Collaborative review:",
        review["verdict"],
        review["composite_score"],
        len(review["action_plan"]),
    )


if __name__ == "__main__":
    main()
