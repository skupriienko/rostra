# rostra

[![Version](https://img.shields.io/badge/version-1.2.0-blue.svg)](https://github.com/skupriienko/rostra/releases)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-blue.svg)](LICENSE)

Multi-agent debates often collapse into sycophantic consensus, circular arguments, or unverified rulings. `rostra` eliminates ungrounded agent agreement with a deterministic Dung Abstract Argumentation Framework (AF) solver, a 164-entry (8-tradition) fallacy and communication-science catalog, four structured adversarial/collaborative arenas, an 11-command CLI, and a 9-tool Stdio JSON-RPC 2.0 MCP server backed by a `#![forbid(unsafe_code)]` Pure Safe Rust worker (`rostra-worker --worker`).

## The Problem

Unstructured multi-agent debate loops produce sycophantic agreement, circular attacks, and unverified conclusions without formal grounded semantics or fallacy strikes.

```text
  Motion + Opening Claims + Attacks
        |
        v  rostra (audit_turn + Dung AF solver)
  164-Entry Fallacy/Comm Catalog --> Grounded Extension + Minority Shield
        |
        v
  Verifiable Ruling Receipt (SHA-256)
```

## Competitive Comparison Matrix

| Capability | `rostra` | `AutoGen` Debate | `CrewAI` | `LangGraph` |
| :--- | :--- | :--- | :--- | :--- |
| Runtime dependencies | `0` (pure stdlib) | Heavy (maintenance mode) | Heavy | Heavy |
| Dung grounded AF solver | Built-in + Safe Rust | None | None | None |
| 164-entry fallacy/comm catalog | Built-in (8 traditions) | None | None | None |
| Minority dissent protection | Built-in | None | None | Custom |
| Built-in Stdio MCP | 9 tools | Separate | Separate | Separate |

See [Architecture](docs/ARCHITECTURE.md) and [Competitive Research](docs/COMPETITIVE_RESEARCH.md).

## Key Capabilities

- **Dung Grounded Semantics Solver (`solve_dung_raw`):** Evidence-weighted, support-augmented Dung AF solver with reinstatement tracking, minority-shield protection, and disagreement-collapse detection.
- **Three Multi-Subagent Arenas with Communication-Science Mechanics:**
  - `RationaleLayerArena` / `debate_rationale_layers`: L1–L5 subagent counsel + Rules of the Road + Sunstein Blind Pre-Commit + Pozner-Dodd Cross-Exam + Point of Order fallacy strikes + Dung/MCDA ruling + discarded options rationale + minority report.
  - `CodeReviewTribunal` / `run_code_review_tribunal`: Author, Skeptic, Security Sentinel, and Arbiter counsels resolving findings vs. verified mitigations.
  - `RedTeamCrucible` / `run_redteam_crucible`: Red Team Lead, Blue Team Defender, Chaos Verifier, and Crucible Judge evaluating attack vectors vs. defense controls.
  - `CollaborativeReviewTeam` / `run_collaborative_review` / `build_review_team_charter`: Multi-discipline collaborative review engine across any medium, collaborative tool, arena, or place (`roundtable`, `workshop`, `studio`, `symposium`, `tribunal`, `war_room`, `forum`, `editorial_board`, or custom media) for any tool, topic, goal, or `encyclopedic_article`—supporting both `"become"` charter generation and 4-stage blind pre-commit, cross-pollination, Dung/MCDA synthesis, and minority dissent protection.
  - **Executable Communication-Science Mechanics (`arenas.py`):** **Code-Alignment / Semantic Barrier Check** (pinning motion terms prior to cross-examination), **No-Coercion / Adult-to-Adult Filter** (flagging stick-arguments and coercive ultimatums in openings and turns), and **Closed-Loop Recap Receipt** (optional `recap_target` / Rogers-Farson mirror-sense verification in rebuttals).
- **Turn Auditing & Point-of-Order Catalog (`audit_turn_raw` / `audit_turn_with_comm_mechanics`):** Detects 6 fallacy families, thesis drift, sycophancy, Grice novelty deficit, Pozner-Dodd cross-examination violations, coercion/ultimatums, and semantic barriers, mapped to **164 entries across 8 traditions** (`ERIS`, `PARL`, `TRIAL`, `RHET`, `ACAD`, `SOC`, `PROTO`, `COMM` / `COMMUNICATION_SCIENCE_AXIOMS`) and 6 `kind` categories (`axiom`, `rule`, `mechanic`, `theoretical_law`, `standard`, `practical_tip`) filterable via `--kind` / `kind`.
- **Sparse Wire Compression & Optional Bridges:** Composes STE-100 `@turn` framing with optional `pause-effect`, `eloquence-engine`, `ste-writer`, and `rationale-engine` MCDA (`bridges.py`), with zero-dependency built-in fallbacks.
- **Leak-Free Pure Safe Rust Worker Bridge:** Line-delimited JSON `--worker` subprocess manager with `weakref.finalize`, `_terminate_proc_safely`, `stderr=DEVNULL`, and `ROSTRA_DISABLE_RUST=1` override.

## Installation

```bash
pip install -e .
```

## Quickstart (Python SDK)

```python
import rostra

dung = rostra.solve_dung_raw(["A", "B", "C"], [["A", "B"], ["B", "C"]])
print(dung["grounded_ids"], dung["rejected_ids"])  # ['A', 'C'] ['B']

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
print(verdict["winner"], verdict["consensus_status"], verdict["receipt_sha256"][:12])

review = rostra.run_collaborative_review(
    "API Gateway v2",
    medium="roundtable",
    target_kind="tool",
    brief="Zero-downtime rollout with rollback telemetry.",
)
print(review["verdict"], review["composite_score"], len(review["action_plan"]))
```

## CLI Usage

```bash
rostra rules --summary --json
rostra rules --tradition comm --kind axiom --json
rostra lookup COMM-007 --json
rostra audit-turn "Latency dropped 42% (12 ms p99); rollback if error > 1%." --motion "Adopt worker" --act OPENING --evidence-ref --json
rostra audit-turn "Addressing latency threshold: mitigated with connection pooling (exit 0)." --act REBUT --recap-target "latency threshold" --json
rostra compress "In my opinion, the worker pipe avoids fork overhead" --turn-id T1 --speaker Pro --act OPENING --target Motion --data-ref BENCH-1 --warrant "Clearly pipe latency stays low" --json
rostra solve --nodes "A,B,C" --edges "A->B,B->C" --json
rostra debate-rationale --motion "Choose cache backend" --options "Redis,SQLite" --json
rostra review-code --motion "PR #42" --findings "CWE-78 command injection in helper" --json
rostra redteam --motion "API Gateway" --attacks "SSRF via webhook" --defenses "Allowlist + metadata block" --json
rostra review-team "API Gateway v2" --medium roundtable --target-kind tool --json
rostra collaborate --target "Adopt zero-trust auth" --medium workshop --become --markdown
rostra benchmark --iterations 100 --json
rostra mcp
```

## MCP Server (`rostra-mcp`)

Supports JSON-RPC 2.0 over stdio (`protocolVersion`: `"2026-07-28"`, `"2025-11-25"`, `"2024-11-05"`) with a 4 MiB stdin line guard (`MAX_STDIN_LINE_BYTES = 4_194_304`) and 9 tools:

- `rostra_rules_catalog`
- `rostra_audit_turn`
- `rostra_compress_wire`
- `rostra_solve_dung`
- `rostra_debate_rationale`
- `rostra_review_tribunal`
- `rostra_redteam_crucible`
- `rostra_benchmark`
- `rostra_collaborative_review`

## Live Verification

```bash
ruff check src/rostra/
PYTHONPATH=src python -m rostra.cli rules --summary --json
PYTHONPATH=src python -m rostra.cli solve --nodes "A,B,C" --edges "A->B,B->C" --json
PYTHONPATH=src python -m rostra.cli debate-rationale --motion "Adopt Dung AF" --options "Grounded,Preferred" --json
PYTHONPATH=src python -m rostra.cli benchmark --iterations 50 --json
```

## Technical Architecture & Specialist Reference

- **Dung Grounded Semantics:** `solve_dung_raw` computes grounded extensions via iterative characteristic-function fixpoint over directed attack graphs with reinstatement tracking and minority-shield protection.
- **Pure-Safe Rust Worker:** `rust/Cargo.toml` (`#![forbid(unsafe_code)]`) compiles `rostra-worker` (`--worker` line-delimited JSON stdio IPC) with `weakref.finalize` cleanup and exact pure-Python fallback (`ROSTRA_DISABLE_RUST=1`).
- **MCP Server Guardrails:** `rostra-mcp` enforces a 4 MiB stdin line ceiling (`MAX_STDIN_LINE_BYTES = 4_194_304`) across 9 JSON-RPC 2.0 tools.
- **Specifications:** See [docs/spec.md](docs/spec.md).

## When NOT to Use

Do **not** use `rostra` as a generic LLM chat wrapper or vector retrieval database. It is built strictly for structured dialectical debate, Dung argumentation resolution, turn auditing, and verifiable multi-agent rulings.

## Maintainer

Serhii Kupriienko (@skupriienko) — https://github.com/skupriienko · https://skupriienko.github.io/
