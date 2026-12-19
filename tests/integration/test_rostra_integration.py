"""Comprehensive integration tests for rostra arenas, CLI, MCP, bridges, and Rust worker."""

from __future__ import annotations

import gc
import importlib
import io
import json
import os
import sys
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

from rostra.arenas import (
    CodeReviewTribunal,
    RationaleLayerArena,
    RedTeamCrucible,
    debate_rationale_layers,
    run_code_review_tribunal,
    run_redteam_crucible,
)
from rostra.bridges import (
    audit_ste_bridge,
    available_bridges,
    compose_wire_compression,
    evaluate_mcda_bridge,
)
from rostra.cli import main as cli_main
from rostra.mcp_server import (
    MAX_STDIN_LINE_BYTES,
    MCP_TOOLS,
    SUPPORTED_PROTOCOL_VERSIONS,
    handle_jsonrpc_request,
    serve_mcp_stdio,
)
from rostra.protocol import DebateVerdict, DiscardedOption, MinorityReport, SpeechAct
from rostra.rust_core.worker import _close_rust_worker, _RustWorkerClient, find_worker_binary
from rostra.wire import compute_transcript_digest, decode_wire, encode_turn_wire


def _count_open_fds() -> int:
    fd_dir = Path("/proc/self/fd")
    if fd_dir.is_dir():
        return len(os.listdir(fd_dir))
    pytest.skip("/proc/self/fd unavailable on this platform")
    return 0


# ---------------------------------------------------------------------------
# 1. RationaleLayerArena
# ---------------------------------------------------------------------------


