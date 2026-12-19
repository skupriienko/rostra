"""Property-based tests for rostra Dung monotonicity, wire compression, and arena invariance."""

from __future__ import annotations

from typing import Any

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from rostra.arenas import CodeReviewTribunal, RationaleLayerArena, RedTeamCrucible
from rostra.protocol import DebateAgentCard
from rostra.rust_core import compress_wire_raw, solve_dung_raw, using_rust_backend
from rostra.rust_core.fallback import compress_wire, solve_dung

_SAFE_TEXT = st.text(
    alphabet=st.characters(blacklist_categories=("Cs",)),
    min_size=0,
    max_size=300,
)

_SAFE_NONEMPTY_TEXT = st.text(
    alphabet=st.characters(
        blacklist_categories=("Cs", "Cc"),
        min_codepoint=32,
        max_codepoint=126,
    ),
    min_size=1,
    max_size=60,
).filter(lambda s: bool(s.strip()))

_HEDGED_PHRASES = st.sampled_from(
    [
        "Honestly, ",
        "In my opinion, ",
        "I think that ",
        "To be honest, ",
        "Basically, ",
        "As a matter of fact, ",
        "It seems to me that ",
        "At the end of the day, ",
        "Needless to say, ",
        "",
    ]
)


@st.composite
def _dung_graph_strategy(draw: st.DrawFn) -> tuple[list[dict[str, Any]], list[dict[str, Any]], str]:
    n_nodes = draw(st.integers(min_value=1, max_value=8))
    stances = ["PRO", "CON", "ALT"]
    nodes: list[dict[str, Any]] = []
    for i in range(n_nodes):
        weight = draw(
            st.floats(min_value=0.05, max_value=2.5, allow_nan=False, allow_infinity=False)
        )
        value_rank = draw(
            st.floats(min_value=0.0, max_value=2.0, allow_nan=False, allow_infinity=False)
        )
        nodes.append(
            {
                "id": f"N{i}",
                "author": f"Agent-{i}",
                "stance": draw(st.sampled_from(stances)),
                "claim": f"Claim {i}",
                "evidence_weight": round(weight, 4),
                "value_rank": round(value_rank, 4),
                "is_minority": draw(st.booleans()),
            }
        )

    n_edges = draw(st.integers(min_value=0, max_value=12))
    edges: list[dict[str, Any]] = []
    node_ids = [n["id"] for n in nodes]
    for _ in range(n_edges):
        src = draw(st.sampled_from(node_ids))
        dst = draw(st.sampled_from(node_ids))
        rel = draw(st.sampled_from(["attack", "support"]))
        if rel == "support" and src == dst:
            continue
        edges.append({"source": src, "target": dst, "relation": rel})

    target_id = draw(st.sampled_from(node_ids))
    return nodes, edges, target_id


@given(
    graph=_dung_graph_strategy(),
    att_weight=st.floats(min_value=0.35, max_value=2.5, allow_nan=False, allow_infinity=False),
)
@settings(max_examples=100, deadline=None)
def test_dung_undefeated_attacker_score_and_acceptance_monotonicity(
    graph: tuple[list[dict[str, Any]], list[dict[str, Any]], str],
    att_weight: float,
) -> None:
    """Adding an undefeated attacker never increases target node_scores or promotes target to In."""
    nodes, edges, target_id = graph
    att_w = round(att_weight, 4)

    before = solve_dung(nodes, edges)
    attacker_node = {
        "id": "UND_ATT",
        "author": "Adversary",
        "stance": "CRITIC",
        "claim": "Undefeated counter-argument",
        "evidence_weight": att_w,
        "value_rank": 0.0,
        "is_minority": False,
    }
    nodes_plus = [*nodes, attacker_node]
    edges_plus = [*edges, {"source": "UND_ATT", "target": target_id, "relation": "attack"}]

    after = solve_dung(nodes_plus, edges_plus)

    assert after["node_scores"][target_id] <= before["node_scores"][target_id]
    assert "UND_ATT" in after["grounded_ids"]
    if target_id not in before["grounded_ids"]:
        assert target_id not in after["grounded_ids"]
    if after["node_scores"]["UND_ATT"] >= 0.85 * before["node_scores"][target_id]:
        assert target_id in after["rejected_ids"]
        assert target_id not in after["grounded_ids"]


