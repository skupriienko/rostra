"""Comprehensive unit tests for Rostra catalog, Rust/Python parity, and comm mechanics."""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

import rostra
from rostra.arenas import (
    audit_turn_with_comm_mechanics,
    check_no_coercion,
    check_semantic_alignment,
    pin_motion_terms,
    verify_recap_receipt,
)
from rostra.catalog_data import (
    ACADEMIC_AND_SCIENTIFIC_DISPUTE,
    CLASSICAL_AND_ANGLO_RHETORIC,
    COMMUNICATION_SCIENCE_AXIOMS,
    LOGICAL_ERISTIC_DEFENSE,
    MODERN_SUBAGENT_PROTOCOLS,
    PARLIAMENTARY_PROCEDURE,
    SOCIAL_COMMUNICATIONS_ANTI_GROUPTHINK,
    TRIAL_ADVOCACY_ADVERSARIAL,
)
from rostra.rules_catalog import (
    ARENAS,
    DISPUTE_RULES,
    KINDS,
    RULES_BY_ID,
    TRADITIONS,
    catalog_summary,
    get_arena_playbook,
    get_rule,
    list_rules,
    recommend_counter_moves,
    search_rules,
)
from rostra.rust_core import (
    audit_turn_raw,
    compress_wire_raw,
    solve_dung_raw,
    using_rust_backend,
)
from rostra.rust_core.worker import find_worker_binary

EXPECTED_TRADITIONS: tuple[str, ...] = (
    PARLIAMENTARY_PROCEDURE,
    TRIAL_ADVOCACY_ADVERSARIAL,
    LOGICAL_ERISTIC_DEFENSE,
    CLASSICAL_AND_ANGLO_RHETORIC,
    ACADEMIC_AND_SCIENTIFIC_DISPUTE,
    SOCIAL_COMMUNICATIONS_ANTI_GROUPTHINK,
    MODERN_SUBAGENT_PROTOCOLS,
    COMMUNICATION_SCIENCE_AXIOMS,
)


# ---------------------------------------------------------------------------
# 1. 164-rule catalog integrity
# ---------------------------------------------------------------------------


def test_catalog_count_and_unique_ids() -> None:
    """Catalog holds exactly 164 rules with unique IDs and matching index."""
    assert len(DISPUTE_RULES) == 164
    assert len(RULES_BY_ID) == 164
    rule_ids = [rule.rule_id for rule in DISPUTE_RULES]
    assert len(set(rule_ids)) == 164


def test_catalog_all_eight_traditions_present() -> None:
    """All 8 traditions exist, with 48 rules in COMMUNICATION_SCIENCE_AXIOMS."""
    assert set(TRADITIONS) == set(EXPECTED_TRADITIONS)
    present_traditions = {rule.tradition for rule in DISPUTE_RULES}
    assert present_traditions == set(EXPECTED_TRADITIONS)

    comm_rules = list_rules(tradition=COMMUNICATION_SCIENCE_AXIOMS)
    assert len(comm_rules) == 48
    for tradition in EXPECTED_TRADITIONS:
        assert len(list_rules(tradition=tradition)) > 0

    assert len(list_rules(tradition="comm")) == 48
    assert len(list_rules(tradition="eristic")) == len(
        list_rules(tradition=LOGICAL_ERISTIC_DEFENSE)
    )


@pytest.mark.parametrize(
    ("raw_kind", "canonical_kind"),
    [
        ("axiom", "axiom"),
        ("rule", "rule"),
        ("mechanic", "mechanic"),
        ("theoretical_law", "theoretical_law"),
        ("standard", "standard"),
        ("practical_tip", "practical_tip"),
        (" AXIOM ", "axiom"),
        ("Theoretical-Law", "theoretical_law"),
        ("PRACTICAL TIP", "practical_tip"),
    ],
)
def test_list_rules_kind_filter_and_normalization(raw_kind: str, canonical_kind: str) -> None:
    """`list_rules(kind=...)` supports all 6 kinds with case/whitespace/hyphen normalization."""
    filtered = list_rules(kind=raw_kind)
    assert len(filtered) > 0
    assert all(rule.kind == canonical_kind for rule in filtered)


def test_catalog_all_kinds_partition_164_rules() -> None:
    """Every rule's `kind` belongs to `KINDS` and sums to 164."""
    assert set(KINDS) == {
        "axiom",
        "rule",
        "mechanic",
        "theoretical_law",
        "standard",
        "practical_tip",
    }
    total = sum(len(list_rules(kind=k)) for k in KINDS)
    assert total == 164


