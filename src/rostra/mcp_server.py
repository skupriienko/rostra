"""Zero-dependency 9-tool Stdio JSON-RPC 2.0 MCP server for rostra."""

from __future__ import annotations

import json
import sys
from typing import IO, Any

from .arenas import (
    audit_turn_with_comm_mechanics,
    debate_rationale_layers,
    run_code_review_tribunal,
    run_redteam_crucible,
)
from .bridges import compose_wire_compression
from .review_team import render_collaborative_review_markdown, run_collaborative_review
from .rules_catalog import (
    catalog_summary,
    get_rule,
    list_rules,
    recommend_counter_moves,
    search_rules,
)
from .rust_core import benchmark_backends, solve_dung_raw

SUPPORTED_PROTOCOL_VERSIONS = ("2026-07-28", "2025-11-25", "2024-11-05")
MAX_STDIN_LINE_BYTES = 4_194_304
SERVER_NAME = "rostra-mcp"
SERVER_VERSION = "1.1.0"

MCP_TOOLS: tuple[dict[str, Any], ...] = (
    {
        "name": "rostra_rules_catalog",
        "description": (
            "Query the 164-entry dialectical debate & communication-science catalog across "
            "8 traditions by tradition, arena, kind, tag, rule_id, fallacy_code, or keyword."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "tradition": {"type": "string"},
                "arena": {"type": "string"},
                "kind": {
                    "type": "string",
                    "description": "Filter by entry kind: axiom, rule, mechanic, theoretical_law, standard, practical_tip.",
                },
                "tag": {"type": "string"},
                "rule_id": {"type": "string"},
                "fallacy_code": {"type": "string"},
                "query": {"type": "string"},
                "summary": {"type": "boolean", "default": False},
                "limit": {"type": "integer", "default": 50},
            },
        },
    },
    {
        "name": "rostra_audit_turn",
        "description": (
            "Audit a debate turn for fallacies, thesis drift, sycophancy, Grice novelty, "
            "Pozner-Dodd cross-exam compliance, No-Coercion adult-to-adult filter, "
            "semantic alignment, and optional Closed-Loop Recap verification."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "text": {"type": "string"},
                "motion": {"type": "string", "default": ""},
                "act": {"type": "string", "default": "ASSERT"},
                "prior_text": {"type": "string", "default": ""},
                "has_evidence_ref": {"type": "boolean", "default": False},
                "recap_target": {"type": "string", "default": ""},
            },
            "required": ["text"],
        },
    },
    {
        "name": "rostra_compress_wire",
        "description": "Compress a debate claim/turn into an STE-100 `@turn` wire frame using optional pause-effect + Rust core.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "claim": {"type": "string"},
                "text": {"type": "string"},
                "turn_id": {"type": "string", "default": "T0"},
                "speaker": {"type": "string", "default": "Agent"},
                "act": {"type": "string", "default": "CLAIM"},
                "target": {"type": "string", "default": "NONE"},
                "data_ref": {"type": "string", "default": "NONE"},
                "warrant": {"type": "string", "default": ""},
                "max_claim_words": {"type": "integer", "default": 20},
            },
        },
    },
    {
        "name": "rostra_solve_dung",
        "description": "Solve a Dung Abstract Argumentation Framework with evidence weighting, support edges, and minority shields.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "nodes": {"type": "array"},
                "edges": {"type": "array"},
                "arguments": {"type": "array"},
                "attacks": {"type": "array"},
            },
        },
    },
    {
        "name": "rostra_debate_rationale",
        "description": "Run the 5-layer RationaleLayerArena (Sunstein pre-commit, Pozner-Dodd cross-exam, Point of Order, Dung/MCDA).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "motion": {"type": "string"},
                "options": {"type": "array"},
                "weights": {"type": "object"},
                "door_type": {
                    "type": "string",
                    "enum": ["two_way", "one_way"],
                    "default": "two_way",
                },
                "semantics": {"type": "string", "default": "grounded"},
            },
            "required": ["motion", "options"],
        },
    },
    {
        "name": "rostra_review_tribunal",
        "description": "Run CodeReviewTribunal across Author, Skeptic, Security, and Arbiter counsels.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "motion": {"type": "string"},
                "findings": {"type": "array"},
                "semantics": {"type": "string", "default": "grounded"},
            },
            "required": ["motion", "findings"],
        },
    },
    {
        "name": "rostra_redteam_crucible",
        "description": "Run RedTeamCrucible pitting Red attack vectors against Blue defense controls.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "motion": {"type": "string"},
                "attack_vectors": {"type": "array"},
                "defenses": {"type": "array"},
                "semantics": {"type": "string", "default": "grounded"},
            },
            "required": ["motion", "attack_vectors", "defenses"],
        },
    },
    {
        "name": "rostra_benchmark",
        "description": "Benchmark Pure Safe Rust worker vs pure-Python fallback latency.",
        "inputSchema": {
            "type": "object",
            "properties": {"iterations": {"type": "integer", "default": 200}},
        },
    },
    {
        "name": "rostra_collaborative_review",
        "description": (
            "Compose and run a CollaborativeReviewTeam across any medium, collaborative tool, "
            "arena, or place (charter/become, full 4-stage review, or both) for any tool, topic, or goal."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "target": {"type": "string"},
                "medium": {"type": "string", "default": "roundtable"},
                "medium_type": {
                    "type": "string",
                    "enum": ["auto", "medium", "collaborative_tool", "arena", "place"],
                    "default": "auto",
                },
                "target_kind": {
                    "type": "string",
                    "enum": ["auto", "tool", "topic", "goal", "encyclopedic_article", "any"],
                    "default": "auto",
                },
                "disciplines": {"type": "array"},
                "brief": {"type": "string", "default": ""},
                "aspects": {"type": "array"},
                "mode": {
                    "type": "string",
                    "enum": ["both", "run", "charter"],
                    "default": "both",
                },
                "semantics": {"type": "string", "default": "grounded"},
                "include_charter": {"type": "boolean", "default": True},
                "markdown": {"type": "boolean", "default": False},
            },
            "required": ["target"],
        },
    },
)