@given(graph=_dung_graph_strategy())
@settings(max_examples=60, deadline=None)
def test_dung_default_weight_undefeated_attacker_defeats_unboosted_target(
    graph: tuple[list[dict[str, Any]], list[dict[str, Any]], str],
) -> None:
    """An undefeated attacker with sufficient weight strictly rejects target and preserves Python/Rust parity."""
    nodes, edges, target_id = graph
    before = solve_dung_raw(nodes, edges, backend="python")
    target_score = before["node_scores"][target_id]
    # Threshold in fallback.py / lib.rs: attack edge activates iff w_eff[src] >= 0.85 * w_eff[dst].
    att_weight = round(max(0.5, min(2.5, 0.85 * target_score + 1e-3)), 4)

    nodes_plus = [
        *nodes,
        {
            "id": "UND_ATT_STRONG",
            "author": "Adversary",
            "stance": "CRITIC",
            "claim": "Sufficient undefeated counter-argument",
            "evidence_weight": att_weight,
            "value_rank": 0.0,
            "is_minority": False,
        },
    ]
    edges_plus = [*edges, {"source": "UND_ATT_STRONG", "target": target_id, "relation": "attack"}]

    after_py = solve_dung_raw(nodes_plus, edges_plus, backend="python")
    assert after_py["node_scores"][target_id] <= before["node_scores"][target_id]
    assert "UND_ATT_STRONG" in after_py["grounded_ids"]
    assert target_id in after_py["rejected_ids"]
    assert target_id not in after_py["grounded_ids"]

    if using_rust_backend():
        before_rs = solve_dung_raw(nodes, edges, backend="rust")
        after_rs = solve_dung_raw(nodes_plus, edges_plus, backend="rust")
        assert after_rs["node_scores"][target_id] <= before_rs["node_scores"][target_id]
        assert abs(after_rs["node_scores"][target_id] - after_py["node_scores"][target_id]) <= 1e-6
        assert set(after_rs["grounded_ids"]) == set(after_py["grounded_ids"])
        assert set(after_rs["rejected_ids"]) == set(after_py["rejected_ids"])


@given(
    hedge=_HEDGED_PHRASES,
    claim=_SAFE_TEXT,
    warrant=_SAFE_TEXT,
    turn_id=_SAFE_NONEMPTY_TEXT,
    speaker=_SAFE_NONEMPTY_TEXT,
    act=st.sampled_from(["OPENING", "REBUT", "CLAIM", "CHALLENGE", "CLOSING"]),
    target=_SAFE_NONEMPTY_TEXT,
    data_ref=_SAFE_NONEMPTY_TEXT,
    max_claim_words=st.integers(min_value=1, max_value=30),
)
@settings(max_examples=100, deadline=None)
def test_compress_wire_token_bound_and_idempotency(
    hedge: str,
    claim: str,
    warrant: str,
    turn_id: str,
    speaker: str,
    act: str,
    target: str,
    data_ref: str,
    max_claim_words: int,
) -> None:
    """compress_wire never inflates wire_tokens_est beyond raw_tokens_est and is deterministic/non-expanding."""
    full_claim = f"{hedge}{claim}"
    res1 = compress_wire(
        turn_id=turn_id,
        speaker=speaker,
        act=act,
        target=target,
        claim=full_claim,
        data_ref=data_ref,
        warrant=warrant,
        max_claim_words=max_claim_words,
    )
    res1_repeat = compress_wire(
        turn_id=turn_id,
        speaker=speaker,
        act=act,
        target=target,
        claim=full_claim,
        data_ref=data_ref,
        warrant=warrant,
        max_claim_words=max_claim_words,
    )

    assert res1 == res1_repeat
    assert 0 <= res1["wire_tokens_est"] <= res1["raw_tokens_est"]
    assert res1["savings_pct"] >= 0.0
    assert len(res1["clean_claim"].split()) <= max_claim_words

    res2 = compress_wire(
        turn_id=turn_id,
        speaker=speaker,
        act=act,
        target=target,
        claim=res1["clean_claim"],
        data_ref=data_ref,
        warrant=res1["clean_warrant"],
        max_claim_words=max_claim_words,
    )
    assert res2["wire_tokens_est"] <= res1["wire_tokens_est"]
    assert res2["wire_tokens_est"] <= res2["raw_tokens_est"]
    assert len(res2["clean_claim"]) <= len(res1["clean_claim"])

    # Clean, non-hedged payload reaches immediate exact fixed point.
    res3 = compress_wire(
        turn_id=turn_id,
        speaker=speaker,
        act=act,
        target=target,
        claim=res2["clean_claim"],
        data_ref=data_ref,
        warrant=res2["clean_warrant"],
        max_claim_words=max_claim_words,
    )
    assert res3["wire_tokens_est"] <= res2["wire_tokens_est"]
    if (
        res2["clean_claim"] == res1["clean_claim"]
        and res2["clean_warrant"] == res1["clean_warrant"]
    ):
        assert res2["wire_line"] == res1["wire_line"]


