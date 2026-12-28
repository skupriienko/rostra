# Competitive Research: `rostra`

## Executive Summary

Multi-agent LLM debate frameworks have proliferated since Du et al. (2023) demonstrated that peer critique reduces hallucinations and improves reasoning accuracy. However, open-source debate tools (`onevcat/argue`, `muthuspark/multi-agent-debate`, `mallm`, `ramaprv/multi-agent-debate`, and `Agent4Debate`) rely predominantly on **probabilistic LLM-as-a-Judge scoring or simple majority voting**. That leaves them vulnerable to sycophantic consensus, circular rebuttals, opaque rulings without cryptographic receipts, and zero formal fallacy enforcement.

`rostra` fills the **deterministic formal-argumentation layer** below LLM debate orchestrators: zero external runtime dependencies, a Pure Safe Rust (`#![forbid(unsafe_code)]`) **Dung Abstract Argumentation Framework (AF)** grounded semantics solver, a **164-entry, 8-tradition fallacy and communication-science catalog**, minority dissent protection, and a **9-tool stdio MCP server**.

## Key Research Findings

1. **Multi-Agent Debate Improves Factuality & Reasoning Over Single-Pass LLMs:** Yilun Du et al. (*"Improving Factuality and Reasoning in Language Models through Multiagent Debate"*, ICML / [arXiv:2305.14325](https://arxiv.org/abs/2305.14325), 2023) showed that iterative propose-and-critique rounds reduce hallucinations and improve math/strategic reasoning across black-box LLMs.
2. **Formal Argumentation Evaluates Conflict Without Heuristic Voting:** Phan Minh Dung's foundational paper (*"On the acceptability of arguments and its fundamental role in nonmonotonic reasoning, logic programming and n-person games"*, *Artificial Intelligence* 77(2), 1995) models debate as a directed attack graph `<A, R>` with exact grounded, preferred, and stable extensions—guaranteeing deterministic, reproducible verdicts with zero LLM-judge bias.
3. **Collective Voting Breaks When Voters Lose Independence:** Condorcet's Jury Theorem (1785) justifies majority aggregation only when voters are **independent** with competence `p > 0.5`. As open debate correlates agent stances, naive majority voting amplifies cascades—directly motivating `rostra`'s Sunstein blind pre-commit and disagreement-collapse detection.
4. **LLM-as-a-Judge Debate Loops Remain Susceptible to Persuasion & Sycophancy:** Research frameworks such as [`insafkraidia/Multi-Agent-Large-Language-Model-Debate-MA-LLMD`](https://github.com/insafkraidia/Multi-Agent-Large-Language-Model-Debate-MA-LLMD) highlight how adversarial persuasion attacks and debate-agent prompting can destabilize convergence when no formal fallacy gate exists.
5. **Harness-Agnostic Debate Orchestration Is Emerging:** Projects like [`onevcat/argue`](https://github.com/onevcat/argue) demonstrate demand for CLI/skill-ecosystem consensus tools that plug into existing coding agents rather than forcing a single monolithic LLM SDK.
6. **Structured Evaluation & Role Specialization Dominate Modern Debate Systems:** Frameworks including [`mallm`](https://github.com/UKPLab/mallm) (EMNLP) and [`ZhangYiqun018/agent-for-debate`](https://github.com/ZhangYiqun018/agent-for-debate) (Agent4Debate, ICASSP) confirm that separating Proponent, Opponent/Critic, and Moderator/Judge roles outperforms unstructured group chat—matching `rostra`'s four structured arenas (`RationaleLayerArena`, `CodeReviewTribunal`, `RedTeamCrucible`, `CollaborativeReviewTeam`).

## Competitor Profiles

### [`onevcat/argue`](https://github.com/onevcat/argue)
- **Paradigm:** Harness-agnostic CLI / Node multi-agent consensus orchestration for agent skills ecosystems.
- **Strengths:** Easy plug-in across coding agents; iterative challenge rounds with voting and peer-reviewed scoring.
- **Gaps vs. `rostra`:** Relies on voting/peer scoring rather than formal Dung grounded semantics; no 164-entry fallacy/communication-science catalog or Safe Rust solver.

### [`muthuspark/multi-agent-debate`](https://github.com/muthuspark/multi-agent-debate)
- **Paradigm:** Lightweight Pro/Con + impartial Judge debate workflow built on LangGraph (Python, Anthropic/OpenAI).
- **Strengths:** Simple, readable LangGraph state machine for binary Pro/Con debate evaluation.
- **Gaps vs. `rostra`:** Requires LangGraph + live LLM API keys; judge verdict is non-deterministic and lacks formal attack-graph semantics, minority dissent shields, or MCP server support.

### [`ramaprv/multi-agent-debate`](https://github.com/ramaprv/multi-agent-debate)
- **Paradigm:** Role-managed debate engine using LangChain, Pydantic v2, and OpenAI with structured JSON judge scoring.
- **Strengths:** Typed Pydantic v2 judge output and explicit turn-taking via a Debate Manager.
- **Gaps vs. `rostra`:** Coupled to live LLM APIs and LangChain; no offline Dung fixpoint solver, no fallacy strike taxonomy, and no SHA-256 ruling receipt.

### [`ZhangYiqun018/agent-for-debate` (`Agent4Debate`, ICASSP)](https://github.com/ZhangYiqun018/agent-for-debate)
- **Paradigm:** Academic multi-agent framework coordinating specialized agents to mirror competitive human debate formats.
- **Strengths:** Dynamic role coordination benchmarked against human-level competitive debate structures.
- **Gaps vs. `rostra`:** Research prototype focused on LLM-driven debate generation rather than a zero-dependency, CI/CD-ready deterministic argumentation engine with stdio MCP.

### [`mallm` (Multi-Agent LLMs, EMNLP)](https://github.com/UKPLab/mallm)
- **Paradigm:** Modular Python research framework composing personas, response generators, discussion paradigms, and consensus protocols.
- **Strengths:** High configurability for empirical NLP experiments across dozens of debate setups.
- **Gaps vs. `rostra`:** Designed for academic experimentation with live models rather than deterministic offline turn auditing, Safe Rust worker execution, or 9-tool MCP integration.

## Multi-Dimensional Comparison Matrix

| Dimension | `rostra` | `onevcat/argue` | `muthuspark/multi-agent-debate` | `ramaprv/multi-agent-debate` | `Agent4Debate` |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Formal Dung AF Grounded Solver | Native (`solve_dung_raw` + Rust) | None | None | None | None |
| 164-Entry Fallacy / Comm Catalog | Native (8 traditions, 6 kinds) | None | None | None | None |
| Deterministic Offline Execution | Yes (`0` LLM calls required) | No (agent/LLM-driven) | No (Anthropic/OpenAI) | No (OpenAI) | No (LLM-driven) |
| Minority Dissent Protection | Built-in (`minority-shield`) | Voting / consensus | None | None | None |
| Verifiable Ruling Receipt | SHA-256 (`receipt_sha256`) | Transcript | Judge text | Pydantic JSON | Transcript |
| Zero Runtime Dependencies | Yes (`dependencies = []`) | Node / CLI | LangGraph + SDKs | LangChain + Pydantic | Research deps |
| Pure Safe Rust Worker | Yes (`#![forbid(unsafe_code)]`) | No | No | No | No |
| Structured Arenas | 4 (`Rationale`, `Tribunal`, `RedTeam`, `Collab`) | Single consensus loop | Single Pro/Con | Single debate | Competitive format |
| Built-In Stdio MCP Server | 9 tools (`4 MiB` guard) | Skill CLI | None | None | None |
| Live LLM Generation Included | No (audits & resolves claims) | Yes (via host harness) | Yes | Yes | Yes |

## When Competitors Are Strictly Superior

- **Choose [`onevcat/argue`](https://github.com/onevcat/argue)** when you want a turnkey Node/CLI consensus loop that directly spawns host coding agents to generate opening proposals and critiques.
- **Choose [`muthuspark/multi-agent-debate`](https://github.com/muthuspark/multi-agent-debate)** when you are already building on **LangGraph** and need a minimal live Pro/Con + Judge template wired to Anthropic/OpenAI APIs.
- **Choose [`ramaprv/multi-agent-debate`](https://github.com/ramaprv/multi-agent-debate)** when you want a **LangChain + Pydantic v2** example that turns live OpenAI debates into structured JSON judge scores.
- **Choose [`mallm`](https://github.com/UKPLab/mallm)** when running **academic NLP experiments** comparing dozens of LLM persona and discussion-paradigm combinations.
- **Choose [`Agent4Debate`](https://github.com/ZhangYiqun018/agent-for-debate)** when researching **free-form competitive human-style LLM debate generation**.

## Verified Primary Sources

1. Yilun Du et al., *"Improving Factuality and Reasoning in Language Models through Multiagent Debate"*, ICML / arXiv:2305.14325 (2023) — https://arxiv.org/abs/2305.14325
2. Phan Minh Dung, *"On the acceptability of arguments and its fundamental role in nonmonotonic reasoning, logic programming and n-person games"*, *Artificial Intelligence* 77(2):321–357 (1995) — https://en.wikipedia.org/wiki/Argumentation_framework
3. `onevcat/argue` — https://github.com/onevcat/argue
4. `muthuspark/multi-agent-debate` — https://github.com/muthuspark/multi-agent-debate
5. `ramaprv/multi-agent-debate` — https://github.com/ramaprv/multi-agent-debate
6. `ZhangYiqun018/agent-for-debate` (Agent4Debate, ICASSP) — https://github.com/ZhangYiqun018/agent-for-debate
7. `insafkraidia/Multi-Agent-Large-Language-Model-Debate-MA-LLMD` — https://github.com/insafkraidia/Multi-Agent-Large-Language-Model-Debate-MA-LLMD
8. Condorcet's Jury Theorem & Liquid Democracy epistemic delegation literature (1785 / modern computational social choice)

## Practical Integration Patterns

### Pairing `rostra` with Live LLM Debate Orchestrators
- Use your host agent harness (or `onevcat/argue`, `muthuspark/multi-agent-debate`, `ramaprv/multi-agent-debate`) to generate candidate opening arguments, evidence references, and rebuttals.
- Pass every turn through `rostra audit-turn` / `rostra_audit_turn` to enforce fallacy strikes, Grice novelty checks, no-coercion filters, and closed-loop `recap_target` receipts.
- Convert surviving claims and directed attack edges into a Dung AF graph and resolve it deterministically with `solve_dung_raw()` / `rostra_solve_dung`.
- Archive the emitted `receipt_sha256` alongside the decision record so reviewers can verify why winning options prevailed and why minority dissent was preserved.

### Arena Selection Guide
- **`RationaleLayerArena` (`debate-rationale`):** Architectural decision records (ADRs) comparing competing engineering options with falsifiers and complexity penalties.
- **`CodeReviewTribunal` (`review-code`):** Resolving security/review findings against verified mitigations across Author, Skeptic, Security Sentinel, and Arbiter counsels.
- **`RedTeamCrucible` (`redteam`):** Evaluating threat vectors versus concrete defense controls before deploying exposed endpoints.
- **`CollaborativeReviewTeam` (`review-team` / `collaborate`):** Multi-discipline reviews across `roundtable`, `workshop`, `studio`, `symposium`, `tribunal`, `war_room`, `forum`, or `editorial_board` media.

### Theoretical Lineage & Epistemic Properties
- **Dung Grounded Semantics (1995):** Skeptical, unique, and polynomial-time fixpoint extension; never guesses when mutual attacks form an unresolvable cycle.
- **Condorcet Jury Theorem (1785):** Explains why independent pre-commit judgments (`Sunstein Blind Pre-Commit`) outperform correlated open-floor majority votes.
- **Liquid Democracy Research:** Highlights how delegation cycles and opinion silos degrade epistemic accuracy, reinforcing the need for explicit attack graphs and minority shields.
- **Communication Science (`COMM` Tradition):** Operationalizes code-alignment/semantic barrier pinning, adult-to-adult non-coercion, and Rogers-Farson closed-loop recaps as executable rules.

### Security & Operational Guardrails
- `rostra-mcp` enforces `MAX_STDIN_LINE_BYTES = 4_194_304` (4 MiB) to prevent unbounded stdin memory allocation.
- `rostra-worker` runs with `#![forbid(unsafe_code)]`, `stderr=DEVNULL`, `weakref.finalize`, and `_terminate_proc_safely`.
- Setting `ROSTRA_DISABLE_RUST=1` forces deterministic pure-Python execution with identical grounded extensions and audit receipts.
- Zero external API keys or network egress are required for any CLI command or MCP tool call.

### Summary Decision Checklist
- Need deterministic, auditable resolution of claims, attacks, and fallacy strikes -> use **`rostra`**.
- Need turnkey live LLM generation of debate turns in a Node/CLI skill workflow -> use **`onevcat/argue`**.
- Need a LangGraph Pro/Con + Judge LLM template -> use **`muthuspark/multi-agent-debate`**.
- Need academic multi-persona LLM debate experiments -> use **`mallm`**.
- Need competitive human-format LLM debate generation research -> use **`Agent4Debate`**.

### Open Questions & Future Research Directions
- Extending optional MCDA bridges with domain-calibrated risk weights across `CodeReviewTribunal` and `RedTeamCrucible`.
- Benchmarking sycophancy-reduction rates when pairing `rostra` turn auditing with `MA-LLMD` adversarial persuasion suites.
- Publishing standardized JSON-LD export profiles for archiving `receipt_sha256` rulings inside Git-based ADR repositories.

### Methodology & Evaluation Criteria
- Competitor comparisons are restricted to real, named open-source multi-agent debate and consensus repositories (`onevcat/argue`, `muthuspark/multi-agent-debate`, `ramaprv/multi-agent-debate`, `Agent4Debate`, `mallm`).
- Academic grounding covers both classical formal frameworks (Dung 1995 AF, Condorcet 1785 Jury Theorem) and modern LLM debate papers (Du et al. 2023, `arXiv:2305.14325`).
- Evaluation criteria prioritize formal semantics, determinism, fallacy auditing, minority dissent protection, cryptographic receipting, runtime dependency footprint, and stdio MCP integration.
- Trade-offs are stated explicitly: live LLM debate frameworks remain strictly superior when end-to-end turn generation is required out of the box.

### Appendix: Rule Tradition Summary
- `ERIS` — eristic dialectic and fallacy detection.
- `PARL` — parliamentary procedure and Point-of-Order strikes.
- `TRIAL` — adversarial courtroom cross-examination rules.
- `RHET` — classical rhetoric and warrant verification.
- `ACAD` — academic peer-review evidence standards.
- `SOC` — social epistemology and minority dissent protection.
- `PROTO` — structured protocol and turn-act invariants.
- `COMM` — communication-science axioms (semantic barrier pinning, non-coercion, closed-loop recaps).