def test_rationale_layer_arena_with_custom_subagents() -> None:
    """Custom subagents debate L1..L5, discard weaker options, and emit full verdict."""
    motion = "Adopt persistent Rust worker pipe for telemetry"
    options: list[dict[str, Any]] = [
        {
            "name": "PersistentPipe",
            "scores": {"latency": 9.2, "safety": 8.8, "simplicity": 8.0},
            "complexity": 1.0,
            "evidence": "Benchmark p99=1.8ms across 500 calls with zero FD leaks.",
            "risk": "Worker pipe restart latency under OOM burst.",
            "falsifier": "Abort if pipe restart latency > 50ms or fd_delta != 0.",
            "reversible": True,
        },
        {
            "name": "PerCallSubprocess",
            "scores": {"latency": 3.0, "safety": 6.5, "simplicity": 7.0},
            "complexity": 2.0,
            "evidence": "Per-call fork adds 18ms overhead per invocation.",
            "risk": "High fork latency causes queue saturation under load.",
            "falsifier": "Reject if p99 latency exceeds 10ms budget.",
            "reversible": True,
        },
        {
            "name": "SharedMemoryRing",
            "scores": {"latency": 8.5, "safety": 4.0, "simplicity": 2.0},
            "complexity": 5.0,
            "evidence": "Requires raw-pointer IPC primitives and manual lock recovery.",
            "risk": "Raw memory ring violates Pure Safe Rust policy.",
            "falsifier": "Reject if raw-pointer Rust blocks are required.",
            "reversible": False,
        },
    ]

    recorded_stages: list[tuple[str, str]] = []

    def subagent_turn(
        stage: str,
        card: Any,
        prompt: str,
        context: dict[str, Any],
    ) -> dict[str, Any]:
        recorded_stages.append((stage, card.role))
        if stage == "sunstein_blind_precommit":
            choice = "PerCallSubprocess" if card.role == "l2_options" else "PersistentPipe"
            return {
                "content": (
                    f"[{card.layer_focus}] On '{motion}', choose {choice} "
                    f"backed by telemetry benchmark metrics."
                ),
                "speech_act": "propose",
                "choice": choice,
                "confidence": 0.88 if choice == "PersistentPipe" else 0.62,
                "targets": (choice,),
                "evidence_refs": (f"bench:{card.agent_id}",),
            }
        if stage == "pozner_dodd_cross_exam":
            target = context["target"]["name"]
            return {
                "content": (
                    f"Does {target} fail '{motion}' latency or safety criteria "
                    "compared to PersistentPipe?"
                ),
                "speech_act": "cross_exam",
                "targets": (target,),
                "evidence_refs": (f"xexam:{target}",),
            }
        return {
            "content": (
                f"Can PersistentPipe execute clean rollback on '{motion}' if kill criteria trigger?"
            ),
            "speech_act": "cross_exam",
            "targets": ("PersistentPipe",),
            "evidence_refs": ("rollback:PersistentPipe",),
        }

    arena = RationaleLayerArena(semantics="grounded")
    verdict = arena.debate(
        motion,
        options,
        agent_turn_fn=subagent_turn,
        weights={"latency": 0.45, "safety": 0.35, "simplicity": 0.20},
        door_type="two_way",
    )

    assert isinstance(verdict, DebateVerdict)
    assert verdict.arena == "RationaleLayerArena"
    assert verdict.winner == "PersistentPipe"
    assert verdict.door_type == "two_way"
    assert verdict.consensus_status in {"grounded_majority", "fragile_majority", "unanimous"}

    # L1..L5 blind pre-commits
    assert len(verdict.blind_precommits) == 5
    assert {p["agent_id"] for p in verdict.blind_precommits} == {
        "counsel-l1",
        "counsel-l2",
        "counsel-l3",
        "counsel-l4",
        "counsel-l5",
    }
    assert any(p["choice"] == "PerCallSubprocess" for p in verdict.blind_precommits)

    # Custom subagent invocations covered all three dynamic stages
    stages_seen = {s for s, _ in recorded_stages}
    assert stages_seen == {
        "sunstein_blind_precommit",
        "pozner_dodd_cross_exam",
        "pozner_dodd_steelman",
    }

    # Dung AF claims & discarded options with killer_evidence
    assert "PersistentPipe" in verdict.accepted_claims
    assert "PerCallSubprocess" in verdict.rejected_claims
    assert "SharedMemoryRing" in verdict.rejected_claims

    discarded_by_name = {d.option: d for d in verdict.discarded_options}
    assert set(discarded_by_name) == {"PerCallSubprocess", "SharedMemoryRing"}
    for opt_name, disc in discarded_by_name.items():
        assert isinstance(disc, DiscardedOption)
        assert disc.killer_evidence
        assert disc.reason
        assert f"XEXAM-{opt_name}" in disc.attacked_by

    # MCDA, MinorityReport, and deterministic transcript receipt
    assert verdict.mcda_result["winner"] == "PersistentPipe"
    assert verdict.mcda_result["margin"] > 0
    assert isinstance(verdict.minority_report, MinorityReport)
    assert verdict.minority_report.reopen_triggers
    assert len(verdict.receipt_sha256) == 64
    assert verdict.receipt_sha256 == compute_transcript_digest(verdict.transcript)

    # Wire encode/decode round-trip on a debate turn
    wire_env = encode_turn_wire(verdict.transcript[1], compose_bridges=False)
    decoded = decode_wire(wire_env.to_json())
    assert decoded["id"] == verdict.transcript[1].turn_id
    assert decoded["act"] == verdict.transcript[1].speech_act.value

    # Wrapper returns matching JSON-serializable dict
    wrapped = debate_rationale_layers(
        motion,
        options,
        agent_turn_fn=subagent_turn,
        weights={"latency": 0.45, "safety": 0.35, "simplicity": 0.20},
    )
    assert wrapped["ok"] is True
    assert wrapped["winner"] == "PersistentPipe"
    assert wrapped["receipt_sha256"] == verdict.receipt_sha256
    assert len(wrapped["discarded_options"]) == 2
    assert wrapped["minority_report"] is not None


def test_rationale_arena_point_of_order_and_empty_options() -> None:
    """Coercive turn triggers Point of Order strike; empty options raise ValueError."""
    with pytest.raises(ValueError, match="At least one option"):
        RationaleLayerArena().debate("Empty", [])

    def coercive_agent(stage: str, card: Any, prompt: str, ctx: dict[str, Any]) -> dict[str, Any]:
        if stage == "sunstein_blind_precommit" and card.role == "l1_context":
            return {
                "content": "You have no choice, accept this or else!",
                "speech_act": "propose",
                "choice": "OptionA",
            }
        return {
            "content": "OptionA passes telemetry checks with measured latency.",
            "speech_act": "cross_exam" if "pozner" in stage else "propose",
            "choice": "OptionA",
        }

    verdict = RationaleLayerArena().debate(
        "Select deployment mode", ["OptionA", "OptionB"], agent_turn_fn=coercive_agent
    )
    assert len(verdict.points_of_order) >= 1
    assert any("coercion_stick_argument" in po["violations"] for po in verdict.points_of_order)
    assert "C-L1" in verdict.rejected_claims
    assert any(t.speech_act == SpeechAct.POINT_OF_ORDER for t in verdict.transcript)