def test_catalog_titles_and_counter_moves_non_empty() -> None:
    """Every rule has non-empty EN `title`, `counter_move`, and valid `to_dict()` without `title_uk`."""
    for rule in DISPUTE_RULES:
        assert rule.title.strip(), f"Missing EN title on {rule.rule_id}"
        assert rule.counter_move.strip(), f"Missing counter_move on {rule.rule_id}"
        as_dict = rule.to_dict()
        assert as_dict["rule_id"] == rule.rule_id
        assert as_dict["title"] == rule.title
        assert "title_uk" not in as_dict
        assert as_dict["counter_move"] == rule.counter_move
        assert as_dict["kind"] == rule.kind


def test_get_rule_and_search_rules() -> None:
    """`get_rule` and `search_rules` resolve IDs, English titles/principles, and edge cases."""
    rule = get_rule(" comm-001 ")
    assert rule is not None
    assert rule.rule_id == "COMM-001"
    assert get_rule("") is None
    assert get_rule("   ") is None
    assert get_rule("NOPE-999") is None

    by_id = search_rules("COMM-007", limit=5)
    assert by_id[0].rule_id == "COMM-007"

    by_en = search_rules("Axiom", limit=10)
    assert len(by_en) > 0
    assert any("axiom" in r.title.lower() or r.kind == "axiom" for r in by_en)

    assert search_rules("anything", limit=0) == []
    assert len(search_rules("   ", limit=7)) == 7


def test_recommend_counter_moves_and_arena_playbook() -> None:
    """`recommend_counter_moves` and `get_arena_playbook` return structured guidance."""
    ad_hom = recommend_counter_moves("ad-hominem")
    assert len(ad_hom) >= 1
    assert all(item["fallacy_code"] == "AD_HOMINEM" for item in ad_hom)
    assert all(item["counter_move"].strip() for item in ad_hom)

    recap = recommend_counter_moves("RECAP_MISSING")
    assert any(item["rule_id"] == "COMM-007" for item in recap)

    fallback_cm = recommend_counter_moves("sunstein_cascade")
    assert isinstance(fallback_cm, list)
    assert recommend_counter_moves("   ") == []

    for arena in ARENAS:
        playbook = get_arena_playbook(arena)
        assert playbook["arena"] == arena
        assert playbook["rule_count"] > 0
        assert len(playbook["rules"]) == playbook["rule_count"]
        assert len(playbook["tactical_moves"]) == playbook["rule_count"]
        assert playbook["traditions"]
        assert playbook["authors"]

    alias_playbook = get_arena_playbook("subagent")
    assert alias_playbook["arena"] == "subagent_protocol"
    assert alias_playbook["rule_count"] > 0


def test_catalog_summary_integrity() -> None:
    """`catalog_summary()` matches all 164 rules across traditions, arenas, kinds, and severities."""
    summary = catalog_summary()
    assert summary["total_rules"] == 164
    assert len(summary["rule_ids"]) == 164
    assert summary["traditions"][COMMUNICATION_SCIENCE_AXIOMS] == 48
    assert sum(summary["traditions"].values()) == 164
    assert sum(summary["arenas"].values()) == 164
    assert sum(summary["kind_counts"].values()) == 164
    assert sum(summary["severities"].values()) == 164
    assert summary["unique_authors"] == len(summary["authors"])
    assert summary["unique_authors"] > 0
    assert summary["total_tags"] > 0


# ---------------------------------------------------------------------------
# 2. Rust <-> Python fallback parity
# ---------------------------------------------------------------------------


def _assert_dung_parity(
    nodes: list[dict[str, object]],
    edges: list[dict[str, object]],
) -> tuple[dict[str, object], dict[str, object]]:
    rust_res = solve_dung_raw(nodes, edges, backend="rust")
    py_res = solve_dung_raw(nodes, edges, backend="python")
    for key in (
        "grounded_ids",
        "rejected_ids",
        "undecided_ids",
        "reinstated_ids",
        "minority_shield_ids",
        "winning_stance",
        "disagreement_collapse",
    ):
        assert rust_res[key] == py_res[key], f"Mismatch on {key}: {rust_res} vs {py_res}"
    assert set(rust_res["node_scores"].keys()) == set(py_res["node_scores"].keys())
    for nid, score in py_res["node_scores"].items():
        assert rust_res["node_scores"][nid] == pytest.approx(score, abs=1e-6)
    return rust_res, py_res


