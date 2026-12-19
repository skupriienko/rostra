"""Rust-first dispatch layer with exact pure-Python fallback parity."""

from __future__ import annotations

import time
from collections.abc import Mapping, Sequence
from typing import Any

from . import fallback
from .worker import call_worker, find_worker_binary


def using_rust_backend() -> bool:
    """Return True if the compiled Pure Safe Rust worker binary is active."""
    return find_worker_binary() is not None


def _dispatch(op: str, payload: dict[str, Any], backend: str) -> dict[str, Any] | None:
    if backend == "python":
        return None
    if backend in ("auto", "rust"):
        res = call_worker(op, payload)
        if res is not None:
            return res
        if backend == "rust":
            raise RuntimeError("Rust worker binary 'rostra-worker' is unavailable")
        return None
    raise ValueError(f"Unknown backend '{backend}'. Expected 'auto', 'rust', or 'python'.")


def solve_dung_raw(
    nodes: Sequence[str | Mapping[str, Any]],
    edges: Sequence[Sequence[str] | Mapping[str, Any]],
    *,
    backend: str = "auto",
) -> dict[str, Any]:
    """Solve Dung's Grounded Semantics via Rust worker or exact Python fallback."""
    norm_nodes, norm_edges = fallback.normalize_dung_payload(nodes, edges)
    res = _dispatch("solve_dung", {"nodes": norm_nodes, "edges": norm_edges}, backend)
    return res if res is not None else fallback.solve_dung(norm_nodes, norm_edges)


def audit_turn_raw(
    text: str,
    *,
    motion: str = "",
    act: str = "ASSERT",
    prior_text: str = "",
    has_evidence_ref: bool = False,
    backend: str = "auto",
) -> dict[str, Any]:
    """Audit a debate turn for fallacies, drift, sycophancy, novelty, and Pozner-Dodd."""
    payload = {
        "motion": motion,
        "act": act,
        "text": text,
        "prior_text": prior_text,
        "has_evidence_ref": has_evidence_ref,
    }
    res = _dispatch("audit_turn", payload, backend)
    return (
        res
        if res is not None
        else fallback.audit_turn(
            motion=motion,
            act=act,
            text=text,
            prior_text=prior_text,
            has_evidence_ref=has_evidence_ref,
        )
    )


def compress_wire_raw(
    claim: str,
    *,
    turn_id: str = "T0",
    speaker: str = "Agent",
    act: str = "CLAIM",
    target: str = "NONE",
    data_ref: str = "NONE",
    warrant: str = "",
    max_claim_words: int = 20,
    backend: str = "auto",
) -> dict[str, Any]:
    """Compress a debate turn into an `@turn` STE-100 wire frame via Rust or Python."""
    payload = {
        "turn_id": turn_id,
        "speaker": speaker,
        "act": act,
        "target": target,
        "claim": claim,
        "data_ref": data_ref,
        "warrant": warrant,
        "max_claim_words": max_claim_words,
    }
    res = _dispatch("compress_wire", payload, backend)
    return (
        res
        if res is not None
        else fallback.compress_wire(
            turn_id=turn_id,
            speaker=speaker,
            act=act,
            target=target,
            claim=claim,
            data_ref=data_ref,
            warrant=warrant,
            max_claim_words=max_claim_words,
        )
    )


def benchmark_backends(iterations: int = 200) -> dict[str, Any]:
    """Benchmark pure-Python fallback vs Pure Safe Rust worker latency."""
    iters = max(1, min(int(iterations), 5000))
    sample_nodes = [
        {"id": "A", "stance": "PRO", "evidence_weight": 0.9},
        {"id": "B", "stance": "CON", "evidence_weight": 0.8},
        {"id": "C", "stance": "PRO", "evidence_weight": 0.7},
    ]
    sample_edges = [
        {"source": "A", "target": "B", "relation": "attack"},
        {"source": "B", "target": "C", "relation": "attack"},
    ]
    sample_motion = "Adopt persistent Rust worker pipe for low latency"
    sample_text = (
        "Latency stayed below 12 ms p99 across 1000 worker calls because the pipe avoids respawn."
    )

    t0 = time.perf_counter()
    for _ in range(iters):
        fallback.solve_dung(sample_nodes, sample_edges)
        fallback.audit_turn(sample_motion, "OPENING", sample_text, "", True)
        fallback.compress_wire(
            "T1", "Pro", "OPENING", "Motion", sample_text, "BENCH-1", "Pipe avoids fork", 20
        )
    py_us = ((time.perf_counter() - t0) / iters) * 1_000_000.0

    rust_avail = using_rust_backend()
    rust_us: float | None = None
    if rust_avail:
        rust_iters = min(iters, 100)
        t1 = time.perf_counter()
        for _ in range(rust_iters):
            solve_dung_raw(sample_nodes, sample_edges, backend="rust")
            audit_turn_raw(
                sample_text,
                motion=sample_motion,
                act="OPENING",
                has_evidence_ref=True,
                backend="rust",
            )
            compress_wire_raw(
                sample_text,
                turn_id="T1",
                speaker="Pro",
                act="OPENING",
                target="Motion",
                data_ref="BENCH-1",
                warrant="Pipe avoids fork",
                backend="rust",
            )
        rust_us = ((time.perf_counter() - t1) / rust_iters) * 1_000_000.0

    speedup = round(py_us / rust_us, 2) if (rust_us is not None and rust_us > 0) else None
    return {
        "ok": True,
        "iterations": iters,
        "rust_available": rust_avail,
        "rust_forbid_unsafe": True,
        "backend_active": "rust" if rust_avail else "python",
        "python_us_per_call": round(py_us, 2),
        "rust_us_per_call": round(rust_us, 2) if rust_us is not None else None,
        "speedup": speedup,
    }


__all__ = [
    "audit_turn_raw",
    "benchmark_backends",
    "compress_wire_raw",
    "solve_dung_raw",
    "using_rust_backend",
]
