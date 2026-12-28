# `rostra` Architecture

## Overview

`rostra` is a deterministic multi-agent argumentation, turn-auditing, and ruling engine that eliminates sycophantic consensus, circular debates, and ungrounded rulings. It combines an evidence-weighted, support-augmented **Dung Abstract Argumentation Framework (AF)** grounded semantics solver (`solve_dung_raw`) with a **164-entry, 8-tradition fallacy and communication-science catalog** (`ERIS`, `PARL`, `TRIAL`, `RHET`, `ACAD`, `SOC`, `PROTO`, `COMM`), four structured adversarial/collaborative arenas, an 11-command CLI (`rostra`), and a 9-tool stdio JSON-RPC 2.0 MCP server (`rostra-mcp`).

Runtime execution requires zero third-party Python dependencies (`dependencies = []`, Python 3.10+). A Pure Safe Rust (`#![forbid(unsafe_code)]`) worker (`rostra-worker --worker`) accelerates hot-path Dung fixpoint and turn-audit evaluation over line-delimited JSON stdio IPC with `weakref.finalize` cleanup, `stderr=DEVNULL`, and a deterministic pure-Python fallback (`ROSTRA_DISABLE_RUST=1`).

## Dual-Plane System Architecture

```text
  Motion + Opening Claims + Attacks + Optional Evidence / Recap Targets
                                   |
                                   v
  +----------------------------------------------------------------------+
  |        Public Surface: CLI (rostra) | Python SDK | rostra-mcp        |
  |   11 CLI subcommands  |  9 MCP tools (MAX_STDIN_LINE_BYTES=4 MiB)    |
  |   protocolVersion: 2026-07-28 / 2025-11-25 / 2024-11-05              |
  +----------------------------------+-----------------------------------+
                                     |
                                     v
  +----------------------------------------------------------------------+
  |                Structured Arenas (src/rostra/arenas.py)              |
  |  RationaleLayerArena | CodeReviewTribunal | RedTeamCrucible |        |
  |  CollaborativeReviewTeam (8+ media, "become" charter, 4-stage flow)  |
  +------------------+---------------------------------+-----------------+
                     |                                 |
                     v                                 v
  +----------------------------------+   +-------------------------------+
  |   Turn Audit & Rule Catalog      |   |   Dung AF Solver & Bridges    |
  |  audit_turn_raw()                |   |  solve_dung_raw()             |
  |  audit_turn_with_comm_mechanics()|   |  rostra-worker (Safe Rust)    |
  |  164 entries / 8 traditions      |   |  or pure-Python fallback      |
  |  6 kind categories (--kind)      |   |  bridges.py (optional MCDA)   |
  +------------------+---------------+   +---------------+---------------+
                     |                                   |
                     +-----------------+-----------------+
                                       v
     Grounded Extension + Minority Shield + Discarded Options + SHA-256 Receipt
```

## Module & Symbol Responsibilities

| Module / Component | Key Symbols | Responsibility |
| :--- | :--- | :--- |
| `rostra.arenas` | `RationaleLayerArena`, `debate_rationale_layers()`, `CodeReviewTribunal`, `run_code_review_tribunal()`, `RedTeamCrucible`, `run_redteam_crucible()`, `CollaborativeReviewTeam`, `run_collaborative_review()`, `build_review_team_charter()` | Orchestrates 4 structured multi-subagent arenas featuring Sunstein blind pre-commit, Pozner-Dodd cross-examination, Point-of-Order fallacy strikes, code-alignment/semantic barrier pinning, no-coercion filters, and closed-loop `recap_target` receipts. |
| `rostra` solver core | `solve_dung_raw()` | Computes the grounded extension via iterative characteristic-function fixpoint over directed attack graphs with reinstatement tracking, minority-shield protection, and disagreement-collapse detection. |
| `rostra` turn auditor | `audit_turn_raw()`, `audit_turn_with_comm_mechanics()` | Audits turns for 6 fallacy families, thesis drift, sycophancy, Grice novelty deficit, Pozner-Dodd cross-exam violations, coercive ultimatums, and semantic barriers against the 164-entry catalog. |
| `rostra.bridges` | Optional `pause-effect`, `eloquence-engine`, `ste-writer`, `rationale-engine` MCDA adapters | Composes STE-100 `@turn` wire compression and MCDA scoring with zero-dependency built-in fallbacks when companion packages are absent. |
| `rostra.rust_core` | `rust_core.fallback`, `rostra-worker` | Manages persistent line-delimited JSON `--worker` subprocess with `weakref.finalize`, `_terminate_proc_safely`, `stderr=DEVNULL`, and `ROSTRA_DISABLE_RUST=1` override. |
| `rostra.cli` | `main()` (`rules`, `lookup`, `audit-turn`, `compress`, `solve`, `debate-rationale`, `review-code`, `redteam`, `review-team`, `collaborate`, `benchmark`, `mcp`) | Exposes deterministic CLI subcommands with `--json` and `--markdown` output. |
| `rostra.mcp_server` | `rostra-mcp` (`MAX_STDIN_LINE_BYTES = 4_194_304`) | Serves 9 bounded JSON-RPC 2.0 tools over stdio with a 4 MiB stdin line guard. |

## 164-Entry Rule Catalog & Communication-Science Mechanics

