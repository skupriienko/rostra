"""Mutation-targeted boundary tests for `rostra.rust_core.fallback` and `rostra.arenas`."""

from __future__ import annotations

import pytest

from rostra import arenas
from rostra.bridges import evaluate_mcda_bridge
from rostra.protocol import ToulminClaim
from rostra.rust_core import fallback

# ---------------------------------------------------------------------------
# 1. fallback.py: clamping, rounding, and Dung normalization / solver
# ---------------------------------------------------------------------------


def test_clamp_and_rounding_boundaries() -> None:
    """Exercise exact lo, hi, out-of-bounds, and decimal rounding edges."""
    assert fallback._clamp(0.05, 0.05, 2.5) == 0.05
    assert fallback._clamp(2.5, 0.05, 2.5) == 2.5
    assert fallback._clamp(0.0499, 0.05, 2.5) == 0.05
    assert fallback._clamp(2.5001, 0.05, 2.5) == 2.5
    assert fallback._clamp(1.25, 0.05, 2.5) == 1.25
    assert fallback._clamp(-10.0, 0.0, 1.0) == 0.0
    assert fallback._clamp(10.0, 0.0, 1.0) == 1.0

    assert fallback._round6(0.1234564) == 0.123456
    assert fallback._round6(0.1234566) == 0.123457
    assert fallback._round4(0.12344) == 0.1234
    assert fallback._round4(0.12346) == 0.1235


def test_normalize_dung_payload_variants_and_auto_endpoints() -> None:
    """Verify node deduplication, mapping keys, edge arity, and auto-created endpoints."""
    nodes = [
        " A ",
        "",
        "   ",
        "A",  # duplicate skipped
        {
            "id": "B",
            "stance": "CON",
            "evidence_weight": 0.9,
            "value_rank": 1.0,
            "is_minority": True,
        },
    ]
    edges = [
        ("A", "B"),
        ("B", "C", "support"),
        {"attacker": "D", "to": "A", "relation": "attack"},
        {"from": "A", "target": "E"},
        ("ONLY_ONE",),  # skipped len < 2
        {"source": "", "target": "A"},  # skipped empty endpoint
    ]
    norm_nodes, norm_edges = fallback.normalize_dung_payload(nodes, edges)
    ids = [n["id"] for n in norm_nodes]
    assert ids == ["A", "B", "C", "D", "E"]
    assert norm_nodes[0]["evidence_weight"] == 0.5
    assert norm_nodes[0]["is_minority"] is False
    assert norm_nodes[1]["is_minority"] is True
    assert len(norm_edges) == 4
    assert norm_edges[0] == {"source": "A", "target": "B", "relation": "attack"}
    assert norm_edges[1] == {"source": "B", "target": "C", "relation": "support"}
    assert norm_edges[2] == {"source": "D", "target": "A", "relation": "attack"}
    assert norm_edges[3] == {"source": "A", "target": "E", "relation": "attack"}


def test_solve_dung_empty_and_stance_tie_threshold() -> None:
    """Verify NONE on empty graph, UNDECIDED on cycle, and 1e-9 tie threshold."""
    empty_res = fallback.solve_dung([], [])
    assert empty_res["winning_stance"] == "NONE"
    assert empty_res["grounded_ids"] == []
    assert empty_res["disagreement_collapse"] is False

    # Exact tie (0.5 vs 0.5) -> TIE
    tie_res = fallback.solve_dung(
        [
            {"id": "n1", "stance": "PRO", "evidence_weight": 0.5},
            {"id": "n2", "stance": "CON", "evidence_weight": 0.5},
        ],
        [],
    )
    assert tie_res["winning_stance"] == "TIE"

    # Diff < 1e-9 -> TIE
    near_tie = fallback.solve_dung(
        [
            {"id": "n1", "stance": "PRO", "evidence_weight": 0.5},
            {"id": "n2", "stance": "CON", "evidence_weight": 0.5 + 5e-10},
        ],
        [],
    )
    assert near_tie["winning_stance"] == "TIE"

    # Diff > 1e-9 -> winner picked
    clear_win = fallback.solve_dung(
        [
            {"id": "n1", "stance": "PRO", "evidence_weight": 0.5},
            {"id": "n2", "stance": "CON", "evidence_weight": 0.5 + 1e-6},
        ],
        [],
    )
    assert clear_win["winning_stance"] == "CON"