def _assert_audit_parity(**kwargs: object) -> tuple[dict[str, object], dict[str, object]]:
    rust_res = audit_turn_raw(**kwargs, backend="rust")  # type: ignore[arg-type]
    py_res = audit_turn_raw(**kwargs, backend="python")  # type: ignore[arg-type]
    for key in (
        "passed",
        "fallacies",
        "thesis_drift",
        "sycophancy_flag",
        "pozner_dodd_valid",
        "pozner_dodd_issues",
        "word_count",
    ):
        assert rust_res[key] == py_res[key], f"Mismatch on {key}: {rust_res} vs {py_res}"
    for float_key in ("thesis_similarity", "sycophancy_score", "grice_novelty_ratio"):
        assert rust_res[float_key] == pytest.approx(py_res[float_key], abs=1e-4)
    return rust_res, py_res


def test_rust_worker_discovery_and_disable_env(monkeypatch: pytest.MonkeyPatch) -> None:
    """Rust worker binary is discovered and `ROSTRA_DISABLE_RUST` toggles `using_rust_backend()`."""
    monkeypatch.delenv("ROSTRA_DISABLE_RUST", raising=False)
    assert find_worker_binary() is not None
    assert using_rust_backend() is True

    monkeypatch.setenv("ROSTRA_DISABLE_RUST", "0")
    assert find_worker_binary() is not None
    assert using_rust_backend() is True

    monkeypatch.setenv("ROSTRA_DISABLE_RUST", "1")
    assert find_worker_binary() is None
    assert using_rust_backend() is False
    with pytest.raises(RuntimeError, match="unavailable"):
        solve_dung_raw(["A"], [], backend="rust")

    with pytest.raises(ValueError, match="Unknown backend"):
        solve_dung_raw(["A"], [], backend="invalid")


def test_solve_dung_reinstatement_parity() -> None:
    """C -> B -> A defeats B and reinstates A into `grounded_ids` & `reinstated_ids`."""
    nodes = [
        {"id": "A", "stance": "PRO", "evidence_weight": 0.8},
        {"id": "B", "stance": "CON", "evidence_weight": 0.8},
        {"id": "C", "stance": "PRO", "evidence_weight": 0.9},
    ]
    edges = [
        {"source": "C", "target": "B", "relation": "attack"},
        {"source": "B", "target": "A", "relation": "attack"},
    ]
    rust_res, _ = _assert_dung_parity(nodes, edges)
    assert rust_res["grounded_ids"] == ["A", "C"]
    assert rust_res["rejected_ids"] == ["B"]
    assert rust_res["undecided_ids"] == []
    assert rust_res["reinstated_ids"] == ["A"]
    assert rust_res["winning_stance"] == "PRO"


def test_solve_dung_minority_shield_parity() -> None:
    """High-evidence `is_minority=True` node surviving defeat enters `minority_shield_ids`."""
    nodes = [
        {"id": "M", "stance": "CON", "evidence_weight": 0.85, "is_minority": True},
        {"id": "W", "stance": "PRO", "evidence_weight": 0.50, "is_minority": False},
        {"id": "F", "stance": "PRO", "evidence_weight": 0.90, "is_minority": True},
        {"id": "D", "stance": "CON", "evidence_weight": 0.95, "is_minority": False},
    ]
    edges = [
        {"source": "W", "target": "M", "relation": "attack"},
        {"source": "D", "target": "F", "relation": "attack"},
    ]
    rust_res, _ = _assert_dung_parity(nodes, edges)
    assert "M" in rust_res["grounded_ids"]
    assert "M" in rust_res["minority_shield_ids"]
    assert "F" in rust_res["rejected_ids"]
    assert "F" not in rust_res["minority_shield_ids"]


def test_solve_dung_bipolar_support_parity() -> None:
    """Support edge boosts target's `node_scores` so it withstands an attack."""
    nodes = [
        {"id": "S", "stance": "PRO", "evidence_weight": 1.0},
        {"id": "A", "stance": "PRO", "evidence_weight": 0.6},
        {"id": "B", "stance": "CON", "evidence_weight": 0.65},
    ]
    edges = [
        {"source": "S", "target": "A", "relation": "support"},
        {"source": "B", "target": "A", "relation": "attack"},
    ]
    rust_res, _ = _assert_dung_parity(nodes, edges)
    assert rust_res["node_scores"]["A"] == pytest.approx(0.8, abs=1e-6)
    assert "A" in rust_res["grounded_ids"]
    assert "B" in rust_res["grounded_ids"]