# ---------------------------------------------------------------------------
# 2. CodeReviewTribunal
# ---------------------------------------------------------------------------


def test_code_review_tribunal_triage_and_wrapper() -> None:
    """Valid high bug blocks merge while mitigated finding is discarded with killer evidence."""
    motion = "Refactor SQL query builder and cache layer"
    findings = [
        {
            "id": "F-BUG",
            "summary": "Unsanitized SQL interpolation in filter clause (CWE-89)",
            "severity": "high",
            "evidence": "src/db.py:42 interpolates user filter directly.",
            "mitigated": False,
        },
        {
            "id": "F-FP",
            "summary": "Potential null dereference on empty cache key",
            "severity": "medium",
            "evidence": "Static scan flagged optional lookup.",
            "mitigated": True,
        },
    ]

    verdict = CodeReviewTribunal().review(motion, findings)
    assert verdict.arena == "CodeReviewTribunal"
    assert verdict.winner == "block"
    assert verdict.door_type == "one_way"
    assert verdict.consensus_status == "blocked"
    assert len(verdict.blind_precommits) == 3
    assert {p["agent_id"] for p in verdict.blind_precommits} == {
        "rev-author",
        "rev-skeptic",
        "rev-security",
    }

    assert "F-BUG" in verdict.accepted_claims
    assert "F-FP" in verdict.rejected_claims
    assert "approve_change" in verdict.rejected_claims

    assert len(verdict.discarded_options) == 1
    discarded = verdict.discarded_options[0]
    assert discarded.option == "F-FP"
    assert "REBUT-F-FP" in discarded.attacked_by
    assert "mitigated" in discarded.killer_evidence.lower()

    assert isinstance(verdict.minority_report, MinorityReport)
    assert any("CWE-89" in obj for obj in verdict.minority_report.unresolved_objections)

    # All mitigated -> approve
    approved = run_code_review_tribunal(
        motion,
        [
            {
                "id": "F-ONLY",
                "summary": "False positive lint warning",
                "severity": "low",
                "mitigated": True,
            }
        ],
    )
    assert approved["ok"] is True
    assert approved["winner"] == "approve"
    assert approved["consensus_status"] == "unanimous"
    assert "approve_change" in approved["accepted_claims"]
    assert len(approved["discarded_options"]) == 1

    # Unmitigated medium -> request_changes
    changes = run_code_review_tribunal(
        motion,
        [
            {
                "id": "F-MED",
                "summary": "Missing retry jitter",
                "severity": "medium",
                "mitigated": False,
            }
        ],
    )
    assert changes["winner"] == "request_changes"
    assert changes["consensus_status"] == "contested"


# ---------------------------------------------------------------------------
# 3. RedTeamCrucible
# ---------------------------------------------------------------------------