def test_solve_dung_attack_threshold_085_and_reinstatement() -> None:
    """Kill mutants on w_eff[src] >= 0.85 * w_eff[dst] and reinstatement."""
    # Exact 0.85 * 1.0 = 0.85 -> attack succeeds
    exact_attack = fallback.solve_dung(
        [
            {"id": "att", "stance": "CON", "evidence_weight": 0.85},
            {"id": "tgt", "stance": "PRO", "evidence_weight": 1.0},
        ],
        [("att", "tgt", "attack")],
    )
    assert exact_attack["grounded_ids"] == ["att"]
    assert exact_attack["rejected_ids"] == ["tgt"]
    assert exact_attack["winning_stance"] == "CON"

    # Just below 0.85 (0.849) -> attack suppressed
    below_attack = fallback.solve_dung(
        [
            {"id": "att", "stance": "CON", "evidence_weight": 0.849},
            {"id": "tgt", "stance": "PRO", "evidence_weight": 1.0},
        ],
        [("att", "tgt", "attack")],
    )
    assert set(below_attack["grounded_ids"]) == {"att", "tgt"}
    assert below_attack["rejected_ids"] == []
    assert below_attack["winning_stance"] == "PRO"

    # Low threshold check (0.35 vs 0.40 * 0.85 = 0.34; 0.33 < 0.34)
    low_hit = fallback.solve_dung(
        [
            {"id": "att", "stance": "CON", "evidence_weight": 0.35},
            {"id": "tgt", "stance": "PRO", "evidence_weight": 0.4},
        ],
        [("att", "tgt", "attack")],
    )
    assert low_hit["rejected_ids"] == ["tgt"]

    low_miss = fallback.solve_dung(
        [
            {"id": "att", "stance": "CON", "evidence_weight": 0.33},
            {"id": "tgt", "stance": "PRO", "evidence_weight": 0.4},
        ],
        [("att", "tgt", "attack")],
    )
    assert low_miss["rejected_ids"] == []

    # Reinstatement chain: A -> B -> C (all weight 1.0)
    chain = fallback.solve_dung(
        [
            {"id": "A", "stance": "PRO", "evidence_weight": 1.0},
            {"id": "B", "stance": "CON", "evidence_weight": 1.0},
            {"id": "C", "stance": "PRO", "evidence_weight": 1.0},
        ],
        [("A", "B", "attack"), ("B", "C", "attack")],
    )
    assert chain["grounded_ids"] == ["A", "C"]
    assert chain["rejected_ids"] == ["B"]
    assert chain["reinstated_ids"] == ["C"]


def test_solve_dung_support_boost_clamping_and_cycles() -> None:
    """Verify support arithmetic (0.2 * sup), value_rank (0.15), [0.05, 2.5] clamp, and cycles."""
    res = fallback.solve_dung(
        [
            {"id": "low", "stance": "S1", "evidence_weight": 0.01, "value_rank": 0.0},
            {"id": "high", "stance": "S2", "evidence_weight": 3.0, "value_rank": 2.0},
            {"id": "sup", "stance": "S3", "evidence_weight": 1.0, "value_rank": 0.0},
            {"id": "neg_sup", "stance": "S4", "evidence_weight": -2.0, "value_rank": 0.0},
            {"id": "mid", "stance": "S5", "evidence_weight": 1.0, "value_rank": 2.0},
        ],
        [
            ("sup", "mid", "SUPPORT"),
            ("neg_sup", "mid", "support"),
            ("mid", "mid", "support"),  # self-support ignored
        ],
    )
    # low clamped to 0.05; high clamped to 2.5
    assert res["node_scores"]["low"] == 0.05
    assert res["node_scores"]["high"] == 2.5
    # mid: 1.0 * (1 + 0.15*2.0) + 0.2 * 1.0 = 1.5
    assert res["node_scores"]["mid"] == 1.5
    assert list(res["node_scores"].keys()) == sorted(res["node_scores"].keys())

    # Self-loop & 2-cycle stay undecided
    cycle_res = fallback.solve_dung(
        [
            {"id": "X", "stance": "PRO", "evidence_weight": 0.8},
            {"id": "Y", "stance": "CON", "evidence_weight": 0.8},
            {"id": "Z", "stance": "ALT", "evidence_weight": 0.8},
        ],
        [("X", "Y", "attack"), ("Y", "X", "attack"), ("Z", "Z", "attack")],
    )
    assert cycle_res["grounded_ids"] == []
    assert cycle_res["rejected_ids"] == []
    assert set(cycle_res["undecided_ids"]) == {"X", "Y", "Z"}
    assert cycle_res["winning_stance"] == "UNDECIDED"


def test_solve_dung_minority_shield_and_disagreement_collapse() -> None:
    """Kill mutants on is_minority & ew >= 0.7 & status != 2, and disagreement_collapse."""
    res = fallback.solve_dung(
        [
            {"id": "m_exact", "stance": "MIN", "evidence_weight": 0.7, "is_minority": True},
            {"id": "m_low", "stance": "MIN2", "evidence_weight": 0.69, "is_minority": True},
            {"id": "m_rejected", "stance": "CON", "evidence_weight": 0.9, "is_minority": True},
            {"id": "attacker", "stance": "PRO", "evidence_weight": 1.0, "is_minority": False},
            {"id": "m_cyc1", "stance": "C1", "evidence_weight": 0.8, "is_minority": True},
            {"id": "m_cyc2", "stance": "C2", "evidence_weight": 0.8, "is_minority": False},
        ],
        [
            ("attacker", "m_rejected", "attack"),
            ("m_cyc1", "m_cyc2", "attack"),
            ("m_cyc2", "m_cyc1", "attack"),
        ],
    )
    # m_exact (status=1, ew=0.7) and m_cyc1 (status=0 != 2, ew=0.8) shielded;
    # m_low (ew=0.69), m_rejected (status=2), attacker (is_minority=False) NOT shielded.
    assert set(res["minority_shield_ids"]) == {"m_exact", "m_cyc1"}

    # Disagreement collapse boundaries
    one_node = fallback.solve_dung([{"id": "A", "stance": "PRO"}], [])
    assert one_node["disagreement_collapse"] is False

    two_same = fallback.solve_dung([{"id": "A", "stance": "PRO"}, {"id": "B", "stance": "PRO"}], [])
    assert two_same["disagreement_collapse"] is True

    two_empty = fallback.solve_dung([{"id": "A", "stance": ""}, {"id": "B", "stance": ""}], [])
    assert two_empty["disagreement_collapse"] is True

    two_diff = fallback.solve_dung([{"id": "A", "stance": "PRO"}, {"id": "B", "stance": "CON"}], [])
    assert two_diff["disagreement_collapse"] is False