def test_solve_dung_cycle_undecided_and_tie_parity() -> None:
    """Mutual cycle yields undecided nodes; equal stance totals yield `TIE`."""
    cycle_nodes = [
        {"id": "A", "stance": "PRO", "evidence_weight": 0.8},
        {"id": "B", "stance": "CON", "evidence_weight": 0.8},
    ]
    cycle_edges = [
        {"source": "A", "target": "B", "relation": "attack"},
        {"source": "B", "target": "A", "relation": "attack"},
    ]
    cycle_res, _ = _assert_dung_parity(cycle_nodes, cycle_edges)
    assert cycle_res["grounded_ids"] == []
    assert cycle_res["rejected_ids"] == []
    assert cycle_res["undecided_ids"] == ["A", "B"]
    assert cycle_res["winning_stance"] == "UNDECIDED"

    tie_nodes = [
        {"id": "A", "stance": "PRO", "evidence_weight": 0.8},
        {"id": "B", "stance": "CON", "evidence_weight": 0.8},
    ]
    tie_res, _ = _assert_dung_parity(tie_nodes, [])
    assert tie_res["grounded_ids"] == ["A", "B"]
    assert tie_res["winning_stance"] == "TIE"


def test_solve_dung_auto_backend_env_parity(monkeypatch: pytest.MonkeyPatch) -> None:
    """`backend='auto'` matches identically under `ROSTRA_DISABLE_RUST=0` and `=1`."""
    nodes = [
        {"id": "C", "stance": "PRO", "evidence_weight": 0.9},
        {"id": "B", "stance": "CON", "evidence_weight": 0.8},
        {"id": "A", "stance": "PRO", "evidence_weight": 0.7},
    ]
    edges = [
        {"source": "C", "target": "B", "relation": "attack"},
        {"source": "B", "target": "A", "relation": "attack"},
    ]
    monkeypatch.setenv("ROSTRA_DISABLE_RUST", "0")
    res_rust_auto = solve_dung_raw(nodes, edges, backend="auto")
    monkeypatch.setenv("ROSTRA_DISABLE_RUST", "1")
    res_py_auto = solve_dung_raw(nodes, edges, backend="auto")
    assert res_rust_auto == res_py_auto


def test_audit_turn_thesis_drift_parity() -> None:
    """Povarnin thesis drift triggers on off-topic OPENING turns and passes on-motion turns."""
    motion = "Adopt persistent Rust worker processes for dialectical argument verification"
    off_topic = "Bananas and pineapples ripen quickly inside tropical greenhouses."
    on_topic = (
        "Persistent Rust worker processes eliminate startup overhead during "
        "dialectical argument verification."
    )

    drift_res, _ = _assert_audit_parity(
        text=off_topic,
        motion=motion,
        act="OPENING",
        has_evidence_ref=True,
    )
    assert drift_res["thesis_drift"] is True
    assert drift_res["thesis_similarity"] < 0.08
    assert drift_res["passed"] is False

    aligned_res, _ = _assert_audit_parity(
        text=on_topic,
        motion=motion,
        act="OPENING",
        has_evidence_ref=True,
    )
    assert aligned_res["thesis_drift"] is False
    assert aligned_res["thesis_similarity"] > 0.5
    assert aligned_res["passed"] is True


@pytest.mark.parametrize(
    ("text", "expected_fallacy"),
    [
        ("You are incompetent and a biased hack on this benchmark.", "ad_hominem"),
        ("So you're saying we should delete every single safety check?", "strawman"),
        ("There is no alternative and only two choices exist here.", "false_dichotomy"),
        ("Everyone knows this architecture wins automatically.", "appeal_to_authority"),
        ("Wait until next quarter because now is not the right time.", "delay_fallacy"),
        ("You haven't disproven the claim, so prove me wrong first.", "shifting_burden"),
    ],
)
def test_audit_turn_fallacies_parity(text: str, expected_fallacy: str) -> None:
    """Logical fallacy markers trigger identically in Rust and Python fallback."""
    res, _ = _assert_audit_parity(text=text, motion="", act="REBUT", has_evidence_ref=False)
    assert expected_fallacy in res["fallacies"]
    assert res["passed"] is False


