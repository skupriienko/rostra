"""Command-line interface for rostra."""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any

from .arenas import (
    audit_turn_with_comm_mechanics,
    debate_rationale_layers,
    run_code_review_tribunal,
    run_redteam_crucible,
)
from .bridges import compose_wire_compression
from .mcp_server import query_rules_catalog, serve_mcp_stdio
from .review_team import render_collaborative_review_markdown, run_collaborative_review
from .rules_catalog import get_rule, recommend_counter_moves, search_rules
from .rust_core import benchmark_backends, solve_dung_raw


def _parse_json_or_csv(raw: str) -> Any:
    stripped = raw.strip()
    if stripped.startswith(("[", "{")):
        return json.loads(stripped)
    return [part.strip() for part in stripped.split(",") if part.strip()]


def _parse_edges(raw: str) -> list[Any]:
    stripped = raw.strip()
    if stripped.startswith("["):
        return list(json.loads(stripped))
    edges: list[list[str]] = []
    for part in stripped.split(","):
        token = part.strip()
        if "->" in token:
            src, dst = token.split("->", 1)
            edges.append([src.strip(), dst.strip()])
        elif ":" in token:
            src, dst = token.split(":", 1)
            edges.append([src.strip(), dst.strip()])
    return edges


def _lookup_rule_cli(query: str, *, fallacy: bool = False) -> dict[str, Any]:
    if fallacy:
        moves = recommend_counter_moves(query)
        return {"ok": len(moves) > 0, "count": len(moves), "counter_moves": moves}
    exact = get_rule(query)
    if exact is not None:
        return {"ok": True, "count": 1, "rule": exact.to_dict(), "rules": [exact.to_dict()]}
    hits = search_rules(query, limit=10)
    return {"ok": len(hits) > 0, "count": len(hits), "rules": [r.to_dict() for r in hits]}