def test_redteam_crucible_defended_and_undefended_vectors() -> None:
    """Defended attacks are discarded; surviving attacks leave system exposed."""
    motion = "Harden public MCP stdio endpoint"
    attacks = [
        {"id": "ATK-01", "name": "Oversized stdin frame DoS", "severity": "high"},
        {"id": "ATK-02", "name": "Path traversal in artifact export", "severity": "critical"},
    ]
    defenses = [
        {
            "id": "DEF-01",
            "name": "4 MiB stdin line guard",
            "targets": ["ATK-01"],
            "evidence": "Verified -32600 rejection above 4194304 bytes.",
        }
    ]

    verdict = RedTeamCrucible().run(motion, attacks, defenses)
    assert verdict.arena == "RedTeamCrucible"
    assert verdict.winner == "exposed"
    assert verdict.door_type == "one_way"
    assert verdict.consensus_status == "exposed_residual_risk"
    assert len(verdict.blind_precommits) == 3
    assert {p["agent_id"] for p in verdict.blind_precommits} == {
        "rt-red",
        "rt-blue",
        "rt-chaos",
    }

    assert "ATK-02" in verdict.accepted_claims
    assert "ATK-01" in verdict.rejected_claims
    assert "system_hardened" in verdict.rejected_claims

    assert len(verdict.discarded_options) == 1
    assert verdict.discarded_options[0].option == "ATK-01"
    assert "DEF-01" in verdict.discarded_options[0].attacked_by

    assert isinstance(verdict.minority_report, MinorityReport)
    assert any("ATK-02" in item for item in verdict.minority_report.unresolved_objections)

    # All vectors defended -> hardened
    hardened = run_redteam_crucible(
        motion,
        attacks,
        [
            *defenses,
            {
                "id": "DEF-02",
                "name": "Canonical path containment check",
                "targets": ["ATK-02"],
                "evidence": "Verified traversal escape blocked in unit test.",
            },
        ],
    )
    assert hardened["ok"] is True
    assert hardened["winner"] == "hardened"
    assert hardened["door_type"] == "two_way"
    assert hardened["consensus_status"] == "hardened"
    assert "system_hardened" in hardened["accepted_claims"]
    assert hardened["mcda_result"]["surviving_attacks"] == 0
    assert len(hardened["discarded_options"]) == 2


# ---------------------------------------------------------------------------
# 4. CLI commands (rostra.cli.main)
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("argv", "expected_keys"),
    [
        (["rules", "--summary", "--json"], ("ok", "total_rules", "traditions", "arenas")),
        (["rules", "--kind", "axiom", "--json"], ("ok", "count", "rules")),
        (["lookup", "PARL-001", "--json"], ("ok", "count", "rule")),
        (
            ["compress", "Adopt persistent Rust worker pipe for fast telemetry", "--json"],
            ("wire_line", "clean_claim", "ste_score"),
        ),
        (
            [
                "audit-turn",
                "Latency stayed below 12 ms because the persistent pipe avoids fork.",
                "--motion",
                "Adopt persistent Rust worker pipe",
                "--evidence-ref",
                "--json",
            ],
            ("passed", "word_count", "adult_to_adult_valid"),
        ),
        (
            ["solve", "--nodes", "A,B,C", "--edges", "A->B,B->C", "--json"],
            ("grounded_ids", "rejected_ids", "winning_stance"),
        ),
        (
            [
                "debate-rationale",
                "--motion",
                "Select cache backend",
                "--options",
                "SQLite,Redis",
                "--json",
            ],
            ("ok", "arena", "winner", "receipt_sha256"),
        ),
        (
            [
                "review-code",
                "--motion",
                "Harden parser",
                "--findings",
                '[{"id":"F-1","summary":"Unchecked input","severity":"medium","mitigated":true}]',
                "--json",
            ],
            ("ok", "arena", "winner", "discarded_options"),
        ),
        (
            [
                "redteam",
                "--motion",
                "Harden API gateway",
                "--attacks",
                "SQL injection",
                "--defenses",
                "Parameterized SQL injection guard",
                "--json",
            ],
            ("ok", "arena", "winner", "mcda_result"),
        ),
        (
            [
                "review-team",
                "Adopt zero-trust API gateway",
                "--medium",
                "roundtable",
                "--target-kind",
                "tool",
                "--json",
            ],
            ("ok", "verdict", "composite_score", "disciplinary_assessments", "receipt_sha256"),
        ),
        (
            [
                "collaborate",
                "--target",
                "Migrate storage backend",
                "--medium",
                "workshop",
                "--become",
                "--json",
            ],
            ("ok", "mode", "status", "charter", "receipt_sha256"),
        ),
        (
            ["benchmark", "--iterations", "5", "--json"],
            ("ok", "iterations", "python_us_per_call", "backend_active"),
        ),
    ],
)
def test_cli_json_commands(
    capsys: pytest.CaptureFixture[str],
    argv: list[str],
    expected_keys: tuple[str, ...],
) -> None:
    """All CLI subcommands exit 0 and emit valid JSON containing expected fields."""
    rc = cli_main(argv)
    captured = capsys.readouterr()
    assert rc == 0
    payload = json.loads(captured.out)
    assert isinstance(payload, dict)
    for key in expected_keys:
        assert key in payload


