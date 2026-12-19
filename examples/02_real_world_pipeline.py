#!/usr/bin/env python3
"""Real-world pipeline example for rostra: turn auditing, wire compression, and Dung AF resolution."""
from __future__ import annotations

import rostra


def main() -> None:
    audit_ok = rostra.audit_turn_raw(
        "Latency dropped by 42% after switching to line-delimited JSON stdio.",
        motion="Select worker IPC protocol",
        act="ASSERT",
        has_evidence_ref=True,
    )
    print("Clean turn audit passed:", audit_ok.get("passed", True))

    wire = rostra.compress_wire_raw(
        "Benchmarks show 0.08 ms p99 overhead with zero raw-pointer surface.",
        turn_id="T1",
        speaker="Systems",
        act="CLAIM",
        data_ref="bench:ipc-2026",
    )
    print("STE-100 wire frame:", wire.get("wire", wire))

    dung = rostra.solve_dung_raw(
        ["IPC_Safe", "IPC_Raw", "Latency_Claim"],
        [["IPC_Safe", "IPC_Raw"], ["IPC_Raw", "Latency_Claim"]],
    )
    assert "IPC_Safe" in dung["grounded_ids"]  # noqa: S101
    print("Grounded arguments:", dung["grounded_ids"])


if __name__ == "__main__":
    main()