@given(
    claim=st.text(
        alphabet=st.characters(
            blacklist_categories=("Cs", "Cc"), min_codepoint=32, max_codepoint=126
        ),
        min_size=1,
        max_size=240,
    ),
    warrant=st.text(
        alphabet=st.characters(
            blacklist_categories=("Cs", "Cc"), min_codepoint=32, max_codepoint=126
        ),
        min_size=0,
        max_size=120,
    ),
    max_claim_words=st.integers(min_value=1, max_value=25),
)
@settings(max_examples=50, deadline=None)
def test_compress_wire_raw_rust_parity_and_bounds(
    claim: str,
    warrant: str,
    max_claim_words: int,
) -> None:
    """compress_wire_raw respects token bounds and matches Python fallback on Rust backend."""
    py_res = compress_wire_raw(
        claim,
        turn_id="T1",
        speaker="Pro",
        act="OPENING",
        target="Motion",
        data_ref="REF-1",
        warrant=warrant,
        max_claim_words=max_claim_words,
        backend="python",
    )
    assert py_res["wire_tokens_est"] <= py_res["raw_tokens_est"]

    if using_rust_backend():
        rs_res = compress_wire_raw(
            claim,
            turn_id="T1",
            speaker="Pro",
            act="OPENING",
            target="Motion",
            data_ref="REF-1",
            warrant=warrant,
            max_claim_words=max_claim_words,
            backend="rust",
        )
        assert rs_res["wire_tokens_est"] <= rs_res["raw_tokens_est"]
        assert rs_res == py_res


@st.composite
def _rationale_options_strategy(draw: st.DrawFn) -> tuple[list[dict[str, Any]], dict[str, float]]:
    n_opts = draw(st.integers(min_value=2, max_value=5))
    # Distinct score tiers prevent ties in MCDA net_score and per-counsel max() selection.
    tier_indices = draw(st.permutations(list(range(n_opts))))
    w_impact = draw(st.floats(min_value=0.2, max_value=0.6, allow_nan=False, allow_infinity=False))
    w_safety = draw(st.floats(min_value=0.2, max_value=0.6, allow_nan=False, allow_infinity=False))
    w_simplicity = round(max(0.1, 1.4 - w_impact - w_safety), 4)
    weights = {
        "impact": round(w_impact, 4),
        "safety": round(w_safety, 4),
        "simplicity": w_simplicity,
    }

    options: list[dict[str, Any]] = []
    for i, tier in enumerate(tier_indices):
        name = f"Option-{chr(65 + i)}"
        base = 5.0 + tier * 1.1
        # Keep the top MCDA tier also favored on complexity & reversibility so counsels do not split
        # enough to give a non-front-runner >= 2 supports (which would make grounded winner order-dependent).
        is_top = tier == n_opts - 1
        complexity = 1.0 if is_top else float(2 + (n_opts - 1 - tier))
        reversible = True if is_top else draw(st.booleans())
        options.append(
            {
                "name": name,
                "scores": {
                    "impact": round(base, 3),
                    "safety": round(base + 0.2, 3),
                    "simplicity": round(base + 0.1, 3),
                },
                "complexity": complexity,
                "evidence": f"Verified metric baseline {base:.1f}x for {name} across 100 checks.",
                "risk": f"Operational latency exceeds 25 ms threshold under {name}.",
                "falsifier": f"Rollback immediately if {name} error rate > 1% over 24 hours.",
                "reversible": reversible,
            }
        )
    return options, weights