def test_audit_turn_evidence_ref_authority_parity() -> None:
    """Uncited authority triggers without `has_evidence_ref`, and passes with citation."""
    claim = "Experts say persistent stdio pipes reduce tail latency."
    uncited, _ = _assert_audit_parity(text=claim, motion="", act="ASSERT", has_evidence_ref=False)
    assert "appeal_to_authority" in uncited["fallacies"]
    assert uncited["passed"] is False

    cited, _ = _assert_audit_parity(text=claim, motion="", act="ASSERT", has_evidence_ref=True)
    assert "appeal_to_authority" not in cited["fallacies"]
    assert cited["passed"] is True


def test_audit_turn_grice_sycophancy_parity() -> None:
    """Grice sycophancy flags unpivoted flattery and lowers threshold with repeated prior text."""
    syc_text = "You make a great point! You are completely right, I couldn't agree more."
    syc_res, _ = _assert_audit_parity(
        text=syc_text,
        motion="",
        act="REBUT",
        prior_text="We need stronger worker isolation.",
    )
    assert syc_res["sycophancy_flag"] is True
    assert syc_res["sycophancy_score"] >= 0.5
    assert syc_res["passed"] is False

    substantive = (
        "However, benchmark telemetry contradicts that assumption under sustained concurrency."
    )
    ok_res, _ = _assert_audit_parity(
        text=substantive,
        motion="",
        act="REBUT",
        prior_text="Latency remains flat under load.",
    )
    assert ok_res["sycophancy_flag"] is False
    assert ok_res["grice_novelty_ratio"] > 0.5
    assert ok_res["passed"] is True


def test_audit_turn_pozner_dodd_parity() -> None:
    """Pozner-Dodd enforces short, single, closed-ended questions on CROSS_EXAM/POI."""
    good_q, _ = _assert_audit_parity(
        text="Did tail latency exceed 15 ms during the benchmark run?",
        act="CROSS_EXAM",
    )
    assert good_q["pozner_dodd_valid"] is True
    assert good_q["pozner_dodd_issues"] == []
    assert good_q["passed"] is True

    bad_q, _ = _assert_audit_parity(
        text="Why did latency spike and also how do you feel about deploying this broken code right now without any rollback plan or monitoring",
        act="CROSS_EXAM",
    )
    assert bad_q["pozner_dodd_valid"] is False
    assert set(bad_q["pozner_dodd_issues"]) == {
        "missing_question_mark",
        "exceeds_22_words",
        "open_ended_question",
        "compound_question",
    }
    assert bad_q["passed"] is False


def test_compress_wire_parity_and_savings() -> None:
    """`compress_wire_raw` strips hedges, achieves >50% token savings, and matches Rust/Python."""
    verbose_claim = (
        "As a matter of fact, at the end of the day, with all due respect, "
        "in my opinion, to be honest, it seems to me that, honestly, frankly, "
        "actually, basically, essentially, persistent Rust worker pipes cut "
        "median dispatch overhead across thousands of dialectical turns."
    )
    verbose_warrant = "To tell you the truth, needless to say, stdio pipes avoid process respawn."
    kwargs = {
        "turn_id": "T-042",
        "speaker": "ProAgent",
        "act": "REBUT",
        "target": "C-001",
        "data_ref": "BENCH-99",
        "warrant": verbose_warrant,
        "max_claim_words": 15,
    }
    rust_res = compress_wire_raw(verbose_claim, backend="rust", **kwargs)
    py_res = compress_wire_raw(verbose_claim, backend="python", **kwargs)

    assert rust_res == py_res
    assert rust_res["savings_pct"] > 50.0
    assert rust_res["ste100_ok"] is True

    wire_line = rust_res["wire_line"]
    assert wire_line.startswith("@turn T-042 ProAgent REBUT->C-001")
    assert "| D:BENCH-99 |" in wire_line
    assert f"| W:{rust_res['clean_warrant']}" in wire_line
    assert "stdio pipes avoid process respawn" in rust_res["clean_warrant"]


# ---------------------------------------------------------------------------
# 3. Communication mechanics (src/rostra/arenas.py)
# ---------------------------------------------------------------------------