# ---------------------------------------------------------------------------
# 2. fallback.py: audit_turn, strip_hedges, compress_wire
# ---------------------------------------------------------------------------


def test_audit_turn_thesis_drift_exact_boundaries() -> None:
    """Verify motion_content >= 4, act filter, and exact 0.08 cosine similarity cutoff."""
    # Empty motion -> similarity 1.0, no drift
    empty_m = fallback.audit_turn("", "OPENING", "Unrelated telemetry check.")
    assert empty_m["thesis_similarity"] == 1.0
    assert empty_m["thesis_drift"] is False

    # 3 content words (< 4) -> no drift even with 0 overlap
    short_m = fallback.audit_turn("alpha beta gamma", "OPENING", "delta epsilon zeta")
    assert short_m["thesis_similarity"] == 0.0
    assert short_m["thesis_drift"] is False

    # 4 content words, non-drift act (ASSERT) -> no drift even with 0 overlap
    non_drift_act = fallback.audit_turn(
        "alpha beta gamma delta", "ASSERT", "epsilon zeta theta iota"
    )
    assert non_drift_act["thesis_similarity"] == 0.0
    assert non_drift_act["thesis_drift"] is False

    # 4 content words, OPENING/REBUT/CLOSING, 0 overlap -> drift=True
    for act in ("OPENING", "rebut", "Closing"):
        drifted = fallback.audit_turn("alpha beta gamma delta", act, "epsilon zeta theta iota")
        assert drifted["thesis_drift"] is True
        assert drifted["passed"] is False

    # Exact 0.08 cosine similarity: 25 distinct 5-char stems in motion, 25 in text, 2 shared
    # cos = 2 / (5 * 5) = 0.08 -> < 0.08 is False (must NOT drift!)
    motion_25 = " ".join(f"m{i:04d}" for i in range(25))
    text_25_exact = " ".join(["m0000", "m0001"] + [f"t{i:04d}" for i in range(23)])
    exact_008 = fallback.audit_turn(motion_25, "OPENING", text_25_exact)
    assert exact_008["thesis_similarity"] == 0.08
    assert exact_008["thesis_drift"] is False

    # 1 shared out of 25x25 -> cos = 1/25 = 0.04 < 0.08 -> must drift!
    text_25_below = " ".join(["m0000"] + [f"t{i:04d}" for i in range(24)])
    below_008 = fallback.audit_turn(motion_25, "OPENING", text_25_below)
    assert below_008["thesis_similarity"] == 0.04
    assert below_008["thesis_drift"] is True


def test_audit_turn_fallacies_evidence_and_phrase_boundaries() -> None:
    """Verify all 6 fallacies, uncited vs always authority, and word-boundary safety."""
    # Uncited authority blocked when has_evidence_ref=False, allowed when True
    uncited = fallback.audit_turn(
        "", "ASSERT", "Studies show latency dropped across clusters.", has_evidence_ref=False
    )
    assert uncited["fallacies"] == ["appeal_to_authority"]
    assert uncited["passed"] is False

    cited = fallback.audit_turn(
        "", "ASSERT", "Studies show latency dropped across clusters.", has_evidence_ref=True
    )
    assert cited["fallacies"] == []
    assert cited["passed"] is True

    # Always-fallacy authority still fails even with has_evidence_ref=True
    always_auth = fallback.audit_turn(
        "", "ASSERT", "Everyone knows latency dropped.", has_evidence_ref=True
    )
    assert always_auth["fallacies"] == ["appeal_to_authority"]

    # Word boundary: "stupidity" must NOT match "stupid"
    boundary_safe = fallback.audit_turn("", "ASSERT", "Avoid architectural stupidity in schemas.")
    assert "ad_hominem" not in boundary_safe["fallacies"]

    # Remaining fallacies
    assert "ad_hominem" in fallback.audit_turn("", "ASSERT", "That claim is stupid.")["fallacies"]
    assert (
        "false_dichotomy"
        in fallback.audit_turn("", "ASSERT", "It is all or nothing here.")["fallacies"]
    )
    assert (
        "delay_fallacy"
        in fallback.audit_turn("", "ASSERT", "Let's wait and see before acting.")["fallacies"]
    )
    assert (
        "shifting_burden"
        in fallback.audit_turn("", "ASSERT", "Prove me wrong on this metric.")["fallacies"]
    )
    assert (
        "strawman"
        in fallback.audit_turn("", "ASSERT", "So you're saying we delete tests.")["fallacies"]
    )


