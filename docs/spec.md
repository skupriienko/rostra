# rostra Technical Specification (`v1.2.0`)

## 1. Scope & Guarantees
`rostra` (`rostra` CLI, `rostra-mcp` stdio JSON-RPC 2.0 server, and `rostra-worker` Pure Safe Rust core) provides deterministic dialectical debate resolution, Dung Abstract Argumentation Framework (AF) grounded semantics, turn rhetoric/fallacy auditing, and A2A wire compression.

## 2. Core Components & Interfaces
- **Dung Grounded Solver (`solve_dung_raw(nodes, edges)`):** Computes grounded, rejected, and undecided extensions with reinstatement tracking and minority-shield protection.
- **Debate Arenas (`arenas.py`):**
  - `RationaleLayerArena` / `debate_rationale_layers`
  - `CodeReviewTribunal` / `run_code_review_tribunal`
  - `RedTeamCrucible` / `run_redteam_crucible`
  - `CollaborativeReviewTeam` / `run_collaborative_review` (supports `tool`, `topic`, `goal`, `encyclopedic_article`, `any` across `roundtable`, `workshop`, `studio`, `symposium`, `tribunal`, `war_room`, `forum`, `editorial_board`)
- **164-Entry Rule Catalog (`rules_catalog.py`):** 8 traditions (`ERIS`, `PARL`, `TRIAL`, `RHET`, `ACAD`, `SOC`, `PROTO`, `COMM`) and 6 `kind` categories (`axiom`, `rule`, `mechanic`, `theoretical_law`, `standard`, `practical_tip`).
- **Turn Auditor & Wire (`audit_turn_raw`, `compress_wire_raw`):** Detects 6 fallacy families, sycophancy, thesis drift, coercion, and semantic barriers.
- **Rust Worker (`rust/Cargo.toml`):** `#![forbid(unsafe_code)]` line-delimited JSON worker (`rostra-worker --worker`) with exact pure-Python fallback (`ROSTRA_DISABLE_RUST=1`).

## 3. Non-Goals
- Not a generic LLM chat wrapper or vector retrieval database.