def query_rules_catalog(
    *,
    tradition: str | None = None,
    arena: str | None = None,
    tag: str | None = None,
    kind: str | None = None,
    rule_id: str | None = None,
    fallacy_code: str | None = None,
    query: str | None = None,
    summary: bool = False,
    limit: int = 50,
) -> dict[str, Any]:
    """Query the 164-entry catalog across 8 traditions cleanly for CLI and MCP callers."""
    if summary:
        return {"ok": True, **catalog_summary()}
    if rule_id:
        rule = get_rule(rule_id)
        return {
            "ok": rule is not None,
            "count": 1 if rule else 0,
            "rules": [rule.to_dict()] if rule else [],
        }
    if fallacy_code:
        moves = recommend_counter_moves(fallacy_code)
        return {"ok": True, "count": len(moves), "counter_moves": moves}
    if query:
        hits = search_rules(query, limit=max(1, int(limit)))
        return {"ok": True, "count": len(hits), "rules": [r.to_dict() for r in hits]}

    matched = list_rules(tradition=tradition, arena=arena, tag=tag, kind=kind)
    capped = matched[: max(1, int(limit))]
    return {
        "ok": True,
        "count": len(matched),
        "returned": len(capped),
        "rules": [r.to_dict() for r in capped],
    }


def handle_tool_call(name: str, args: dict[str, Any]) -> dict[str, Any]:
    """Dispatch one MCP tool invocation and return a JSON-serializable dict."""
    if name == "rostra_rules_catalog":
        return query_rules_catalog(
            tradition=args.get("tradition"),
            arena=args.get("arena"),
            tag=args.get("tag"),
            kind=args.get("kind"),
            rule_id=args.get("rule_id"),
            fallacy_code=args.get("fallacy_code"),
            query=args.get("query"),
            summary=bool(args.get("summary", False)),
            limit=int(args.get("limit", 50)),
        )
    if name == "rostra_audit_turn":
        recap_target = str(args.get("recap_target", ""))
        return audit_turn_with_comm_mechanics(
            str(args["text"]),
            motion=str(args.get("motion", "")),
            act=str(args.get("act", "ASSERT")),
            prior_text=str(args.get("prior_text", "")),
            has_evidence_ref=bool(args.get("has_evidence_ref", False)),
            recap_target=recap_target,
            require_recap=bool(recap_target.strip()),
        )
    if name == "rostra_compress_wire":
        claim = str(args.get("claim", args.get("text", "")))
        return compose_wire_compression(
            claim,
            turn_id=str(args.get("turn_id", "T0")),
            speaker=str(args.get("speaker", "Agent")),
            act=str(args.get("act", "CLAIM")),
            target=str(args.get("target", "NONE")),
            data_ref=str(args.get("data_ref", "NONE")),
            warrant=str(args.get("warrant", "")),
            max_claim_words=int(args.get("max_claim_words", 20)),
        )
    if name == "rostra_solve_dung":
        nodes = args.get("nodes", args.get("arguments", []))
        edges = args.get("edges", args.get("attacks", []))
        return solve_dung_raw(nodes, edges)
    if name == "rostra_debate_rationale":
        return debate_rationale_layers(
            str(args["motion"]),
            args["options"],
            weights=args.get("weights"),
            door_type=str(args.get("door_type", "two_way")),
            semantics=str(args.get("semantics", "grounded")),
        )
    if name == "rostra_review_tribunal":
        return run_code_review_tribunal(
            str(args["motion"]),
            args["findings"],
            semantics=str(args.get("semantics", "grounded")),
        )
    if name == "rostra_redteam_crucible":
        return run_redteam_crucible(
            str(args["motion"]),
            args["attack_vectors"],
            args["defenses"],
            semantics=str(args.get("semantics", "grounded")),
        )
    if name == "rostra_benchmark":
        return benchmark_backends(iterations=int(args.get("iterations", 200)))
    if name == "rostra_collaborative_review":
        mode = str(args.get("mode", "both"))
        res = run_collaborative_review(
            str(args["target"]),
            medium=str(args.get("medium", "roundtable")),
            medium_type=str(args.get("medium_type", "auto")),
            target_kind=str(args.get("target_kind", "auto")),
            disciplines=args.get("disciplines"),
            brief=str(args.get("brief", "")),
            aspects=args.get("aspects") or (),
            mode=mode,
            semantics=str(args.get("semantics", "grounded")),
            include_charter=bool(args.get("include_charter", True)),
        )
        if args.get("markdown"):
            res["markdown"] = render_collaborative_review_markdown(res, mode=mode)
        return res
    raise KeyError(f"Unknown tool: {name}")