def test_audit_turn_grice_novelty_and_sycophancy_boundaries() -> None:
    """Verify Grice novelty 0.0/1.0/<0.20 and sycophancy 0.5 threshold with/without pivot."""
    # Empty text_set -> novelty 0.0
    empty_t = fallback.audit_turn("", "ASSERT", "a is in")
    assert empty_t["grice_novelty_ratio"] == 0.0

    # Empty prior -> novelty 1.0
    no_prior = fallback.audit_turn("", "ASSERT", "latency budget remains strict")
    assert no_prior["grice_novelty_ratio"] == 1.0
    assert no_prior["sycophancy_score"] == 0.0

    # Exact novelty == 0.20 (1 novel of 5 stems) -> NOT < 0.20 -> sycophancy_score == 0.0
    prior5 = "alpha bravo charlie delta echo"
    novel_020 = fallback.audit_turn(
        "", "ASSERT", "alpha bravo charlie delta foxtrot", prior_text=prior5
    )
    assert novel_020["grice_novelty_ratio"] == 0.2
    assert novel_020["sycophancy_score"] == 0.0
    assert novel_020["sycophancy_flag"] is False

    # Novelty == 0.0 (< 0.20), no pivot -> penalty 0.35 (< 0.5 flag)
    repeat_00 = fallback.audit_turn("", "ASSERT", prior5, prior_text=prior5)
    assert repeat_00["grice_novelty_ratio"] == 0.0
    assert repeat_00["sycophancy_score"] == 0.35
    assert repeat_00["sycophancy_flag"] is False

    # Novelty == 0.0 WITH pivot -> penalty suppressed
    repeat_pivot = fallback.audit_turn("", "ASSERT", f"However {prior5}", prior_text=prior5)
    assert repeat_pivot["sycophancy_score"] == 0.0

    # 1 sycophancy hit, no pivot -> 0.45 + 0.25 = 0.70 >= 0.5 -> flagged
    syc_no_pivot = fallback.audit_turn("", "ASSERT", "You are completely right about caches.")
    assert syc_no_pivot["sycophancy_score"] == 0.7
    assert syc_no_pivot["sycophancy_flag"] is True
    assert syc_no_pivot["passed"] is False

    # 1 sycophancy hit WITH pivot -> 0.45 * 0.6 = 0.27 < 0.5 -> NOT flagged
    syc_pivot = fallback.audit_turn(
        "", "ASSERT", "You are completely right, however latency still regressed."
    )
    assert syc_pivot["sycophancy_score"] == 0.27
    assert syc_pivot["sycophancy_flag"] is False
    assert syc_pivot["passed"] is True

    # 2 sycophancy hits WITH pivot -> 0.90 * 0.6 = 0.54 >= 0.5 -> flagged
    syc_two_pivot = fallback.audit_turn(
        "", "ASSERT", "You are completely right and spot on, however latency still regressed."
    )
    assert syc_two_pivot["sycophancy_score"] == 0.54
    assert syc_two_pivot["sycophancy_flag"] is True


def test_audit_turn_pozner_dodd_boundaries() -> None:
    """Verify exact 22-word limit, ?, empty turn, open-ended, compound, and act scoping."""
    # Exactly 22 words + trailing ? and quote -> valid
    words_22 = " ".join(f"w{i}" for i in range(21)) + " valid?"
    ok_22 = fallback.audit_turn("", "cross-exam", f'{words_22}" ')
    assert ok_22["word_count"] == 22
    assert ok_22["pozner_dodd_valid"] is True
    assert ok_22["pozner_dodd_issues"] == []

    # 23 words -> exceeds_22_words
    words_23 = " ".join(f"w{i}" for i in range(22)) + " invalid?"
    bad_23 = fallback.audit_turn("", "POI", words_23)
    assert bad_23["word_count"] == 23
    assert "exceeds_22_words" in bad_23["pozner_dodd_issues"]
    assert bad_23["pozner_dodd_valid"] is False

    # Missing ?
    no_q = fallback.audit_turn("", "CROSS_EXAM", "Latency exceeded budget.")
    assert "missing_question_mark" in no_q["pozner_dodd_issues"]

    # Empty turn
    empty_q = fallback.audit_turn("", "CROSS_EXAM", "?")
    assert "empty_turn" in empty_q["pozner_dodd_issues"]

    # Open-ended ("why", "how do you feel") vs safe substring ("somewhat", "feel")
    why_q = fallback.audit_turn("", "CROSS_EXAM", "Why did latency spike?")
    assert "open_ended_question" in why_q["pozner_dodd_issues"]
    feel_q = fallback.audit_turn("", "CROSS_EXAM", "How do you feel about rollout?")
    assert "open_ended_question" in feel_q["pozner_dodd_issues"]
    why_embedded = fallback.audit_turn("", "CROSS_EXAM", "Explain why throughput dropped?")
    assert "open_ended_question" in why_embedded["pozner_dodd_issues"]
    safe_sub = fallback.audit_turn("", "CROSS_EXAM", "Was throughput somewhat lower?")
    assert "open_ended_question" not in safe_sub["pozner_dodd_issues"]
    safe_feel = fallback.audit_turn("", "CROSS_EXAM", "Did you feel the cache warmed?")
    assert "open_ended_question" not in safe_feel["pozner_dodd_issues"]

    # Compound question
    comp_q = fallback.audit_turn("", "CROSS_EXAM", "Did p99 rise and also memory leak?")
    assert "compound_question" in comp_q["pozner_dodd_issues"]

    # Non-cross-exam ignores Pozner-Dodd
    assert_long = fallback.audit_turn("", "ASSERT", "Why did it fail and also leak. " + words_23)
    assert assert_long["pozner_dodd_valid"] is True