def test_cli_lookup_text_and_fallacy(capsys: pytest.CaptureFixture[str]) -> None:
    """Verify non-JSON lookup and fallacy counter-move lookup exit 0."""
    rc_plain = cli_main(["lookup", "PARL-001"])
    out_plain = capsys.readouterr().out
    assert rc_plain == 0
    assert "PARL-001" in out_plain

    rc_fallacy = cli_main(["lookup", "AD_HOMINEM", "--fallacy", "--json"])
    payload = json.loads(capsys.readouterr().out)
    assert rc_fallacy == 0
    assert payload["ok"] is True
    assert payload["count"] >= 1


def test_cli_review_team_markdown_become_and_missing_target(
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Verify CLI review-team/collaborate --markdown, --become, --disciplines, and missing target."""
    rc_missing = cli_main(["review-team"])
    captured_missing = capsys.readouterr()
    assert rc_missing != 0
    assert "target" in captured_missing.err.lower()

    rc_become_md = cli_main(
        [
            "collaborate",
            "Zero-trust telemetry service",
            "--medium",
            "forum",
            "--disciplines",
            "Security,Reliability,Ergonomics",
            "--aspects",
            "auth,latency",
            "--become",
            "--markdown",
        ]
    )
    out_become = capsys.readouterr().out
    assert rc_become_md == 0
    assert "# Collaborative Review Team Charter: Zero-trust telemetry service" in out_become
    assert "## Team Roster" in out_become

    rc_full_md = cli_main(
        [
            "review-team",
            "--target",
            "Zero-trust telemetry service",
            "--medium",
            "Custom Architecture Crucible",
            "--medium-type",
            "arena",
            "--target-kind",
            "tool",
            "--disciplines",
            '["Security","Architecture"]',
            "--markdown",
        ]
    )
    out_full = capsys.readouterr().out
    assert rc_full_md == 0
    assert "# Collaborative Multi-Discipline Review: Zero-trust telemetry service" in out_full
    assert "## Disciplinary Assessments" in out_full
    assert "## Verification & Wire Receipt" in out_full


def test_collaborative_review_team_live_callback_and_minority_shield() -> None:
    """Live agent_callback executes blind, cross-exam, rebuttal, and synergy stages."""
    from rostra.review_team import run_collaborative_review

    seen_stages: list[tuple[str, str]] = []

    def live_callback(
        stage: str,
        card: Any,
        prompt: str,
        context: dict[str, Any],
    ) -> dict[str, Any]:
        del prompt
        seen_stages.append((stage, str(context.get("substage", ""))))
        if stage == "blind_assessment":
            is_sec = "security" in card.role
            return {
                "content": (
                    f"[{card.name}] Assessment of Service Mesh Gate: "
                    f"{'high auth hardening gap found' if is_sec else 'modular routing passes checks'}."
                ),
                "speech_act": "propose",
                "score": 5.2 if is_sec else 8.8,
                "severity": "high" if is_sec else "low",
                "strengths": ["Clear service contract"],
                "risks": [
                    "Missing mTLS rotation on admin route" if is_sec else "Minor latency jitter"
                ],
                "recommendations": [
                    "Enforce mTLS rotation on admin route" if is_sec else "Track p99 histogram"
                ],
                "evidence_refs": [f"audit:{card.agent_id}"],
            }
        if context.get("substage") == "cross_exam":
            return {
                "content": "Does Service Mesh Gate enforce mTLS rotation on admin route?",
                "speech_act": "cross_exam",
                "evidence_refs": ["xexam:sec"],
            }
        if context.get("substage") == "rebuttal":
            recap = context.get("recap_target", "")
            return {
                "content": (
                    f"Recapping concern ({recap}): however, Service Mesh Gate needs mTLS rotation."
                ),
                "speech_act": "rebut",
                "evidence_refs": ["recap:arch"],
            }
        return {
            "content": "Pairing architectural modularity with verification checks strengthens rollout.",
            "speech_act": "rebut",
            "evidence_refs": ["synergy:pair"],
        }

    res = run_collaborative_review(
        "Service Mesh Gate",
        medium="tribunal",
        target_kind="tool",
        brief="Evaluate auth boundaries before production launch",
        agent_callback=live_callback,
    )
    assert res["ok"] is True
    assert res["verdict"] == "READY_WITH_REVISIONS"
    assert len(res["minority_reports"]) >= 1
    assert len(res["unresolved_tensions"]) >= 1
    assert ("blind_assessment", "") in seen_stages
    assert ("cross_pollination", "cross_exam") in seen_stages
    assert ("cross_pollination", "rebuttal") in seen_stages
    assert ("cross_pollination", "synergy") in seen_stages
    assert len(res["receipt_sha256"]) == 64

    repeat = run_collaborative_review(
        "Service Mesh Gate",
        medium="tribunal",
        target_kind="tool",
        brief="Evaluate auth boundaries before production launch",
        agent_callback=live_callback,
    )
    assert repeat["receipt_sha256"] == res["receipt_sha256"]

    blocked = run_collaborative_review(
        "Legacy Admin Endpoint",
        medium="tribunal",
        target_kind="tool",
        disciplines=[
            {
                "discipline": "Security",
                "score": 2.0,
                "severity": "critical",
                "risks": ["CWE-287 bypass"],
            },
            {
                "discipline": "QA",
                "score": 4.0,
                "severity": "high",
                "risks": ["Missing regression suite"],
            },
            {
                "discipline": "Architecture",
                "score": 9.0,
                "severity": "low",
                "strengths": ["Clean interfaces"],
            },
        ],
    )
    assert blocked["verdict"] == "BLOCKED"
    assert len(blocked["minority_reports"]) == 1


# ---------------------------------------------------------------------------
# 5. MCP server (rostra.mcp_server)
# ---------------------------------------------------------------------------


def test_mcp_protocol_lifecycle_and_all_tools() -> None:
    """Verify initialize, ping, notifications, tools/list, tools/call, and errors."""
    for proto_ver in SUPPORTED_PROTOCOL_VERSIONS:
        init_resp = handle_jsonrpc_request(
            {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "initialize",
                "params": {"protocolVersion": proto_ver},
            }
        )
        assert init_resp is not None
        assert init_resp["result"]["protocolVersion"] == proto_ver
        assert init_resp["result"]["serverInfo"]["name"] == "rostra-mcp"

    ping_resp = handle_jsonrpc_request({"jsonrpc": "2.0", "id": 2, "method": "ping"})
    assert ping_resp == {"jsonrpc": "2.0", "id": 2, "result": {}}

    notif_resp = handle_jsonrpc_request(
        {"jsonrpc": "2.0", "method": "notifications/initialized", "params": {}}
    )
    assert notif_resp is None

    list_resp = handle_jsonrpc_request({"jsonrpc": "2.0", "id": 3, "method": "tools/list"})
    assert list_resp is not None
    tools = list_resp["result"]["tools"]
    assert len(tools) == 9
    assert [t["name"] for t in tools] == [t["name"] for t in MCP_TOOLS]

    tool_calls: list[tuple[str, dict[str, Any]]] = [
        ("rostra_rules_catalog", {"summary": True}),
        (
            "rostra_audit_turn",
            {
                "text": "Benchmark proves 2ms p99 latency.",
                "motion": "Benchmark latency",
                "has_evidence_ref": True,
            },
        ),
        ("rostra_compress_wire", {"claim": "Keep persistent pipe open", "turn_id": "T1"}),
        ("rostra_solve_dung", {"nodes": ["A", "B"], "edges": [["A", "B"]]}),
        ("rostra_debate_rationale", {"motion": "Choose cache", "options": ["SQLite", "Redis"]}),
        (
            "rostra_review_tribunal",
            {
                "motion": "Patch auth",
                "findings": [{"id": "F1", "summary": "ok", "mitigated": True}],
            },
        ),
        (
            "rostra_redteam_crucible",
            {
                "motion": "Harden CLI",
                "attack_vectors": ["Buffer flood"],
                "defenses": ["Line size guard for Buffer flood"],
            },
        ),
        ("rostra_benchmark", {"iterations": 3}),
        (
            "rostra_collaborative_review",
            {
                "target": "Harden API gateway",
                "medium": "workshop",
                "target_kind": "tool",
                "mode": "both",
                "markdown": True,
            },
        ),
    ]

    for idx, (tool_name, args) in enumerate(tool_calls, start=10):
        resp = handle_jsonrpc_request(
            {
                "jsonrpc": "2.0",
                "id": idx,
                "method": "tools/call",
                "params": {"name": tool_name, "arguments": args},
            }
        )
        assert resp is not None
        result = resp["result"]
        assert result["isError"] is False
        parsed = json.loads(result["content"][0]["text"])
        assert isinstance(parsed, dict)

    # Error handling inside tools/call
    err_tool = handle_jsonrpc_request(
        {
            "jsonrpc": "2.0",
            "id": 99,
            "method": "tools/call",
            "params": {"name": "nonexistent_tool", "arguments": {}},
        }
    )
    assert err_tool is not None
    assert err_tool["result"]["isError"] is True
    assert "Unknown tool" in err_tool["result"]["content"][0]["text"]

    # Unknown JSON-RPC method -> -32601
    unknown_method = handle_jsonrpc_request(
        {"jsonrpc": "2.0", "id": 100, "method": "tools/unknown"}
    )
    assert unknown_method is not None
    assert unknown_method["error"]["code"] == -32601


def test_mcp_stdio_invalid_json_and_oversized_line_rejection() -> None:
    """Verify serve_mcp_stdio returns -32700 on invalid JSON and -32600 on >4 MiB line."""
    oversized_line = "x" * (MAX_STDIN_LINE_BYTES + 128)
    stdin_payload = (
        "\n".join(
            [
                "{not-valid-json",
                oversized_line,
                json.dumps({"jsonrpc": "2.0", "id": 7, "method": "ping"}),
            ]
        )
        + "\n"
    )

    in_stream = io.StringIO(stdin_payload)
    out_stream = io.StringIO()
    rc = serve_mcp_stdio(stdin=in_stream, stdout=out_stream)
    assert rc == 0

    responses = [json.loads(line) for line in out_stream.getvalue().splitlines() if line.strip()]
    assert len(responses) == 3
    assert responses[0]["error"]["code"] == -32700
    assert responses[1]["error"]["code"] == -32600
    assert responses[2] == {"jsonrpc": "2.0", "id": 7, "result": {}}


# ---------------------------------------------------------------------------
# 6. Bridges (rostra.bridges)
# ---------------------------------------------------------------------------


def test_bridges_fallback_mode_when_optional_packages_absent(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """All bridge functions fall back cleanly when optional sibling modules are absent."""
    optional_names = {"rationale_engine", "eloquence_engine", "pause_effect", "ste_writer"}
    real_import = importlib.import_module

    def missing_import(name: str, package: str | None = None) -> Any:
        if name in optional_names:
            raise ImportError(f"Simulated missing package: {name}")
        return real_import(name, package)

    monkeypatch.setattr(importlib, "import_module", missing_import)

    avail = available_bridges()
    assert avail == {
        "rationale_engine": False,
        "eloquence_engine": False,
        "pause_effect": False,
        "ste_writer": False,
    }

    ste = audit_ste_bridge("Keep the worker pipe open to maintain low latency.")
    assert ste["source"] == "rostra.fallback"
    assert ste["passed"] is True
    assert ste["ste_score"] == 100.0

    wire = compose_wire_compression(
        "Use a persistent Rust worker pipe with explicit timeouts to prevent latency spikes "
        "and keep memory overhead minimal across many repeated calls in production workloads.",
        turn_id="T9",
        speaker="BridgeTest",
        act="CLAIM",
        max_claim_words=10,
    )
    assert wire["bridges_used"] == []
    assert wire["wire_line"].startswith("@turn ")

    mcda = evaluate_mcda_bridge(
        [
            {"name": "Alpha", "scores": {"speed": 9.0, "safety": 8.0}, "complexity": 1.0},
            {"name": "Beta", "scores": {"speed": 6.0, "safety": 9.5}, "complexity": 2.0},
        ],
        {"speed": 0.6, "safety": 0.4},
        perturbation=0.15,
    )
    assert mcda["source"] == "rostra.builtin"
    assert mcda["winner"] == "Alpha"
    assert len(mcda["ranking"]) == 2


def test_bridges_with_mocked_external_modules(monkeypatch: pytest.MonkeyPatch) -> None:
    """Bridge functions delegate to ste_writer, eloquence_engine, pause_effect, and rationale_engine."""
    fake_ste = SimpleNamespace(
        audit_text=lambda text: {
            "ste_compliance_score": 94.0,
            "ai_fluff_count": 0,
            "passive_voice_count": 0,
        }
    )
    fake_eloq = SimpleNamespace(
        audit_ste100=lambda text, mode="strict": {"score": 91.5, "passed": True}
    )
    fake_pause = SimpleNamespace(
        compress_context=lambda text, target_ratio=0.35: SimpleNamespace(
            skeleton_text="Persistent pipe lowers p99 latency."
        )
    )
    fake_rationale = SimpleNamespace(
        evaluate_tradeoff_matrix=lambda opts, wts, perturbation=0.15: {
            "winner": opts[0]["name"],
            "margin": 1.25,
            "fragile_flip_detected": False,
            "sensitivity_flips": [],
            "ranking": [{"option": opts[0]["name"], "net_score": 9.0}],
        }
    )
    fake_mods: dict[str, Any] = {
        "ste_writer": fake_ste,
        "eloquence_engine": fake_eloq,
        "pause_effect": fake_pause,
        "rationale_engine": fake_rationale,
    }

    optional_names = {"rationale_engine", "eloquence_engine", "pause_effect", "ste_writer"}
    real_import = importlib.import_module

    def mocked_import(name: str, package: str | None = None) -> Any:
        if name in fake_mods:
            return fake_mods[name]
        if name in optional_names:
            raise ImportError(f"Simulated missing package: {name}")
        return real_import(name, package)

    monkeypatch.setattr(importlib, "import_module", mocked_import)

    assert available_bridges() == {
        "rationale_engine": True,
        "eloquence_engine": True,
        "pause_effect": True,
        "ste_writer": True,
    }

    ste = audit_ste_bridge("Simple direct claim.")
    assert ste["source"] == "ste_writer"
    assert ste["ste_score"] == 94.0
    assert ste["passed"] is True

    wire = compose_wire_compression(
        "This intentionally long sentence contains well over ten separate words so pause effect runs.",
        turn_id="T10",
        max_claim_words=6,
    )
    assert "pause_effect" in wire["bridges_used"]
    assert "ste_writer" in wire["bridges_used"]
    assert wire["ste_score"] == 94.0

    mcda = evaluate_mcda_bridge(
        [{"name": "OptionX", "scores": {"cost": 8.0}}],
        {"cost": 1.0},
    )
    assert mcda["source"] == "rationale_engine"
    assert mcda["winner"] == "OptionX"
    assert mcda["margin"] == 1.25

    # When ste_writer is absent, audit_ste_bridge falls through to eloquence_engine
    fake_mods.pop("ste_writer")
    ste_eloq = audit_ste_bridge("Simple direct claim.")
    assert ste_eloq["source"] == "eloquence_engine"
    assert ste_eloq["ste_score"] == 91.5


# ---------------------------------------------------------------------------
# 7. 100-cycle RustWorker FD-leak check
# ---------------------------------------------------------------------------


def test_rust_worker_100_cycle_fd_leak_check(monkeypatch: pytest.MonkeyPatch) -> None:
    """Spawn, call, and close _RustWorkerClient 100 times with zero /proc/self/fd leak."""
    monkeypatch.delenv("ROSTRA_DISABLE_RUST", raising=False)
    binary = find_worker_binary()
    if binary is None:
        pytest.skip("Compiled rostra-worker binary not found for FD-leak test")

    # Ensure global singleton pipe is closed before taking baseline FD snapshot.
    _close_rust_worker()
    gc.collect()
    fds_before = _count_open_fds()

    payload = {
        "nodes": [{"id": "A", "stance": "PRO", "evidence_weight": 0.9}],
        "edges": [],
    }

    for _ in range(100):
        client = _RustWorkerClient()
        try:
            res = client.call("solve_dung", payload)
            assert res is not None
            assert res["grounded_ids"] == ["A"]
        finally:
            client.close()

    gc.collect()
    fds_after = _count_open_fds()
    fd_delta = fds_after - fds_before
    assert fd_delta == 0, (
        f"FD leak detected: delta={fd_delta} (before={fds_before}, after={fds_after})"
    )
    assert sys.platform.startswith("linux")