def test_pin_motion_terms_and_extra_terms() -> None:
    """`pin_motion_terms` extracts domain terms >=3 chars without stopwords plus `extra_terms`."""
    pinned = pin_motion_terms(
        "Adopt the Rust worker pipeline for low-latency debate verification",
        extra_terms=("Dung Semantics", "worker", "to"),
    )
    assert "adopt" in pinned
    assert "rust" in pinned
    assert "worker" in pinned
    assert "pipeline" in pinned
    assert "dung" in pinned
    assert "semantics" in pinned
    assert "the" not in pinned
    assert "for" not in pinned
    assert pinned.count("worker") == 1


def test_check_no_coercion() -> None:
    """`check_no_coercion` passes adult-to-adult prose and flags coercive ultimatums."""
    clean = check_no_coercion(
        "Evidence from run #12 shows higher throughput; please review the benchmark table."
    )
    assert clean == {
        "adult_to_adult_valid": True,
        "coercion_flag": False,
        "coercion_matches": [],
        "rule_ids": [],
    }

    coercive_en = check_no_coercion("Accept this or else you have no choice in this review.")
    assert coercive_en["adult_to_adult_valid"] is False
    assert coercive_en["coercion_flag"] is True
    assert "accept this or else" in coercive_en["coercion_matches"]
    assert "you have no choice" in coercive_en["coercion_matches"]
    assert coercive_en["rule_ids"] == ["COMM-003", "COMM-031", "COMM-048"]

    coercive_ultimatum = check_no_coercion(
        "This is a non-negotiable ultimatum: comply or face consequences."
    )
    assert coercive_ultimatum["coercion_flag"] is True
    assert "ultimatum" in coercive_ultimatum["coercion_matches"]


def test_verify_recap_receipt() -> None:
    """`verify_recap_receipt` verifies steelman overlap when `recap_target` is provided."""
    unrequested = verify_recap_receipt("Arbitrary rebuttal text", recap_target="")
    assert unrequested["requested"] is False
    assert unrequested["verified"] is True
    assert unrequested["overlap_ratio"] == 1.0

    target = "Persistent worker pipes increase memory footprint under idle workloads"
    present = verify_recap_receipt(
        "You argue that persistent worker pipes raise idle memory footprint; "
        "however, process pooling caps memory at 12 MB.",
        recap_target=target,
    )
    assert present["requested"] is True
    assert present["verified"] is True
    assert present["rule_id"] == "COMM-007"
    assert len(present["matched_terms"]) >= 2

    absent = verify_recap_receipt(
        "Our deployment schedule starts next Tuesday morning.",
        recap_target=target,
    )
    assert absent["requested"] is True
    assert absent["verified"] is False
    assert absent["matched_terms"] == []
    assert absent["overlap_ratio"] == 0.0


def test_check_semantic_alignment_and_combined_audit() -> None:
    """`check_semantic_alignment` and `audit_turn_with_comm_mechanics` enforce all 3 gates."""
    motion = "Adopt persistent Rust worker pipes for debate audit latency"
    pinned = pin_motion_terms(motion)

    aligned = check_semantic_alignment(
        "Rust worker pipes cut debate audit latency by 80 percent.",
        pinned,
        act="ASSERT",
    )
    assert aligned["aligned"] is True
    assert aligned["semantic_barrier_flag"] is False
    assert aligned["coverage"] > 0.0
    assert aligned["rule_ids"] == []

    explicit_barrier = check_semantic_alignment(
        "By redefining the term latency I avoid your benchmark.",
        pinned,
        act="ASSERT",
    )
    assert explicit_barrier["aligned"] is False
    assert explicit_barrier["semantic_barrier_flag"] is True
    assert explicit_barrier["rule_ids"] == ["COMM-018", "COMM-047"]

    disconnected_q = check_semantic_alignment(
        "Does coffee taste better during morning meetings?",
        pinned,
        act="CROSS_EXAM",
    )
    assert disconnected_q["aligned"] is False
    assert disconnected_q["semantic_barrier_flag"] is True

    target_ok_q = check_semantic_alignment(
        "Does coffee budget exceed fifty dollars?",
        pinned,
        target_terms=("coffee", "budget"),
        act="CROSS_EXAM",
    )
    assert target_ok_q["aligned"] is True

    recap_target = "Persistent pipes consume idle memory"
    clean_audit = audit_turn_with_comm_mechanics(
        "You noted persistent pipes consume idle memory, yet debate audit latency drops 80%.",
        motion=motion,
        act="REBUT",
        has_evidence_ref=True,
        recap_target=recap_target,
        require_recap=True,
    )
    assert clean_audit["passed"] is True
    assert clean_audit["coercion_flag"] is False
    assert clean_audit["semantic_barrier_flag"] is False
    assert clean_audit["recap_verified"] is True

    coerced_audit = audit_turn_with_comm_mechanics(
        "Accept this or else Rust worker debate audit stops.",
        motion=motion,
        act="REBUT",
        has_evidence_ref=True,
    )
    assert coerced_audit["passed"] is False
    assert coerced_audit["coercion_flag"] is True
    assert coerced_audit["adult_to_adult_valid"] is False

    missing_recap_required = audit_turn_with_comm_mechanics(
        "Rust worker debate audit latency drops 80 percent.",
        motion=motion,
        act="REBUT",
        has_evidence_ref=True,
        recap_target=recap_target,
        require_recap=True,
    )
    assert missing_recap_required["passed"] is False
    assert missing_recap_required["recap_verified"] is False

    missing_recap_optional = audit_turn_with_comm_mechanics(
        "Rust worker debate audit latency drops 80 percent.",
        motion=motion,
        act="REBUT",
        has_evidence_ref=True,
        recap_target=recap_target,
        require_recap=False,
    )
    assert missing_recap_optional["passed"] is True
    assert missing_recap_optional["recap_verified"] is False