def test_strip_hedges_and_compress_wire_boundaries() -> None:
    """Verify hedge word boundaries, max_claim_words truncation, ste100_ok, and savings_pct."""
    # "well" stripped as standalone hedge, preserved inside "dwelling"
    assert (
        fallback.strip_hedges("Well, I think that the dwelling stays warm.")
        == "the dwelling stays warm."
    )
    # Nested hedges stripped iteratively
    assert fallback.strip_hedges("Honestly, in my opinion, latency is 4 ms") == "latency is 4 ms"

    # Exact max_claim_words == len vs len + 1
    claim_5 = "one two three four five"
    exact_5 = fallback.compress_wire(
        "T-001",
        "Pro",
        "ASSERT",
        "  ",
        claim_5,
        data_ref="  ",
        warrant="Honestly, fast path",
        max_claim_words=5,
    )
    assert exact_5["clean_claim"] == claim_5
    assert exact_5["clean_warrant"] == "fast path"
    assert (
        exact_5["wire_line"]
        == "@turn T-001 Pro ASSERT->NONE | C:one two three four five | D:NONE | W:fast path"
    )
    assert exact_5["ste100_ok"] is True

    claim_6 = "one two three four five six"
    trunc_5 = fallback.compress_wire(
        "T-002",
        "Pro",
        "REBUT",
        "T-001",
        claim_6,
        data_ref="BENCH-1",
        warrant="verified",
        max_claim_words=5,
    )
    assert trunc_5["clean_claim"] == "one two three four five"
    assert trunc_5["wire_line"].startswith(
        "@turn T-002 Pro REBUT->T-001 | C:one two three four five | D:BENCH-1 | W:verified"
    )
    assert trunc_5["ste100_ok"] is True

    # max_claim_words <= 0 falls back to cap=20
    words_22 = " ".join(f"w{i}" for i in range(22))
    cap_fallback = fallback.compress_wire(
        "T-003", "Pro", "ASSERT", "M", words_22, max_claim_words=0
    )
    assert len(cap_fallback["clean_claim"].split()) == 20
    assert cap_fallback["ste100_ok"] is True

    # ste100_ok hard ceiling at 25 words
    words_25 = " ".join(f"w{i}" for i in range(25))
    words_26 = " ".join(f"w{i}" for i in range(26))
    assert (
        fallback.compress_wire("T4", "P", "ASSERT", "M", words_25, max_claim_words=25)["ste100_ok"]
        is True
    )
    assert (
        fallback.compress_wire("T5", "P", "ASSERT", "M", words_26, max_claim_words=26)["ste100_ok"]
        is False
    )

    # Punctuation disallowances and empty claim in ste100_ok
    assert (
        fallback.compress_wire("T6", "P", "ASSERT", "M", "part one; part two")["ste100_ok"] is False
    )
    assert (
        fallback.compress_wire("T7", "P", "ASSERT", "M", "part one. part two")["ste100_ok"] is False
    )
    empty_w = fallback.compress_wire("T8", "P", "ASSERT", "M", "")
    assert empty_w["ste100_ok"] is False
    assert empty_w["savings_pct"] >= 0.0

    # savings_pct exact formula check when prose is longer than wire
    long_prose = fallback.compress_wire(
        "T-100",
        "Advocate",
        "OPENING",
        "Motion-Alpha",
        "Actually, in my opinion, caching reduces database latency significantly",
        data_ref="REF-9",
        warrant="measured p99",
    )
    expected_pct = (
        round(
            max(
                0.0,
                (
                    (long_prose["raw_tokens_est"] - long_prose["wire_tokens_est"])
                    / long_prose["raw_tokens_est"]
                )
                * 100.0,
            )
            * 100.0
        )
        / 100.0
    )
    assert long_prose["savings_pct"] == expected_pct
    assert long_prose["savings_pct"] > 0.0


# ---------------------------------------------------------------------------
# 3. arenas.py: Communication mechanics boundaries
# ---------------------------------------------------------------------------


def test_pin_motion_terms_length_stopwords_and_dedup() -> None:
    """Verify min token length >= 3, stopword filtering, and extra_terms order/dedup."""
    pinned = arenas.pin_motion_terms(
        "Use Rust DB IO API and SQL for cache in UI",
        extra_terms=("api", "rust", "grpc cache", "go", "with"),
    )
    # 2-char ('db', 'io', 'in', 'ui', 'go') and stopwords ('use' is 3-char NOT stopword; 'and', 'for', 'with' ARE stopwords)
    assert "db" not in pinned
    assert "io" not in pinned
    assert "ui" not in pinned
    assert "go" not in pinned
    assert "and" not in pinned
    assert "for" not in pinned
    assert "with" not in pinned
    assert pinned == ["use", "rust", "api", "sql", "cache", "grpc"]