def _emit(payload: dict[str, Any], as_json: bool) -> None:
    if as_json:
        print(json.dumps(payload, indent=2, ensure_ascii=False))
    else:
        for k, v in payload.items():
            if isinstance(v, (dict, list)):
                print(f"{k}: {json.dumps(v, ensure_ascii=False)}")
            else:
                print(f"{k}: {v}")


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="rostra",
        description="Rostra dialectical multi-agent debate & Dung argumentation CLI.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_rules = sub.add_parser(
        "rules",
        help="List or summarize the 164-entry catalog across 8 traditions (rules, axioms, mechanics)",
    )
    p_rules.add_argument("--tradition", default=None)
    p_rules.add_argument("--arena", default=None)
    p_rules.add_argument(
        "--kind",
        default=None,
        help="Filter by kind: axiom, rule, mechanic, theoretical_law, standard, practical_tip",
    )
    p_rules.add_argument("--tag", default=None)
    p_rules.add_argument("--summary", action="store_true")
    p_rules.add_argument("--limit", type=int, default=50)
    p_rules.add_argument("--json", action="store_true")

    p_lookup = sub.add_parser("lookup", help="Lookup a rule by ID, keyword, or fallacy code")
    p_lookup.add_argument("query")
    p_lookup.add_argument("--fallacy", action="store_true")
    p_lookup.add_argument("--json", action="store_true")

    p_comp = sub.add_parser("compress", help="Compress claim/prose into `@turn` STE-100 wire")
    p_comp.add_argument("text")
    p_comp.add_argument("--turn-id", default="T0")
    p_comp.add_argument("--speaker", default="Agent")
    p_comp.add_argument("--act", default="CLAIM")
    p_comp.add_argument("--target", default="NONE")
    p_comp.add_argument("--data-ref", default="NONE")
    p_comp.add_argument("--warrant", default="")
    p_comp.add_argument("--max-words", type=int, default=20)
    p_comp.add_argument("--json", action="store_true")

    p_aud = sub.add_parser(
        "audit-turn",
        help="Audit a debate turn for fallacies, drift, sycophancy, coercion, and recap receipt",
    )
    p_aud.add_argument("text")
    p_aud.add_argument("--motion", default="")
    p_aud.add_argument("--act", default="ASSERT")
    p_aud.add_argument("--prior-text", default="")
    p_aud.add_argument("--evidence-ref", action="store_true")
    p_aud.add_argument(
        "--recap-target", default="", help="Optional target claim for Closed-Loop Recap Receipt"
    )
    p_aud.add_argument("--json", action="store_true")

    p_solve = sub.add_parser("solve", help="Solve a Dung Abstract Argumentation Framework")
    p_solve.add_argument(
        "--nodes", "--arguments", dest="nodes", required=True, help="JSON list or CSV"
    )
    p_solve.add_argument(
        "--edges", "--attacks", dest="edges", required=True, help="JSON list or 'A->B,B->C'"
    )
    p_solve.add_argument("--json", action="store_true")

    p_deb = sub.add_parser("debate-rationale", help="Run RationaleLayerArena (L1..L5 + Dung/MCDA)")
    p_deb.add_argument("--motion", required=True)
    p_deb.add_argument("--options", required=True, help="JSON list or comma-separated options")
    p_deb.add_argument("--weights", default=None, help="Optional JSON mapping of criterion weights")
    p_deb.add_argument("--door-type", default="two_way", choices=["two_way", "one_way"])
    p_deb.add_argument("--semantics", default="grounded")
    p_deb.add_argument("--json", action="store_true")

    p_rev = sub.add_parser("review-code", help="Run CodeReviewTribunal")
    p_rev.add_argument("--motion", required=True)
    p_rev.add_argument("--findings", required=True, help="JSON list or comma-separated findings")
    p_rev.add_argument("--semantics", default="grounded")
    p_rev.add_argument("--json", action="store_true")

    p_red = sub.add_parser("redteam", help="Run RedTeamCrucible")
    p_red.add_argument("--motion", required=True)
    p_red.add_argument(
        "--attacks", required=True, help="JSON list or comma-separated attack vectors"
    )
    p_red.add_argument(
        "--defenses", required=True, help="JSON list or comma-separated defense controls"
    )
    p_red.add_argument("--semantics", default="grounded")
    p_red.add_argument("--json", action="store_true")

    p_rt = sub.add_parser(
        "review-team",
        aliases=["collaborate"],
        help="Build a collaborative multi-discipline review team charter or run a full review",
    )
    p_rt.add_argument("target_pos", nargs="?", default=None, help="Target tool, topic, or goal")
    p_rt.add_argument("--target", "-t", default=None, help="Target tool, topic, or goal")
    p_rt.add_argument(
        "--medium",
        "-m",
        default="roundtable",
        help="Collaborative medium, tool, arena, or place",
    )
    p_rt.add_argument(
        "--medium-type",
        choices=["auto", "medium", "collaborative_tool", "arena", "place"],
        default="auto",
    )
    p_rt.add_argument(
        "--target-kind",
        "-k",
        choices=["auto", "tool", "topic", "goal", "encyclopedic_article", "any"],
        default="auto",
    )
    p_rt.add_argument(
        "--disciplines",
        "-d",
        default=None,
        help="Optional CSV or JSON list of disciplines",
    )
    p_rt.add_argument("--brief", default="", help="Optional context brief")
    p_rt.add_argument("--aspects", default=None, help="Optional CSV or JSON list of aspects")
    p_rt.add_argument("--mode", choices=["both", "run", "charter"], default="both")
    p_rt.add_argument("--become", action="store_true", help="Alias for --mode charter")
    p_rt.add_argument("--semantics", default="grounded")
    p_rt.add_argument("--markdown", action="store_true", help="Render English Markdown output")
    p_rt.add_argument("--json", action="store_true")

    p_bench = sub.add_parser("benchmark", help="Benchmark Rust worker vs Python fallback latency")
    p_bench.add_argument("--iterations", type=int, default=200)
    p_bench.add_argument("--json", action="store_true")

    sub.add_parser("mcp", help="Run stdio JSON-RPC 2.0 MCP server")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _build_parser().parse_args(argv)
    cmd = args.command

    if cmd == "mcp":
        return serve_mcp_stdio()

    if cmd == "rules":
        res = query_rules_catalog(
            tradition=args.tradition,
            arena=args.arena,
            tag=args.tag,
            kind=args.kind,
            summary=args.summary,
            limit=args.limit,
        )
        _emit(res, args.json)
        return 0

    if cmd == "lookup":
        res = _lookup_rule_cli(args.query, fallacy=args.fallacy)
        _emit(res, args.json)
        return 0 if res.get("ok") else 1

    if cmd == "compress":
        res = compose_wire_compression(
            args.text,
            turn_id=args.turn_id,
            speaker=args.speaker,
            act=args.act,
            target=args.target,
            data_ref=args.data_ref,
            warrant=args.warrant,
            max_claim_words=args.max_words,
        )
        _emit(res, args.json)
        return 0

    if cmd == "audit-turn":
        recap_target = str(args.recap_target or "")
        res = audit_turn_with_comm_mechanics(
            args.text,
            motion=args.motion,
            act=args.act,
            prior_text=args.prior_text,
            has_evidence_ref=args.evidence_ref,
            recap_target=recap_target,
            require_recap=bool(recap_target.strip()),
        )
        _emit(res, args.json)
        return 0 if res.get("passed") else 1

    if cmd == "solve":
        node_list = _parse_json_or_csv(args.nodes)
        edge_list = _parse_edges(args.edges)
        res = solve_dung_raw(node_list, edge_list)
        _emit(res, args.json)
        return 0

    if cmd == "debate-rationale":
        opts = _parse_json_or_csv(args.options)
        wts = json.loads(args.weights) if args.weights else None
        res = debate_rationale_layers(
            args.motion,
            opts,
            weights=wts,
            door_type=args.door_type,
            semantics=args.semantics,
        )
        _emit(res, args.json)
        return 0

    if cmd == "review-code":
        f_list = _parse_json_or_csv(args.findings)
        res = run_code_review_tribunal(args.motion, f_list, semantics=args.semantics)
        _emit(res, args.json)
        return 0

    if cmd == "redteam":
        atk_list = _parse_json_or_csv(args.attacks)
        def_list = _parse_json_or_csv(args.defenses)
        res = run_redteam_crucible(args.motion, atk_list, def_list, semantics=args.semantics)
        _emit(res, args.json)
        return 0

    if cmd in {"review-team", "collaborate"}:
        target = args.target if args.target is not None else args.target_pos
        if not target or not str(target).strip():
            err_msg = "target is required (pass positional target or --target)"
            if args.json:
                print(json.dumps({"ok": False, "error": err_msg}, ensure_ascii=False))
            else:
                print(f"Error: {err_msg}", file=sys.stderr)
            return 2
        disciplines = _parse_json_or_csv(args.disciplines) if args.disciplines else None
        aspects = _parse_json_or_csv(args.aspects) if args.aspects else ()
        eff_mode = "charter" if args.become else args.mode
        res = run_collaborative_review(
            str(target),
            medium=args.medium,
            medium_type=args.medium_type,
            target_kind=args.target_kind,
            disciplines=disciplines,
            brief=args.brief,
            aspects=aspects,
            mode=eff_mode,
            semantics=args.semantics,
        )
        if args.markdown:
            print(render_collaborative_review_markdown(res, mode=eff_mode))
        else:
            _emit(res, args.json)
        return 0

    if cmd == "benchmark":
        res = benchmark_backends(iterations=args.iterations)
        _emit(res, args.json)
        return 0

    return 2


if __name__ == "__main__":
    sys.exit(main())