| Dimension | Values | Purpose |
| :--- | :--- | :--- |
| **8 Traditions** | `ERIS`, `PARL`, `TRIAL`, `RHET`, `ACAD`, `SOC`, `PROTO`, `COMM` (`COMMUNICATION_SCIENCE_AXIOMS`) | Cross-disciplinary grounding across eristic dialectic, parliamentary procedure, courtroom cross-exam, rhetoric, academic peer review, and communication science. |
| **6 `kind` Categories** | `axiom`, `rule`, `mechanic`, `theoretical_law`, `standard`, `practical_tip` | Filterable via `rostra rules --tradition comm --kind axiom --json` and `rostra lookup COMM-007 --json`. |
| **Executable Mechanics** | Code-Alignment / Semantic Barrier Check, No-Coercion / Adult-to-Adult Filter, Closed-Loop Recap Receipt (`recap_target`) | Converts abstract communication-science principles into deterministic pass/fail checks on debate turns. |

## Grounded Fixpoint & Ruling Flow

```text
  Attack Graph G = (A, R)
          |
          v
  Initialize: in = {}, out = {}
          |
          v
  Loop until fixpoint:
    1. Every a in A with all attackers in `out`  --> add a to `in` (reinstated)
    2. Every b in A attacked by some a in `in`   --> add b to `out` (defeated)
          |
          v
  Remaining nodes = undecided (cycles / mutual attacks)
  Apply minority-shield + emit SHA-256 ruling receipt
```

## AIAG-VDA FMEA Table

| Failure Mode | Potential Effect | Severity | Cause | Occurrence | Detection | Mitigation |
| :--- | :--- | :---: | :--- | :---: | :--- | :--- |
| Sycophantic early consensus | Agents rubber-stamp flawed option | 9 | Anchoring on first speaker's proposal | 4 | Disagreement-collapse detector | Enforce Sunstein blind pre-commit and minority-shield reporting |
| Circular mutual attacks (`A <-> B`) | Solver loops infinitely or drops verdict | 8 | Unfounded cyclic claims in debate graph | 3 | Fixpoint iteration check | Grounded semantics terminates deterministically, marking cycle nodes undecided |
| Oversized JSON-RPC payload on stdin | Memory exhaustion / OOM in MCP server | 8 | Unbounded client message | 2 | `MAX_STDIN_LINE_BYTES` guard | Reject lines exceeding `4_194_304` bytes (4 MiB) in `rostra-mcp` |
| Orphaned `rostra-worker` subprocess | Resource leak after host exit | 6 | Unclosed pipe / abrupt garbage collection | 3 | Lifecycle finalizer | `weakref.finalize` + `_terminate_proc_safely` + `stderr=DEVNULL` |
| Coercive ultimatum or semantic drift | Invalid debate ruling on mismatched terms | 7 | Undefined motion terms or stick-arguments | 3 | `audit_turn_with_comm_mechanics()` | Pin motion terms pre-cross-exam; strike coercive turns with Point of Order |
| Rust worker binary unavailable | Runtime failure on Python-only install | 4 | Installed without Cargo build | 4 | Worker launch check | Transparent pure-Python fallback (`ROSTRA_DISABLE_RUST=1` override) |

## Operational Boundaries & Non-Goals

- **Not a Generic LLM Chat Wrapper:** `rostra` does not call OpenAI/Anthropic APIs or manage conversation memory; it provides deterministic dialectical resolution, turn auditing, and ruling verification.
- **Not a Vector Retrieval Database:** Pair `rostra` with an external RAG store when you need embedding-based document lookup prior to debate.
- **No Unbounded Probabilistic Voting:** Grounded semantics deliberately leaves unresolvable mutual attack cycles undecided rather than guessing a winner.

## Verification Strategy

- `pytest` runs with `-W error` across unit, integration, and Hypothesis property tests (`tests/`); `[tool.mutmut]` targets `src/rostra/arenas.py` and `src/rostra/rust_core/fallback.py`.
- `ruff check src/rostra/` enforces style and lint hygiene (`line-length = 100`).
- `rostra benchmark --iterations 50 --json` validates deterministic throughput and receipt integrity (`receipt_sha256`).

## Collaborative Review Team Media & Modes

- `CollaborativeReviewTeam` and `run_collaborative_review()` support `roundtable`, `workshop`, `studio`, `symposium`, `tribunal`, `war_room`, `forum`, `editorial_board`, and custom media.
- Supports both `"become"` charter generation (`build_review_team_charter()`) and a 4-stage flow: blind pre-commit, cross-pollination, Dung/MCDA synthesis, and minority dissent protection.
- Accepts arbitrary targets including `tool`, `topic`, `goal`, and `encyclopedic_article`.

## Optional Companion Bridges (`rostra.bridges`)

- Composes STE-100 `@turn` wire compression with optional `pause-effect`, `eloquence-engine`, `ste-writer`, and `rationale-engine` MCDA adapters.
- When optional companion packages are not installed, `rostra` automatically uses its zero-dependency built-in fallbacks so core debate resolution, turn auditing, and MCP serving remain self-contained.
- Setting `ROSTRA_DISABLE_RUST=1` forces deterministic pure-Python execution for debugging or environments without a compiled `rostra-worker` binary.