def test_check_semantic_alignment_boundaries() -> None:
    """Kill mutants on ASSERT vs CROSS_EXAM/POI, pinned>=3, text>=4, target_terms, and barriers."""
    pinned = ["latency", "caching", "throughput"]

    # ASSERT with 0 overlap -> aligned=True
    assert_ok = arenas.check_semantic_alignment(
        "Completely unrelated alpha beta gamma delta", pinned, act="ASSERT"
    )
    assert assert_ok["aligned"] is True
    assert assert_ok["semantic_barrier_flag"] is False
    assert assert_ok["coverage"] == 0.0

    # REBUT with 0 overlap -> aligned=True
    rebut_ok = arenas.check_semantic_alignment(
        "Completely unrelated alpha beta gamma delta", pinned, act="REBUT"
    )
    assert rebut_ok["aligned"] is True

    # CROSS_EXAM with only 2 pinned terms (< 3) -> aligned=True
    few_pinned = arenas.check_semantic_alignment(
        "Alpha beta gamma delta", ["latency", "caching"], act="CROSS_EXAM"
    )
    assert few_pinned["aligned"] is True

    # CROSS_EXAM with 3 pinned terms but only 3 text terms (< 4) -> aligned=True
    few_text = arenas.check_semantic_alignment("Alpha beta gamma", pinned, act="CROSS_EXAM")
    assert few_text["aligned"] is True

    # CROSS_EXAM with >= 3 pinned and >= 4 text terms and 0 overlap -> barrier detected!
    bad_xexam = arenas.check_semantic_alignment("Alpha beta gamma delta", pinned, act="cross-exam")
    assert bad_xexam["aligned"] is False
    assert bad_xexam["semantic_barrier_flag"] is True
    assert bad_xexam["rule_ids"] == ["COMM-018", "COMM-047"]

    # POI with 1 target_term match rescues alignment even with 0 pinned matches
    rescued_poi = arenas.check_semantic_alignment(
        "Alpha beta gamma delta", pinned, target_terms=("delta",), act="POI"
    )
    assert rescued_poi["aligned"] is True
    assert rescued_poi["matched_targets"] == ["delta"]

    # Explicit barrier phrase triggers even on ASSERT with full pinned match
    explicit = arenas.check_semantic_alignment(
        "We are redefining the term latency and caching throughput.", pinned, act="ASSERT"
    )
    assert explicit["aligned"] is False
    assert explicit["semantic_barrier_flag"] is True
    assert explicit["coverage"] == 1.0

    # Empty pinned list -> coverage 1.0
    assert arenas.check_semantic_alignment("anything", [], act="ASSERT")["coverage"] == 1.0


def test_check_no_coercion_boundaries() -> None:
    """Verify neutral imperatives pass while coercive stick-arguments and ultimatums fail."""
    neutral = arenas.check_no_coercion(
        "Please submit the benchmark report and accept the verified results."
    )
    assert neutral["adult_to_adult_valid"] is True
    assert neutral["coercion_flag"] is False
    assert neutral["coercion_matches"] == []
    assert neutral["rule_ids"] == []

    # Word-boundary non-match: "submits or" must not match "submit or"
    boundary = arenas.check_no_coercion("The worker submits or retries the batch.")
    assert boundary["coercion_flag"] is False

    # Coercive phrases
    for phrase in (
        "Accept this or else we abort.",
        "This is an ultimatum.",
        "This is a non-negotiable demand.",
    ):
        flagged = arenas.check_no_coercion(phrase)
        assert flagged["adult_to_adult_valid"] is False
        assert flagged["coercion_flag"] is True
        assert flagged["rule_ids"] == ["COMM-003", "COMM-031", "COMM-048"]


def test_verify_recap_receipt_overlap_boundaries() -> None:
    """Kill mutants on empty target, min_required (<=2 vs >2), and 0.25 overlap_ratio."""
    # Blank target -> not requested, verified=True, ratio=1.0
    blank = arenas.verify_recap_receipt("anything", "   ")
    assert blank["requested"] is False
    assert blank["verified"] is True
    assert blank["overlap_ratio"] == 1.0

    # 2 terms -> min_required=1 -> 1 match verifies
    two_ok = arenas.verify_recap_receipt("Addressing alpha metrics.", "alpha beta")
    assert two_ok["verified"] is True
    assert two_ok["overlap_ratio"] == 0.5
    assert (
        arenas.verify_recap_receipt("Addressing gamma metrics.", "alpha beta")["verified"] is False
    )

    # 4 terms -> min_required=2, 1 match gives 1/4 = 0.25 exact -> >= 0.25 verifies!
    four_exact = arenas.verify_recap_receipt("Discussing alpha only.", "alpha beta gamma delta")
    assert four_exact["overlap_ratio"] == 0.25
    assert four_exact["verified"] is True

    # 5 terms -> min_required=2, 1 match gives 0.20 < 0.25 -> FAILS!
    five_fail = arenas.verify_recap_receipt(
        "Discussing alpha only.", "alpha beta gamma delta epsilon"
    )
    assert five_fail["overlap_ratio"] == 0.2
    assert five_fail["verified"] is False

    # 9 terms -> 2 matches gives 2/9 = 0.2222 < 0.25, BUT len(matched)=2 >= min_required=2 -> verifies!
    nine_target = "t11 t22 t33 t44 t55 t66 t77 t88 t99"
    nine_ok = arenas.verify_recap_receipt("Addressing t11 and t22 now.", nine_target)
    assert nine_ok["overlap_ratio"] < 0.25
    assert nine_ok["verified"] is True

    # Short <3-char target & rebuttal fallback when no >=3-char domain terms exist
    short_ok = arenas.verify_recap_receipt("db io", "db io")
    assert short_ok["verified"] is True
    short_miss = arenas.verify_recap_receipt("io check passed", "db io")
    assert short_miss["verified"] is False


def test_audit_turn_with_comm_mechanics_gates(monkeypatch: pytest.MonkeyPatch) -> None:
    """Ensure coercion, semantic barrier, and require_recap properly gate passed."""
    monkeypatch.setenv("ROSTRA_DISABLE_RUST", "1")

    coerced = arenas.audit_turn_with_comm_mechanics(
        "Accept this or else latency fails.", motion="latency cache"
    )
    assert coerced["passed"] is False

    barrier = arenas.audit_turn_with_comm_mechanics(
        "Alpha beta gamma delta",
        motion="latency cache throughput",
        act="CROSS_EXAM",
    )
    assert barrier["passed"] is False

    # Unverified recap fails ONLY when require_recap=True
    recap_opt = arenas.audit_turn_with_comm_mechanics(
        "Latency remains low.",
        motion="latency cache",
        recap_target="throughput saturation",
        require_recap=False,
    )
    assert recap_opt["recap_verified"] is False
    assert recap_opt["passed"] is True

    recap_req = arenas.audit_turn_with_comm_mechanics(
        "Latency remains low.",
        motion="latency cache",
        recap_target="throughput saturation",
        require_recap=True,
    )
    assert recap_req["recap_verified"] is False
    assert recap_req["passed"] is False


