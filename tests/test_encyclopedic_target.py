"""Classic TDD tests for encyclopedic_article target kind, editorial_board medium, and clean-room hygiene."""

from __future__ import annotations

import math
import sys
import types
from pathlib import Path

import rostra
from rostra.bridges import audit_ste_bridge
from rostra.review_team import (
    REVIEW_MEDIA,
    TARGET_KINDS,
    compose_discipline_team,
    infer_target_kind,
    resolve_medium_profile,
    run_collaborative_review,
)


def test_encyclopedic_article_target_kind_and_aliases() -> None:
    assert "encyclopedic_article" in TARGET_KINDS
    assert infer_target_kind("Anything", target_kind="encyclopedic_article") == "encyclopedic_article"
    assert infer_target_kind("Anything", target_kind="encyclopedic") == "encyclopedic_article"
    assert infer_target_kind("Anything", target_kind="encyclopedia") == "encyclopedic_article"
    assert infer_target_kind("Anything", target_kind="encyclopedic_entry") == "encyclopedic_article"
    assert infer_target_kind(
        "Anything",
        target_kind="\u0435\u043d\u0446\u0438\u043a\u043b\u043e\u043f\u0435\u0434\u0438\u0447\u043d\u0430_\u0441\u0442\u0430\u0442\u0442\u044f",
    ) == "encyclopedic_article"
    assert infer_target_kind("Encyclopedic article on Quantum Chromodynamics") == "encyclopedic_article"
    assert (
        infer_target_kind(
            "\u0415\u043d\u0446\u0438\u043a\u043b\u043e\u043f\u0435\u0434\u0438\u0447\u043d\u0430 "
            "\u0441\u0442\u0430\u0442\u0442\u044f \u043f\u0440\u043e \u043a\u0432\u0430\u043d\u0442\u043e\u0432\u0443 "
            "\u043c\u0435\u0445\u0430\u043d\u0456\u043a\u0443"
        )
        == "encyclopedic_article"
    )


def test_editorial_board_medium_and_roster() -> None:
    assert "editorial_board" in REVIEW_MEDIA
    profile = resolve_medium_profile("editorial_board")
    assert profile.medium_id == "editorial_board"
    assert resolve_medium_profile("encyclopedic_board").medium_id == "editorial_board"

    members = compose_discipline_team("Encyclopedic entry on Thermodynamics", target_kind="encyclopedic_article")
    assert len(members) == 5
    names = [m.name for m in members]
    assert names == [
        "Subject-Matter Scholar",
        "Primary-Source Fact Verifier",
        "Encyclopedic Style & Taxonomy Editor",
        "Bibliographic & Citation Auditor",
        "Epistemic Neutrality & Logic Arbiter",
    ]
    assert math.isclose(sum(m.default_weight for m in members), 1.0, rel_tol=1e-6)

    result = run_collaborative_review(
        target="Encyclopedic entry on Thermodynamics",
        medium="editorial_board",
        target_kind="encyclopedic_article",
        brief="Verify primary sources, neutrality, and taxonomic precision.",
    )
    assert result["target"]["target_kind"] == "encyclopedic_article"
    assert result["medium"]["medium_id"] == "editorial_board"
    assert result["ok"] is True
    assert len(result["team"]) == 5
    assert bool(result["verdict"]) is True


def test_audit_ste_bridge_encyclopedic_delegation(monkeypatch: object) -> None:
    calls: list[tuple[str, str]] = []

    fake_ste = types.ModuleType("ste_writer")
    fake_eloq = types.ModuleType("eloquence_engine")

    def _fake_audit_eloquence(text: str, *, target_surface: str = "general") -> dict[str, object]:
        calls.append(("audit_eloquence", target_surface))
        return {"passed": True, "score": 96.5}

    def _fake_audit_ste100(text: str, *, mode: str = "strict") -> dict[str, object]:
        calls.append(("audit_ste100", mode))
        return {"passed": False, "score": 40.0}

    fake_eloq.audit_eloquence = _fake_audit_eloquence  # type: ignore[attr-defined]
    fake_eloq.audit_ste100 = _fake_audit_ste100  # type: ignore[attr-defined]

    monkeypatch.setitem(sys.modules, "ste_writer", fake_ste)  # type: ignore[attr-defined]
    monkeypatch.setitem(sys.modules, "eloquence_engine", fake_eloq)  # type: ignore[attr-defined]

    res = audit_ste_bridge(
        "Thermodynamics \u2014 branch of physics dealing with heat and temperature.",
        target_surface="encyclopedic_article",
    )
    assert res["source"] == "eloquence_engine"
    assert res["passed"] is True
    assert res["ste_score"] == 96.5
    assert calls == [("audit_eloquence", "encyclopedic_article")]


def test_zero_internal_or_proprietary_leaks() -> None:
    repo_root = Path(__file__).resolve().parents[1]
    this_file = Path(__file__).resolve()
    forbidden = tuple(
        "".join(parts)
        for parts in (
            ("tok", "qor"),
            ("v", "ue"),
            ("\u0432", "\u0443\u0435"),
            ("/ho", "me/"),
            ("/mn", "t/"),
            ("domains/", "eloquence"),
            ("o'", "reilly"),
            ("prag", "prog"),
        )
    )
    violations: list[str] = []
    for folder in (repo_root / "src", repo_root / "tests"):
        for path in sorted(folder.rglob("*.py")):
            if path.resolve() == this_file or path.name == "catalog_data.py":
                continue
            text = path.read_text(encoding="utf-8").lower()
            for token in forbidden:
                if token in text:
                    violations.append(f"{path.relative_to(repo_root)}:{token}")
    assert violations == [], f"Clean-room leak detected: {violations}"


def test_rostra_version_1_2_0() -> None:
    assert rostra.__version__ == "1.2.1"