def handle_jsonrpc_request(req: dict[str, Any]) -> dict[str, Any] | None:
    """Process a single JSON-RPC 2.0 request object (returns None for notifications)."""
    req_id = req.get("id")
    method = str(req.get("method", ""))
    params = req.get("params") or {}

    if method.startswith("notifications/") or req_id is None:
        return None
    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}
    if method == "initialize":
        client_ver = str(params.get("protocolVersion", SUPPORTED_PROTOCOL_VERSIONS[0]))
        chosen = (
            client_ver
            if client_ver in SUPPORTED_PROTOCOL_VERSIONS
            else SUPPORTED_PROTOCOL_VERSIONS[0]
        )
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": chosen,
                "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
            },
        }
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": list(MCP_TOOLS)}}
    if method == "tools/call":
        tool_name = str(params.get("name", ""))
        tool_args = dict(params.get("arguments") or {})
        try:
            res = handle_tool_call(tool_name, tool_args)
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps(res, ensure_ascii=False)}],
                    "isError": False,
                },
            }
        except Exception as exc:  # noqa: BLE001
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps({"error": str(exc)})}],
                    "isError": True,
                },
            }
    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": -32601, "message": f"Method not found: {method}"},
    }


def serve_mcp_stdio(stdin: IO[str] | None = None, stdout: IO[str] | None = None) -> int:
    """Run newline-delimited JSON-RPC 2.0 MCP server with 4 MiB stdin line guard."""
    in_stream = stdin or sys.stdin
    out_stream = stdout or sys.stdout
    read_limit = MAX_STDIN_LINE_BYTES + 2

    while True:
        raw_line = in_stream.readline(read_limit)
        if not raw_line:
            break
        oversized = len(raw_line) == read_limit and not raw_line.endswith("\n")
        if oversized:
            while True:
                tail = in_stream.readline(read_limit)
                if not tail or tail.endswith("\n"):
                    break
        elif len(raw_line.rstrip("\r\n").encode("utf-8")) > MAX_STDIN_LINE_BYTES:
            oversized = True

        if oversized:
            err = {
                "jsonrpc": "2.0",
                "id": None,
                "error": {
                    "code": -32600,
                    "message": f"Request line exceeds maximum length of {MAX_STDIN_LINE_BYTES} bytes",
                },
            }
            out_stream.write(json.dumps(err) + "\n")
            out_stream.flush()
            continue

        line = raw_line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except json.JSONDecodeError:
            err = {
                "jsonrpc": "2.0",
                "id": None,
                "error": {"code": -32700, "message": "Parse error"},
            }
            out_stream.write(json.dumps(err) + "\n")
            out_stream.flush()
            continue

        if isinstance(req, dict):
            resp = handle_jsonrpc_request(req)
            if resp is not None:
                out_stream.write(json.dumps(resp, ensure_ascii=False) + "\n")
                out_stream.flush()
    return 0


def main() -> int:
    if any(arg in {"-h", "--help"} for arg in sys.argv[1:]):
        sys.stdout.write(
            f"usage: {SERVER_NAME} [-h]\n\n"
            f"{SERVER_NAME} ({SERVER_VERSION}) — stdio JSON-RPC 2.0 MCP server.\n"
        )
        return 0
    return serve_mcp_stdio()


if __name__ == "__main__":
    sys.exit(main())