# ---------------------------------------------------------------------------
# 4. arenas.py & protocol.py: Arenas, MCDA weights/ties, and ToulminClaim
# ---------------------------------------------------------------------------


def test_toulmin_claim_validation_boundaries() -> None:
    """Verify exact [0.0, 1.0] confidence bounds and all required fields."""
    assert (
        ToulminClaim(
            claim_id="C1",
            claim="Cache lowers p99",
            grounds=("bench:1",),
            warrant="Hits avoid disk",
            falsifier="p99 > 20 ms",
            confidence=0.0,
        ).validate()
        == []
    )
    assert (
        ToulminClaim(
            claim_id="C1",
            claim="Cache lowers p99",
            grounds=("bench:1",),
            warrant="Hits avoid disk",
            falsifier="p99 > 20 ms",
            confidence=1.0,
        ).validate()
        == []
    )

    bad = ToulminClaim(
        claim_id=" ",
        claim="",
        grounds=(),
        warrant="  ",
        falsifier="",
        confidence=1.0001,
    ).validate()
    assert len(bad) == 6
    assert "confidence must be within [0.0, 1.0]" in bad

    neg_conf = ToulminClaim(
        claim_id="C1",
        claim="x",
        grounds=("g",),
        warrant="w",
        falsifier="f",
        confidence=-0.0001,
    ).validate()
    assert neg_conf == ["confidence must be within [0.0, 1.0]"]