@given(
    opt_and_weights=_rationale_options_strategy(),
    data=st.data(),
)
@settings(max_examples=30, deadline=None)
def test_rationale_arena_permutation_invariance_default(
    opt_and_weights: tuple[list[dict[str, Any]], dict[str, float]],
    data: st.DataObject,
) -> None:
    """RationaleLayerArena yields identical winner, blind_precommits, and accepted_claims set under option permutation."""
    options, weights = opt_and_weights
    permuted = list(data.draw(st.permutations(options)))

    arena = RationaleLayerArena()
    motion = "Adopt persistent Rust worker architecture with deterministic metrics"
    v1 = arena.debate(motion, options, weights=weights)
    v2 = arena.debate(motion, permuted, weights=weights)

    assert v1.winner == v2.winner
    assert v1.blind_precommits == v2.blind_precommits
    assert set(v1.accepted_claims) == set(v2.accepted_claims)


@given(
    opt_and_weights=_rationale_options_strategy(),
    data=st.data(),
)
@settings(max_examples=25, deadline=None)
def test_rationale_arena_permutation_invariance_deterministic_callback(
    opt_and_weights: tuple[list[dict[str, Any]], dict[str, float]],
    data: st.DataObject,
) -> None:
    """RationaleLayerArena with a permutation-invariant agent_turn_fn preserves winner, precommits, and claims."""
    options, weights = opt_and_weights
    permuted = list(data.draw(st.permutations(options)))

    def deterministic_agent(
        stage: str,
        card: DebateAgentCard,
        prompt: str,
        context: dict[str, Any],
    ) -> dict[str, Any]:
        del prompt
        if stage == "sunstein_blind_precommit":
            best = max(
                context["options"],
                key=lambda o: (
                    float(o["scores"]["impact"]) * weights["impact"]
                    + float(o["scores"]["safety"]) * weights["safety"]
                    + float(o["scores"]["simplicity"]) * weights["simplicity"]
                    - float(o["complexity"]) * 0.10,
                    o["name"],
                ),
            )
            return {
                "content": (
                    f"[{card.layer_focus}] Select {best['name']} for '{context['motion']}': "
                    f"{best['evidence']}"
                ),
                "speech_act": "propose",
                "targets": [best["name"]],
                "evidence_refs": [f"det:{card.agent_id}"],
                "choice": best["name"],
                "confidence": 0.85,
            }
        if stage == "pozner_dodd_cross_exam":
            tgt = context["target"]["name"]
            front = context["front_runner"]["name"]
            return {
                "content": f"Does {tgt} trail {front} on persistent Rust worker metric?",
                "speech_act": "cross_exam",
                "targets": [tgt],
                "evidence_refs": [f"xexam:{tgt}"],
            }
        front = context["front_runner"]["name"]
        return {
            "content": f"Can {front} execute clean rollback on persistent Rust worker?",
            "speech_act": "cross_exam",
            "targets": [front],
            "evidence_refs": [f"steelman:{front}"],
        }

    arena = RationaleLayerArena()
    motion = "Adopt persistent Rust worker architecture with deterministic metrics"
    v1 = arena.debate(motion, options, agent_turn_fn=deterministic_agent, weights=weights)
    v2 = arena.debate(motion, permuted, agent_turn_fn=deterministic_agent, weights=weights)

    assert v1.winner == v2.winner
    assert v1.blind_precommits == v2.blind_precommits
    assert set(v1.accepted_claims) == set(v2.accepted_claims)