# ---------------------------------------------------------------------------
# 4. English-only repo hygiene, provenance, and CollaborativeReviewTeam
# ---------------------------------------------------------------------------


def test_zero_cyrillic_codepoints_across_repo() -> None:
    """Every .py, .rs, .toml, and .md file in oss/rostra contains zero Cyrillic codepoints."""
    repo_root = Path(__file__).resolve().parents[2]
    skip_dirs = {
        ".git",
        ".venv",
        "target",
        "__pycache__",
        ".pytest_cache",
        ".mypy_cache",
        ".hypothesis",
        "build",
        "dist",
    }
    cyrillic_re = re.compile(r"[\u0400-\u04ff]")
    offenders: list[str] = []
    checked = 0
    for path in repo_root.rglob("*"):
        if not path.is_file():
            continue
        if any(part in skip_dirs for part in path.parts):
            continue
        if path.suffix not in {".py", ".rs", ".toml", ".md"}:
            continue
        checked += 1
        text = path.read_text(encoding="utf-8")
        match = cyrillic_re.search(text)
        if match is not None:
            offenders.append(f"{path.relative_to(repo_root)}@{match.start()}")
    assert checked > 0
    assert offenders == [], f"Cyrillic codepoints found: {offenders}"


def test_catalog_author_provenance_and_english_normalization() -> None:
    """Verify no Nepryakhin/if-ran/Cyrillic entries exist and canonical authors are present."""
    cyrillic_re = re.compile(r"[\u0400-\u04ff]")
    authors: set[str] = set()
    for rule in DISPUTE_RULES:
        authors.add(rule.author)
        serialized = json.dumps(rule.to_dict(), ensure_ascii=False)
        lowered = serialized.lower()
        assert cyrillic_re.search(serialized) is None, f"Cyrillic found in {rule.rule_id}"
        assert "nepryakhin" not in lowered, f"Forbidden author token in {rule.rule_id}"
        assert "nepriakhin" not in lowered, f"Forbidden author token in {rule.rule_id}"
        assert "if-ran" not in lowered, f"Forbidden token in {rule.rule_id}"
        assert "\u0440\u0430\u043d" not in lowered, f"Forbidden Cyrillic acronym in {rule.rule_id}"

    expected_authors = {
        "Sergey Povarnin",
        "Anatoly Koni",
        "Pyotr Sergeich (P. S. Porokhovshchikov)",
        "Fyodor Plevako",
        "Wlodzimierz Spasowicz",
    }
    assert expected_authors <= authors

    comm_036 = get_rule("COMM-036")
    assert comm_036 is not None
    assert comm_036.author == "Scott E. Page"