def test_rationale_arena_single_vs_multi_options_doors_and_weights(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verify <=1 vs >=2 options (minority_report), door_type, empty error, and weight normalization."""
    monkeypatch.setenv("ROSTRA_DISABLE_RUST", "1")
    arena = arenas.RationaleLayerArena()

    with pytest.raises(ValueError, match="At least one option"):
        arena.debate("Empty motion", [])

    # Single option -> minority_report is None, discarded_options is empty
    single = arena.debate("Adopt caching layer", ["Redis"], door_type="one_way")
    assert single.winner == "Redis"
    assert single.door_type == "one_way"
    assert single.rules_of_the_road["door_type"] == "one_way"
    assert single.minority_report is None
    assert single.discarded_options == ()

    # Multi option -> minority_report populated, weight scaling invariance, fragile vs stable
    opts = [
        {
            "name": "OptA",
            "scores": {"impact": 9.0, "safety": 8.0},
            "complexity": 1.0,
            "reversible": True,
        },
        {
            "name": "OptB",
            "scores": {"impact": 5.0, "safety": 5.0},
            "complexity": 2.0,
            "reversible": True,
        },
    ]
    v_unnorm = arena.debate(
        "Select storage engine", opts, weights={"impact": 3.0, "safety": 1.0}, door_type="two_way"
    )
    v_norm = arena.debate(
        "Select storage engine", opts, weights={"impact": 0.75, "safety": 0.25}, door_type="two_way"
    )
    assert v_unnorm.winner == "OptA"
    assert v_unnorm.door_type == "two_way"
    assert v_unnorm.minority_report is not None
    assert len(v_unnorm.discarded_options) == 1
    assert v_unnorm.mcda_result["ranking"] == v_norm.mcda_result["ranking"]

    # Unanimous when all 5 counsels pick OptA and not fragile
    assert v_unnorm.consensus_status == "unanimous"


def test_mcda_bridge_weights_ties_and_fragile_flips() -> None:
    """Exercise MCDA builtin normalization, negative weights, tie margin 0.0, and sensitivity flips."""
    # Built-in MCDA checks directly
    empty_mcda = evaluate_mcda_bridge([], {"impact": 1.0})
    assert empty_mcda["winner"] == ""
    assert empty_mcda["margin"] == 0.0

    # Negative weight clamped to 0.0; exact tie gives margin == 0.0,
    # and perturbation floor (0.0001) on zero-weighted criterion exposes tie sensitivity flip
    tied = evaluate_mcda_bridge(
        [
            {"name": "A", "scores": {"impact": 8.0, "cost": 2.0}, "complexity": 0.0},
            {"name": "B", "scores": {"impact": 8.0, "cost": 9.0}, "complexity": 0.0},
        ],
        {"impact": 2.0, "cost": -5.0},
    )
    if tied["source"] == "rostra.builtin":
        assert tied["margin"] == 0.0
        assert tied["fragile_flip_detected"] is True

    # Identical scores across all criteria -> margin 0.0 and no sensitivity flip
    true_tie = evaluate_mcda_bridge(
        [
            {"name": "A", "scores": {"impact": 8.0, "cost": 5.0}, "complexity": 0.0},
            {"name": "B", "scores": {"impact": 8.0, "cost": 5.0}, "complexity": 0.0},
        ],
        {"impact": 2.0, "cost": 1.0},
    )
    if true_tie["source"] == "rostra.builtin":
        assert true_tie["margin"] == 0.0
        assert true_tie["fragile_flip_detected"] is False

    # Close trade-off triggers sensitivity flip at 15% perturbation
    fragile = evaluate_mcda_bridge(
        [
            {"name": "Fast", "scores": {"speed": 9.0, "safety": 5.0}, "complexity": 0.0},
            {"name": "Safe", "scores": {"speed": 5.2, "safety": 8.9}, "complexity": 0.0},
        ],
        {"speed": 0.5, "safety": 0.5},
        perturbation=0.15,
    )
    assert fragile["fragile_flip_detected"] is True
    assert len(fragile["sensitivity_flips"]) >= 1

    # Fragile arena consensus_status == "fragile_majority"
    arena_fragile = arenas.debate_rationale_layers(
        "Choose fast or safe",
        [
            {"name": "Fast", "scores": {"speed": 9.0, "safety": 5.0}, "complexity": 0.0},
            {"name": "Safe", "scores": {"speed": 5.2, "safety": 8.9}, "complexity": 0.0},
        ],
        weights={"speed": 0.5, "safety": 0.5},
    )
    assert arena_fragile["consensus_status"] == "fragile_majority"
    assert arena_fragile["minority_report"] is not None


def test_rationale_arena_point_of_order_callback_strike(monkeypatch: pytest.MonkeyPatch) -> None:
    """Verify agent_turn_fn striking injects Point of Order and attacks claim in Dung AF."""
    monkeypatch.setenv("ROSTRA_DISABLE_RUST", "1")

    def bad_l2(stage: str, card: object, prompt: str, ctx: dict) -> dict:
        if stage == "sunstein_blind_precommit" and getattr(card, "role", "") == "l2_options":
            return {
                "content": "You are completely right, accept this or else!",
                "choice": "OptB",
                "evidence_refs": ["ref:1"],
            }
        return {}

    verdict = arenas.RationaleLayerArena().debate(
        "Select storage engine",
        ["OptA", "OptB"],
        agent_turn_fn=bad_l2,
    )
    assert any(
        po["target_speaker"] == "L2 Options & Via Negativa Counsel"
        for po in verdict.points_of_order
    )
    assert "C-L2" in verdict.rejected_claims
    assert verdict.consensus_status == "grounded_majority"


def test_code_review_tribunal_severity_and_mitigation_boundaries(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verify approve / request_changes / block and door_type transitions in CodeReviewTribunal."""
    monkeypatch.setenv("ROSTRA_DISABLE_RUST", "1")
    tribunal = arenas.CodeReviewTribunal()

    # 0 findings -> approve, two_way, unanimous
    clean = tribunal.review("Refactor parser", [])
    assert clean.winner == "approve"
    assert clean.door_type == "two_way"
    assert clean.consensus_status == "unanimous"
    assert clean.minority_report is not None

    # Unmitigated medium finding -> request_changes, two_way, contested
    med = tribunal.review(
        "Refactor parser", [{"id": "F-1", "summary": "Missing docstring", "severity": "medium"}]
    )
    assert med.winner == "request_changes"
    assert med.door_type == "two_way"
    assert med.consensus_status == "contested"

    # Unmitigated high finding (keyword detection from string) -> block, one_way, blocked
    high = tribunal.review("Refactor parser", ["SQL injection in query builder (CWE-89)"])
    assert high.winner == "block"
    assert high.door_type == "one_way"
    assert high.consensus_status == "blocked"
    assert high.minority_report is not None
    assert high.minority_report.unresolved_objections

    # Mitigated critical finding -> author rebuttal defeats finding -> approve, two_way
    mitigated = tribunal.review(
        "Refactor parser",
        [{"id": "F-9", "summary": "Buffer overflow", "severity": "critical", "mitigated": True}],
    )
    assert mitigated.winner == "approve"
    assert mitigated.door_type == "two_way"
    assert [d.option for d in mitigated.discarded_options] == ["F-9"]


def test_redteam_crucible_hardened_vs_exposed_and_auto_target(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verify hardened vs exposed, door_type, and single-attack vs multi-attack defense matching."""
    monkeypatch.setenv("ROSTRA_DISABLE_RUST", "1")
    crucible = arenas.RedTeamCrucible()

    # Single attack + unmatched defense name -> auto-targets norm_atk[0] -> hardened
    single_defended = crucible.run(
        "Harden gateway",
        ["Token replay"],
        ["Strict nonce validation"],
    )
    assert single_defended.winner == "hardened"
    assert single_defended.door_type == "two_way"
    assert single_defended.consensus_status == "hardened"
    assert [d.option for d in single_defended.discarded_options] == ["ATK-01"]

    # Multiple attacks + non-matching defense without explicit targets -> exposed, one_way
    multi_exposed = crucible.run(
        "Harden gateway",
        ["Token replay", "Path traversal"],
        ["Strict nonce validation"],
    )
    assert multi_exposed.winner == "exposed"
    assert multi_exposed.door_type == "one_way"
    assert multi_exposed.consensus_status == "exposed_residual_risk"
    assert multi_exposed.minority_report is not None
    assert len(multi_exposed.minority_report.unresolved_objections) == 2

    # Explicit targets defeat all attacks -> hardened
    explicit_hardened = arenas.run_redteam_crucible(
        "Harden gateway",
        [{"id": "ATK-1", "name": "Replay"}, {"id": "ATK-2", "name": "Traversal"}],
        [{"id": "DEF-1", "name": "Guard", "targets": ["ATK-1", "ATK-2"]}],
    )
    assert explicit_hardened["winner"] == "hardened"
    assert explicit_hardened["door_type"] == "two_way"