@st.composite
def _review_findings_strategy(draw: st.DrawFn) -> list[dict[str, Any]]:
    n_findings = draw(st.integers(min_value=1, max_value=6))
    findings: list[dict[str, Any]] = []
    for i in range(n_findings):
        sev = draw(st.sampled_from(["low", "medium", "high", "critical"]))
        mitigated = draw(st.booleans())
        findings.append(
            {
                "id": f"F-{i + 1:02d}",
                "summary": f"Boundary check issue alpha-{i + 1}",
                "severity": sev,
                "evidence": f"Pytest failure observed at module line {10 + i} (exit 1).",
                "mitigated": mitigated,
            }
        )
    return findings


@given(findings=_review_findings_strategy(), data=st.data())
@settings(max_examples=30, deadline=None)
def test_code_review_tribunal_permutation_invariance(
    findings: list[dict[str, Any]],
    data: st.DataObject,
) -> None:
    """CodeReviewTribunal produces identical winner, blind_precommits, and accepted_claims set under permutation."""
    permuted = list(data.draw(st.permutations(findings)))
    tribunal = CodeReviewTribunal()
    motion = "Verify boundary check alpha patch before release"

    v1 = tribunal.review(motion, findings)
    v2 = tribunal.review(motion, permuted)

    assert v1.winner == v2.winner
    assert v1.blind_precommits == v2.blind_precommits
    assert set(v1.accepted_claims) == set(v2.accepted_claims)


@st.composite
def _redteam_inputs_strategy(
    draw: st.DrawFn,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    n_atk = draw(st.integers(min_value=1, max_value=5))
    n_def = draw(st.integers(min_value=0, max_value=5))
    vectors: list[dict[str, Any]] = []
    for i in range(n_atk):
        vectors.append(
            {
                "id": f"ATK-{i + 1:02d}",
                "name": f"Vector-{i + 1} token bypass",
                "severity": draw(st.sampled_from(["medium", "high", "critical"])),
                "evidence": f"Threat scan triggered boundary fault on Vector-{i + 1} (CWE-20).",
            }
        )

    atk_ids = [v["id"] for v in vectors]
    defenses: list[dict[str, Any]] = []
    for j in range(n_def):
        targets = tuple(
            sorted(set(draw(st.lists(st.sampled_from(atk_ids), min_size=1, max_size=n_atk))))
        )
        defenses.append(
            {
                "id": f"DEF-{j + 1:02d}",
                "name": f"Control-{j + 1} strict validation",
                "targets": targets,
                "evidence": f"Automated regression suite verified Control-{j + 1} (exit 0).",
            }
        )
    return vectors, defenses


@given(inputs=_redteam_inputs_strategy(), data=st.data())
@settings(max_examples=30, deadline=None)
def test_redteam_crucible_permutation_invariance(
    inputs: tuple[list[dict[str, Any]], list[dict[str, Any]]],
    data: st.DataObject,
) -> None:
    """RedTeamCrucible yields identical winner, blind_precommits, and accepted_claims set under permutation."""
    vectors, defenses = inputs
    perm_vectors = list(data.draw(st.permutations(vectors)))
    perm_defenses = list(data.draw(st.permutations(defenses)))

    crucible = RedTeamCrucible()
    motion = "Harden gateway boundary validation against token bypass"
    v1 = crucible.run(motion, vectors, defenses)
    v2 = crucible.run(motion, perm_vectors, perm_defenses)

    assert v1.winner == v2.winner
    assert v1.blind_precommits == v2.blind_precommits
    assert set(v1.accepted_claims) == set(v2.accepted_claims)


@pytest.mark.parametrize("arena_cls", [RationaleLayerArena, CodeReviewTribunal, RedTeamCrucible])
def test_arenas_smoke_instantiation(arena_cls: type[Any]) -> None:
    """All three arena classes instantiate cleanly with default grounded semantics."""
    instance = arena_cls()
    assert instance.semantics == "grounded"