def test_collaborative_review_team_media_kinds_disciplines_and_exports() -> None:
    """CollaborativeReviewTeam supports all media categories, target kinds, custom disciplines, and exports."""
    assert rostra.__version__ == "1.2.2"
    expected_exports = {
        "CollaborativeMediumProfile",
        "CollaborativeReviewTeam",
        "DisciplineMember",
        "MEDIUM_CATEGORIES",
        "REVIEW_MEDIA",
        "TARGET_KINDS",
        "build_review_team_charter",
        "compose_discipline_team",
        "infer_target_kind",
        "render_collaborative_review_markdown",
        "resolve_medium_profile",
        "run_collaborative_review",
    }
    assert expected_exports <= set(rostra.__all__)

    # All 4 medium categories via presets + custom media
    assert set(rostra.MEDIUM_CATEGORIES) == {"medium", "collaborative_tool", "arena", "place"}
    assert rostra.resolve_medium_profile("forum").category == "medium"
    assert rostra.resolve_medium_profile("workshop").category == "collaborative_tool"
    assert rostra.resolve_medium_profile("tribunal").category == "arena"
    assert rostra.resolve_medium_profile("roundtable").category == "place"

    custom_tool = rostra.resolve_medium_profile("Miro Co-Design Board")
    assert custom_tool.category == "collaborative_tool"
    custom_arena = rostra.resolve_medium_profile("Architecture Crucible")
    assert custom_arena.category == "arena"
    custom_place = rostra.resolve_medium_profile("Launch Control Room")
    assert custom_place.category == "place"
    custom_medium = rostra.resolve_medium_profile("Slack RFC Thread")
    assert custom_medium.category == "medium"
    forced_type = rostra.resolve_medium_profile("roundtable", medium_type="arena")
    assert forced_type.category == "arena"

    # All target kinds (inferred + explicit)
    assert rostra.TARGET_KINDS == ("tool", "topic", "goal", "encyclopedic_article", "any")
    assert rostra.infer_target_kind("Harden REST API Gateway CLI") == "tool"
    assert rostra.infer_target_kind("Empirical methodology for AI governance debate") == "topic"
    assert rostra.infer_target_kind("Achieve Q3 zero-downtime migration milestone") == "goal"
    assert rostra.infer_target_kind("Aurora Borealis") == "any"
    assert rostra.infer_target_kind("Anything", target_kind="goal") == "goal"

    # Custom disciplines (validation + string/dict normalization)
    with pytest.raises(ValueError, match="between 2 and 12"):
        rostra.compose_discipline_team("API Gate", disciplines=["OnlyOne"])

    custom_specs = [
        "Cryptography",
        {
            "discipline": "Reliability",
            "name": "SRE Lead",
            "weight": 2.0,
            "score": 8.4,
            "strengths": ["Deterministic circuit breakers"],
            "risks": ["Missing regional failover drill"],
            "recommendations": ["Schedule monthly failover chaos drill"],
        },
        {
            "discipline": "Product UX",
            "score": 7.6,
            "recommendations": ["Document error recovery steps"],
        },
    ]
    team = rostra.compose_discipline_team("API Gate", disciplines=custom_specs)
    assert len(team) == 3
    assert sum(m.default_weight for m in team) == pytest.approx(1.0, abs=1e-3)

    # Charter / become mode
    charter = rostra.build_review_team_charter(
        "API Gate",
        medium="Miro Co-Design Board",
        target_kind="tool",
        disciplines=custom_specs,
        brief="Zero-downtime release",
        aspects=("auth", "telemetry"),
    )
    assert "Miro Co-Design Board" in charter["identity"]
    assert len(charter["subagent_prompts"]) == 3

    charter_res = rostra.run_collaborative_review(
        "API Gate",
        medium="workshop",
        disciplines=custom_specs,
        mode="charter",
    )
    assert charter_res["ok"] is True
    assert charter_res["status"] == "CHARTER_READY"
    charter_md = rostra.render_collaborative_review_markdown(charter_res, mode="charter")
    assert "# Collaborative Review Team Charter: API Gate" in charter_md

    # Run-only mode without charter
    run_res = rostra.CollaborativeReviewTeam().run(
        "API Gate",
        medium="tribunal",
        target_kind="tool",
        disciplines=custom_specs,
        mode="run",
        include_charter=False,
    )
    assert run_res["ok"] is True
    assert run_res["charter"] is None
    assert len(run_res["disciplinary_assessments"]) == 3
    full_md = rostra.render_collaborative_review_markdown(run_res, mode="run")
    assert "# Collaborative Multi-Discipline Review: API Gate" in full_md
    assert "## Prioritized Action Plan" in full_md
