"""Collaborative Multi-Discipline Review Team engine for rostra."""

from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Any

from .arenas import (
    AgentTurnCallback,
    _invoke_agent_turn,
    _record_audited_turn,
    pin_motion_terms,
    verify_recap_receipt,
)
from .bridges import evaluate_mcda_bridge
from .protocol import DebateAgentCard, DebateTurn, MinorityReport, SpeechAct, ToulminClaim
from .rules_catalog import get_rule
from .rust_core import solve_dung_raw
from .wire import compute_transcript_digest

MEDIUM_CATEGORIES: tuple[str, ...] = ("medium", "collaborative_tool", "arena", "place")
TARGET_KINDS: tuple[str, ...] = ("tool", "topic", "goal", "encyclopedic_article", "any")
_TARGET_KIND_ALIASES: dict[str, str] = {
    "encyclopedic": "encyclopedic_article",
    "encyclopedia": "encyclopedic_article",
    "encyclopedic_entry": "encyclopedic_article",
    "\u0435\u043d\u0446\u0438\u043a\u043b\u043e\u043f\u0435\u0434\u0438\u0447\u043d\u0430_\u0441\u0442\u0430\u0442\u0442\u044f": "encyclopedic_article",
    "\u0435\u043d\u0446\u0438\u043a\u043b\u043e\u043f\u0435\u0434\u0456\u044f": "encyclopedic_article",
}
GOVERNING_RULE_IDS: tuple[str, ...] = (
    "COMM-036",
    "SOC-009",
    "SOC-007",
    "COMM-007",
    "COMM-003",
)

_FALLBACK_RULES: dict[str, dict[str, str]] = {
    "COMM-036": {
        "title": "Fix the Thesis Upfront & Limit to 1-2 Crisp Examples",
        "tradition": "COMMUNICATION_SCIENCE_AXIOMS",
        "arena": "rhetoric_persuasion",
        "severity": "medium",
        "principle": "State the core thesis upfront and support it with 1-2 concrete examples.",
        "wire_invariant": "thesis_upfront=True; max_examples<=2",
    },
    "SOC-009": {
        "title": "Blind Pre-Commit Before Open Deliberation",
        "tradition": "SOCIAL_COMMUNICATIONS_ANTI_GROUPTHINK",
        "arena": "group_deliberation",
        "severity": "high",
        "principle": "Record independent specialist assessments before cross-pollination.",
        "wire_invariant": "blind_precommit_before_cross_pollination=True",
    },
    "SOC-007": {
        "title": "Minority Dissent Shield Against Premature Convergence",
        "tradition": "SOCIAL_COMMUNICATIONS_ANTI_GROUPTHINK",
        "arena": "group_deliberation",
        "severity": "high",
        "principle": "Preserve evidence-backed minority warnings even when outvoted.",
        "wire_invariant": "preserve_minority_report_if_evidenced=True",
    },
    "COMM-007": {
        "title": "Closed-Loop Active Listening & Recap-First Rebuttal Mechanic",
        "tradition": "COMMUNICATION_SCIENCE_AXIOMS",
        "arena": "group_deliberation",
        "severity": "high",
        "principle": "Recap the peer discipline's core point before issuing a challenge or rebuttal.",
        "wire_invariant": "recap_receipt_verified=True",
    },
    "COMM-003": {
        "title": "I-Thou Non-Coercion & Adult-to-Adult Axiom",
        "tradition": "COMMUNICATION_SCIENCE_AXIOMS",
        "arena": "group_deliberation",
        "severity": "critical",
        "principle": "Enforce adult-to-adult reasoning without ultimatums or coercive framing.",
        "wire_invariant": "coercion_flag=False",
    },
}


@dataclass(frozen=True, slots=True)
class CollaborativeMediumProfile:
    """Configuration profile for a collaborative review medium, tool, arena, or place."""

    medium_id: str
    title: str
    category: str
    topology: str
    decision_rule: str
    facilitation_norm: str
    rule_ids: tuple[str, ...] = GOVERNING_RULE_IDS

    def to_dict(self) -> dict[str, Any]:
        """Serialize the medium profile to a JSON-compatible dictionary."""
        return {
            "medium_id": self.medium_id,
            "title": self.title,
            "category": self.category,
            "topology": self.topology,
            "decision_rule": self.decision_rule,
            "facilitation_norm": self.facilitation_norm,
            "rule_ids": list(self.rule_ids),
        }


REVIEW_MEDIA: dict[str, CollaborativeMediumProfile] = {
    "roundtable": CollaborativeMediumProfile(
        medium_id="roundtable",
        title="Peer Collaborative Roundtable",
        category="place",
        topology="equal_peer_mesh",
        decision_rule="weighted_consensus_with_minority_shield",
        facilitation_norm="Equal turn parity; every discipline states blind findings before cross-pollination.",
    ),
    "workshop": CollaborativeMediumProfile(
        medium_id="workshop",
        title="Co-Design & Engineering Workshop",
        category="collaborative_tool",
        topology="iterative_working_board",
        decision_rule="actionable_remediation_convergence",
        facilitation_norm="Pair critique with concrete buildable revisions and owner assignments.",
    ),
    "studio": CollaborativeMediumProfile(
        medium_id="studio",
        title="Multi-Discipline Critique Studio",
        category="collaborative_tool",
        topology="artifact_centric_pinboard",
        decision_rule="craft_and_ergonomics_synthesis",
        facilitation_norm="Critique the artifact directly against user journeys and structural clarity.",
    ),
    "symposium": CollaborativeMediumProfile(
        medium_id="symposium",
        title="Cross-Disciplinary Research Symposium",
        category="arena",
        topology="peer_reviewed_colloquium",
        decision_rule="falsifiability_and_methodology_rigor",
        facilitation_norm="Test empirical warrants, boundary assumptions, and counter-hypotheses.",
    ),
    "tribunal": CollaborativeMediumProfile(
        medium_id="tribunal",
        title="High-Rigor Gatekeeping Tribunal",
        category="arena",
        topology="adversarial_evidence_gate",
        decision_rule="zero_unmitigated_critical_blockers",
        facilitation_norm="Every approval claim must survive cross-examination and blocker triage.",
    ),
    "war_room": CollaborativeMediumProfile(
        medium_id="war_room",
        title="Operational Readiness War Room",
        category="place",
        topology="incident_and_launch_command",
        decision_rule="blast_radius_and_rollback_readiness",
        facilitation_norm="Prioritize failure modes, telemetry blind spots, and deterministic rollback.",
    ),
    "forum": CollaborativeMediumProfile(
        medium_id="forum",
        title="Async Structured Deliberation Forum",
        category="medium",
        topology="threaded_written_rfc",
        decision_rule="traceable_written_synthesis",
        facilitation_norm="Lead with thesis upfront, explicit evidence references, and recap receipts.",
    ),
    "editorial_board": CollaborativeMediumProfile(
        medium_id="editorial_board",
        title="Encyclopedic Editorial & Fact-Checking Board",
        category="arena",
        topology="blind_primary_source_peer_review",
        decision_rule="verifiable_neutral_encyclopedic_consensus",
        facilitation_norm="Verify primary sources, taxonomic placement, and neutral third-person register before publication.",
    ),
}

_MEDIUM_ALIASES: dict[str, str] = {
    "roundtable": "roundtable",
    "round_table": "roundtable",
    "peer_roundtable": "roundtable",
    "peer_collaborative_roundtable": "roundtable",
    "workshop": "workshop",
    "co_design_workshop": "workshop",
    "engineering_workshop": "workshop",
    "studio": "studio",
    "critique_studio": "studio",
    "design_studio": "studio",
    "symposium": "symposium",
    "research_symposium": "symposium",
    "colloquium": "symposium",
    "tribunal": "tribunal",
    "gatekeeping_tribunal": "tribunal",
    "war_room": "war_room",
    "warroom": "war_room",
    "readiness_war_room": "war_room",
    "forum": "forum",
    "async_forum": "forum",
    "rfc_forum": "forum",
    "editorial_board": "editorial_board",
    "editorial": "editorial_board",
    "encyclopedic_board": "editorial_board",
    "fact_check_board": "editorial_board",
    "collaborative_tool": "workshop",
    "place": "roundtable",
    "arena": "tribunal",
    "medium": "forum",
}


def _slugify(value: str, fallback: str = "custom") -> str:
    cleaned = re.sub(r"[^a-z0-9]+", "_", value.strip().lower()).strip("_")
    return cleaned or fallback


def _infer_medium_category(medium_key: str) -> str:
    tokens = set(medium_key.split("_"))
    if tokens & {"room", "hall", "lab", "desk", "space", "hub", "place", "table", "roundtable"}:
        return "place"
    if tokens & {
        "tool",
        "board",
        "canvas",
        "doc",
        "docs",
        "miro",
        "figma",
        "notebook",
        "workshop",
        "studio",
        "workspace",
    }:
        return "collaborative_tool"
    if tokens & {
        "arena",
        "court",
        "panel",
        "crucible",
        "tribunal",
        "symposium",
        "summit",
        "council",
    }:
        return "arena"
    return "medium"


def resolve_medium_profile(
    medium: str = "roundtable",
    medium_type: str = "auto",
) -> CollaborativeMediumProfile:
    """Resolve a preset or dynamically model any custom collaborative medium/tool/arena/place."""
    raw_type = str(medium_type or "auto").strip()
    norm_type = _slugify(raw_type, "auto")
    if norm_type != "auto" and norm_type not in MEDIUM_CATEGORIES:
        raise ValueError(
            f"Unsupported medium_type '{medium_type}'. Expected 'auto' or one of {MEDIUM_CATEGORIES}."
        )

    raw_medium = str(medium or "roundtable").strip() or "roundtable"
    norm_key = _slugify(raw_medium, "roundtable")
    preset_key = _MEDIUM_ALIASES.get(norm_key)

    if preset_key and preset_key in REVIEW_MEDIA:
        preset = REVIEW_MEDIA[preset_key]
        if norm_type != "auto" and norm_type != preset.category:
            return CollaborativeMediumProfile(
                medium_id=preset.medium_id,
                title=preset.title,
                category=norm_type,
                topology=preset.topology,
                decision_rule=preset.decision_rule,
                facilitation_norm=preset.facilitation_norm,
                rule_ids=preset.rule_ids,
            )
        return preset

    category = norm_type if norm_type != "auto" else _infer_medium_category(norm_key)
    title = (
        raw_medium
        if any(ch.isupper() for ch in raw_medium)
        else raw_medium.replace("_", " ").replace("-", " ").title()
    )

    category_defaults: dict[str, tuple[str, str, str]] = {
        "place": (
            "co_located_deliberation_space",
            "weighted_consensus_with_minority_shield",
            f"Structured multi-discipline turn parity inside {title} with explicit blocker triage.",
        ),
        "collaborative_tool": (
            "shared_artifact_workspace",
            "iterative_co_design_convergence",
            f"Anchor every critique in {title} to concrete artifact changes and owners.",
        ),
        "arena": (
            "dialectical_review_floor",
            "adversarial_evidence_synthesis",
            f"Challenge assumptions in {title} with falsifiable criteria and recap receipts.",
        ),
        "medium": (
            "structured_communication_channel",
            "traceable_written_consensus",
            f"Lead with thesis upfront in {title} and preserve dissenting warnings.",
        ),
    }
    topology, decision_rule, facilitation_norm = category_defaults[category]
    return CollaborativeMediumProfile(
        medium_id=norm_key,
        title=title,
        category=category,
        topology=topology,
        decision_rule=decision_rule,
        facilitation_norm=facilitation_norm,
        rule_ids=GOVERNING_RULE_IDS,
    )


_TOOL_KEYWORDS: frozenset[str] = frozenset(
    {
        "tool",
        "cli",
        "sdk",
        "mcp",
        "api",
        "library",
        "framework",
        "service",
        "platform",
        "server",
        "app",
        "application",
        "module",
        "engine",
        "plugin",
        "package",
        "pipeline",
        "database",
        "compiler",
        "linter",
        "adapter",
        "agent",
        "dashboard",
        "portal",
        "widget",
        "runtime",
        "gateway",
        "proxy",
        "connector",
    }
)
_GOAL_KEYWORDS: frozenset[str] = frozenset(
    {
        "goal",
        "objective",
        "target",
        "milestone",
        "okr",
        "roadmap",
        "launch",
        "ship",
        "migrate",
        "migration",
        "deliver",
        "achieve",
        "reduce",
        "increase",
        "improve",
        "scale",
        "rollout",
        "adopt",
        "adoption",
        "strategy",
        "plan",
        "initiative",
        "program",
        "quarter",
        "q1",
        "q2",
        "q3",
        "q4",
    }
)
_TOPIC_KEYWORDS: frozenset[str] = frozenset(
    {
        "topic",
        "thesis",
        "theory",
        "essay",
        "research",
        "question",
        "debate",
        "policy",
        "ethics",
        "governance",
        "paper",
        "concept",
        "paradigm",
        "methodology",
        "hypothesis",
        "principle",
        "analysis",
        "study",
        "RFC",
        "proposal",
        "tradeoff",
        "comparison",
    }
)
_ENCYCLOPEDIC_KEYWORDS: frozenset[str] = frozenset(
    {
        "encyclopedia",
        "encyclopedic",
        "encyclopedic_article",
        "encyclopedic_entry",
        "headword",
        "lemma",
        "gazetteer",
        "compendium",
        "lexicon",
        "encyclopaedic",
        "\u0435\u043d\u0446\u0438\u043a\u043b\u043e\u043f\u0435\u0434\u0456\u044f",
        "\u0435\u043d\u0446\u0438\u043a\u043b\u043e\u043f\u0435\u0434\u0438\u0447\u043d\u0430",
        "\u0435\u043d\u0446\u0438\u043a\u043b\u043e\u043f\u0435\u0434\u0438\u0447\u043d\u043e\u0457",
        "\u0435\u043d\u0446\u0438\u043a\u043b\u043e\u043f\u0435\u0434\u0438\u0447\u043d\u0438\u0439",
        "\u0441\u0442\u0430\u0442\u0442\u044f",
        "\u0433\u0430\u0441\u043b\u043e",
        "\u0434\u043e\u0432\u0456\u0434\u043a\u043e\u0432\u0430",
    }
)


def infer_target_kind(target: str, target_kind: str = "auto") -> str:
    """Classify target as 'tool', 'topic', 'goal', 'encyclopedic_article', or 'any'."""
    raw_kind = str(target_kind or "auto").strip().lower()
    if raw_kind != "auto":
        norm_kind = _TARGET_KIND_ALIASES.get(raw_kind, raw_kind)
        if norm_kind not in TARGET_KINDS:
            raise ValueError(
                f"Unsupported target_kind '{target_kind}'. Expected 'auto' or one of {TARGET_KINDS}."
            )
        return norm_kind

    tokens = set(re.findall(r"[^\W_]+", str(target or "").lower(), re.UNICODE))
    if not tokens:
        return "any"

    scores = {
        "tool": len(tokens & _TOOL_KEYWORDS),
        "goal": len(tokens & _GOAL_KEYWORDS),
        "topic": len(tokens & {k.lower() for k in _TOPIC_KEYWORDS}),
        "encyclopedic_article": len(tokens & _ENCYCLOPEDIC_KEYWORDS),
    }
    best_kind = max(("tool", "goal", "topic", "encyclopedic_article"), key=lambda k: scores[k])
    if scores[best_kind] == 0:
        return "any"
    top_val = scores[best_kind]
    ties = [k for k, v in scores.items() if v == top_val]
    if len(ties) > 1:
        return "any"
    return best_kind


@dataclass(frozen=True, slots=True)
class DisciplineMember:
    """Single discipline specialist participating on the collaborative review team."""

    member_id: str
    name: str
    discipline: str
    focus: str
    evaluation_criteria: tuple[str, ...]
    default_weight: float

    def to_dict(self) -> dict[str, Any]:
        """Serialize the discipline specialist to a JSON-compatible dictionary."""
        return {
            "member_id": self.member_id,
            "name": self.name,
            "discipline": self.discipline,
            "focus": self.focus,
            "evaluation_criteria": list(self.evaluation_criteria),
            "default_weight": round(float(self.default_weight), 4),
        }

    def to_agent_card(self) -> DebateAgentCard:
        """Convert to an A2A-compatible DebateAgentCard for audited turn recording."""
        return DebateAgentCard(
            agent_id=self.member_id,
            name=self.name,
            role=self.discipline.lower().replace(" ", "_"),
            capabilities=self.evaluation_criteria,
            layer_focus=self.focus,
            epistemic_stance="collaborative_rigorous",
        )


_DEFAULT_ROSTERS: dict[str, tuple[DisciplineMember, ...]] = {
    "tool": (
        DisciplineMember(
            member_id="disc-architecture",
            name="Systems Architecture Lead",
            discipline="Systems Architecture",
            focus="Modularity, contract boundaries, dependency hygiene, and extensibility",
            evaluation_criteria=("interface_clarity", "coupling", "extensibility"),
            default_weight=0.22,
        ),
        DisciplineMember(
            member_id="disc-security",
            name="Security & Boundaries Specialist",
            discipline="Security & Boundaries",
            focus="Trust boundaries, input validation, least privilege, and CWE exposure",
            evaluation_criteria=("auth_and_isolation", "input_sanitization", "secret_hygiene"),
            default_weight=0.22,
        ),
        DisciplineMember(
            member_id="disc-ergonomics",
            name="Developer & UX Ergonomics Lead",
            discipline="Developer/UX Ergonomics",
            focus="API ergonomics, defaults, error diagnostics, and cognitive load",
            evaluation_criteria=("usability", "error_clarity", "onboarding_speed"),
            default_weight=0.18,
        ),
        DisciplineMember(
            member_id="disc-performance",
            name="Performance & Reliability Engineer",
            discipline="Performance & Reliability",
            focus="Latency budgets, failure isolation, resource bounds, and observability",
            evaluation_criteria=("latency_and_scale", "fault_tolerance", "telemetry"),
            default_weight=0.19,
        ),
        DisciplineMember(
            member_id="disc-qa",
            name="Verification & QA Architect",
            discipline="Verification & QA",
            focus="Testability, deterministic contracts, regression coverage, and edge cases",
            evaluation_criteria=("test_coverage", "determinism", "edge_case_guard"),
            default_weight=0.19,
        ),
    ),
    "topic": (
        DisciplineMember(
            member_id="disc-theory",
            name="First-Principles Theorist",
            discipline="First-Principles Theory",
            focus="Definitional precision, logical coherence, and foundational axioms",
            evaluation_criteria=("conceptual_clarity", "logical_soundness", "scope_bounds"),
            default_weight=0.21,
        ),
        DisciplineMember(
            member_id="disc-methodology",
            name="Empirical Methodology Reviewer",
            discipline="Empirical Methodology",
            focus="Evidence quality, falsifiability, baselines, and measurement validity",
            evaluation_criteria=("evidence_rigor", "falsifiability", "reproducibility"),
            default_weight=0.22,
        ),
        DisciplineMember(
            member_id="disc-counter",
            name="Adversarial Counter-Analyst",
            discipline="Adversarial Counter-Analysis",
            focus="Counter-examples, hidden premises, failure modes, and steelman objections",
            evaluation_criteria=("counter_evidence", "premise_stress_test", "edge_conditions"),
            default_weight=0.21,
        ),
        DisciplineMember(
            member_id="disc-synthesis",
            name="Applied Systems Synthesizer",
            discipline="Applied Systems Synthesis",
            focus="Practical implications, cross-domain transfer, and operational trade-offs",
            evaluation_criteria=("practical_utility", "systems_fit", "tradeoff_balance"),
            default_weight=0.19,
        ),
        DisciplineMember(
            member_id="disc-clarity",
            name="Clarity & Communication Editor",
            discipline="Clarity & Communication",
            focus="Audience alignment, narrative structure, terminology consistency, and conciseness",
            evaluation_criteria=("readability", "term_consistency", "actionable_framing"),
            default_weight=0.17,
        ),
    ),
    "goal": (
        DisciplineMember(
            member_id="disc-economics",
            name="Strategic Value & Economics Lead",
            discipline="Strategic Value & Economics",
            focus="ROI, opportunity cost, resource allocation, and strategic alignment",
            evaluation_criteria=("value_leverage", "cost_discipline", "strategic_fit"),
            default_weight=0.21,
        ),
        DisciplineMember(
            member_id="disc-feasibility",
            name="Execution & Feasibility Lead",
            discipline="Execution & Feasibility",
            focus="Critical path, dependency readiness, staffing realism, and delivery sequencing",
            evaluation_criteria=("execution_realism", "dependency_readiness", "milestone_pacing"),
            default_weight=0.21,
        ),
        DisciplineMember(
            member_id="disc-risk",
            name="Risk & Pre-Mortem Governor",
            discipline="Risk & Pre-Mortem Governance",
            focus="One-way-door hazards, compliance gates, rollback plans, and kill criteria",
            evaluation_criteria=("reversibility", "kill_criteria", "governance_controls"),
            default_weight=0.21,
        ),
        DisciplineMember(
            member_id="disc-operations",
            name="Operations & Scalability Lead",
            discipline="Operations & Scalability",
            focus="Runbooks, support load, organizational handoffs, and sustained throughput",
            evaluation_criteria=("operational_burden", "scalability", "handoff_clarity"),
            default_weight=0.18,
        ),
        DisciplineMember(
            member_id="disc-telemetry",
            name="Outcomes & Telemetry Architect",
            discipline="Measurable Outcomes & Telemetry",
            focus="Leading indicators, baseline metrics, instrumentation, and feedback loops",
            evaluation_criteria=("metric_precision", "observability", "feedback_cadence"),
            default_weight=0.19,
        ),
    ),
    "encyclopedic_article": (
        DisciplineMember(
            member_id="disc-scholar",
            name="Subject-Matter Scholar",
            discipline="Subject-Matter Scholarship",
            focus="Domain accuracy, definitional precision, scope boundaries, and scholarly consensus",
            evaluation_criteria=("domain_accuracy", "definitional_precision", "scope_completeness"),
            default_weight=0.22,
        ),
        DisciplineMember(
            member_id="disc-fact-verifier",
            name="Primary-Source Fact Verifier",
            discipline="Primary-Source Verification",
            focus="Chronological accuracy, named-entity verification, and primary-source corroboration",
            evaluation_criteria=(
                "primary_source_grounding",
                "chronology_accuracy",
                "claim_verifiability",
            ),
            default_weight=0.22,
        ),
        DisciplineMember(
            member_id="disc-style-taxonomy",
            name="Encyclopedic Style & Taxonomy Editor",
            discipline="Encyclopedic Style & Taxonomy",
            focus="Genus-differentia lead structure, controlled taxonomy, and reference formatting",
            evaluation_criteria=("taxonomy_fit", "reference_style", "structural_clarity"),
            default_weight=0.19,
        ),
        DisciplineMember(
            member_id="disc-bibliography",
            name="Bibliographic & Citation Auditor",
            discipline="Bibliographic & Citation Audit",
            focus="Citation provenance, archival stability, authoritative references, and attribution",
            evaluation_criteria=(
                "citation_completeness",
                "source_authority",
                "attribution_traceability",
            ),
            default_weight=0.18,
        ),
        DisciplineMember(
            member_id="disc-neutrality",
            name="Epistemic Neutrality & Logic Arbiter",
            discipline="Epistemic Neutrality & Logic",
            focus="Impersonal third-person register, balance of viewpoints, and zero promotional framing",
            evaluation_criteria=("neutral_register", "logical_consistency", "bias_absence"),
            default_weight=0.19,
        ),
    ),
    "any": (
        DisciplineMember(
            member_id="disc-systems",
            name="Systems & Architecture Reviewer",
            discipline="Systems & Architecture",
            focus="Structural coherence, component boundaries, and long-term maintainability",
            evaluation_criteria=("structural_coherence", "modularity", "adaptability"),
            default_weight=0.21,
        ),
        DisciplineMember(
            member_id="disc-rigor",
            name="Domain Rigor & Logic Analyst",
            discipline="Domain Rigor & Logic",
            focus="Reasoning soundness, domain accuracy, and explicit assumptions",
            evaluation_criteria=("logical_soundness", "domain_accuracy", "assumption_clarity"),
            default_weight=0.20,
        ),
        DisciplineMember(
            member_id="disc-risk-sec",
            name="Risk & Security Sentinel",
            discipline="Risk & Security",
            focus="Failure modes, trust boundaries, safety invariants, and blast radius",
            evaluation_criteria=("risk_mitigation", "boundary_safety", "rollback_readiness"),
            default_weight=0.21,
        ),
        DisciplineMember(
            member_id="disc-human",
            name="Human Factors & Communication Lead",
            discipline="Human Factors & Communication",
            focus="Clarity, stakeholder ergonomics, adoption friction, and shared vocabulary",
            evaluation_criteria=("clarity", "ergonomics", "adoption_readiness"),
            default_weight=0.19,
        ),
        DisciplineMember(
            member_id="disc-verify",
            name="Empirical Verification Lead",
            discipline="Empirical Verification",
            focus="Evidence sufficiency, acceptance tests, telemetry, and falsifiable criteria",
            evaluation_criteria=("evidence_sufficiency", "verifiability", "regression_guard"),
            default_weight=0.19,
        ),
    ),
}


def _normalize_discipline_specs(
    target: str,
    target_kind: str = "auto",
    disciplines: Sequence[str | Mapping[str, Any]] | None = None,
) -> tuple[tuple[DisciplineMember, ...], dict[str, dict[str, Any]]]:
    eff_kind = infer_target_kind(target, target_kind)
    if disciplines is None:
        return _DEFAULT_ROSTERS[eff_kind], {}

    items = list(disciplines)
    if len(items) < 2 or len(items) > 12:
        raise ValueError(
            f"Custom disciplines must contain between 2 and 12 items (got {len(items)})."
        )

    members: list[DisciplineMember] = []
    overrides: dict[str, dict[str, Any]] = {}
    seen_ids: set[str] = set()
    equal_weight = round(1.0 / len(items), 4)

    for idx, raw in enumerate(items):
        if isinstance(raw, str):
            disc_name = raw.strip() or f"Discipline {idx + 1}"
            base_id = f"disc-{_slugify(disc_name, f'd{idx + 1}')}"
            member_id = base_id if base_id not in seen_ids else f"{base_id}-{idx + 1}"
            seen_ids.add(member_id)
            members.append(
                DisciplineMember(
                    member_id=member_id,
                    name=f"{disc_name} Specialist",
                    discipline=disc_name,
                    focus=f"Evaluate {disc_name} rigor, trade-offs, and failure modes for {target}",
                    evaluation_criteria=(
                        f"{_slugify(disc_name, 'domain')}_rigor",
                        "risk_and_boundaries",
                        "actionable_readiness",
                    ),
                    default_weight=equal_weight,
                )
            )
            continue

        if not isinstance(raw, Mapping):
            raise TypeError("Each custom discipline must be a string or a mapping.")

        disc_name = str(raw.get("discipline") or raw.get("name") or f"Discipline {idx + 1}").strip()
        spec_name = str(raw.get("name") or f"{disc_name} Specialist").strip()
        base_id = str(raw.get("member_id") or f"disc-{_slugify(disc_name, f'd{idx + 1}')}").strip()
        member_id = base_id if base_id not in seen_ids else f"{base_id}-{idx + 1}"
        seen_ids.add(member_id)

        focus = str(
            raw.get("focus")
            or f"Evaluate {disc_name} soundness, boundaries, and operational readiness for {target}"
        ).strip()
        raw_crit = raw.get("evaluation_criteria") or raw.get("criteria") or ()
        if isinstance(raw_crit, str):
            criteria = tuple(c.strip() for c in raw_crit.split(",") if c.strip())
        else:
            criteria = tuple(str(c).strip() for c in raw_crit if str(c).strip())
        if not criteria:
            criteria = (
                f"{_slugify(disc_name, 'domain')}_rigor",
                "risk_and_boundaries",
                "actionable_readiness",
            )

        raw_weight = raw.get("weight", raw.get("default_weight", equal_weight))
        weight = max(0.01, float(raw_weight))
        members.append(
            DisciplineMember(
                member_id=member_id,
                name=spec_name,
                discipline=disc_name,
                focus=focus,
                evaluation_criteria=criteria,
                default_weight=weight,
            )
        )

        seed: dict[str, Any] = {}
        if "score" in raw and raw["score"] is not None:
            seed["score"] = max(0.0, min(10.0, float(raw["score"])))
        for list_key in ("strengths", "risks", "recommendations"):
            if list_key in raw and raw[list_key] is not None:
                val = raw[list_key]
                if isinstance(val, str):
                    seed[list_key] = [val.strip()] if val.strip() else []
                else:
                    seed[list_key] = [str(x).strip() for x in val if str(x).strip()]
        if raw.get("severity"):
            seed["severity"] = str(raw["severity"]).strip().lower()
        if seed:
            overrides[member_id] = seed

    total_w = sum(m.default_weight for m in members) or 1.0
    normalized_members = tuple(
        DisciplineMember(
            member_id=m.member_id,
            name=m.name,
            discipline=m.discipline,
            focus=m.focus,
            evaluation_criteria=m.evaluation_criteria,
            default_weight=round(m.default_weight / total_w, 4),
        )
        for m in members
    )
    return normalized_members, overrides


def compose_discipline_team(
    target: str,
    target_kind: str = "auto",
    disciplines: Sequence[str | Mapping[str, Any]] | None = None,
) -> tuple[DisciplineMember, ...]:
    """Compose a 2..12 member multi-discipline review team tailored to the target."""
    members, _ = _normalize_discipline_specs(
        target, target_kind=target_kind, disciplines=disciplines
    )
    return members


def _resolve_governing_rules(rule_ids: Sequence[str] = GOVERNING_RULE_IDS) -> list[dict[str, Any]]:
    resolved: list[dict[str, Any]] = []
    for rid in rule_ids:
        fb = _FALLBACK_RULES.get(rid, {})
        rule = get_rule(rid)
        if rule is not None:
            resolved.append(
                {
                    "rule_id": rule.rule_id,
                    "title": rule.title,
                    "tradition": rule.tradition,
                    "arena": rule.arena,
                    "severity": rule.severity,
                    "principle": rule.principle,
                    "wire_invariant": rule.wire_invariant,
                }
            )
        else:
            resolved.append(
                {
                    "rule_id": rid,
                    "title": fb.get("title", rid),
                    "tradition": fb.get("tradition", "COMMUNICATION_SCIENCE_AXIOMS"),
                    "arena": fb.get("arena", "group_deliberation"),
                    "severity": fb.get("severity", "high"),
                    "principle": fb.get("principle", ""),
                    "wire_invariant": fb.get("wire_invariant", ""),
                }
            )
    return resolved


def build_review_team_charter(
    target: str,
    *,
    medium: str = "roundtable",
    medium_type: str = "auto",
    target_kind: str = "auto",
    disciplines: Sequence[str | Mapping[str, Any]] | None = None,
    brief: str = "",
    aspects: Sequence[str] = (),
) -> dict[str, Any]:
    """Build the 'Become' charter for a collaborative multi-discipline review team."""
    clean_target = str(target or "").strip()
    if not clean_target:
        raise ValueError("target must be a non-empty string.")

    medium_profile = resolve_medium_profile(medium=medium, medium_type=medium_type)
    eff_kind = infer_target_kind(clean_target, target_kind=target_kind)
    members = compose_discipline_team(
        clean_target,
        target_kind=eff_kind,
        disciplines=disciplines,
    )
    clean_brief = str(brief or "").strip()
    clean_aspects = [str(a).strip() for a in aspects if str(a).strip()]
    pinned_terms = pin_motion_terms(clean_target, [clean_brief, *clean_aspects])
    governing_rules = _resolve_governing_rules(medium_profile.rule_ids)

    identity = (
        f"A collaborative multi-discipline {medium_profile.title} "
        f"({medium_profile.category}) review team for {clean_target} ({eff_kind})"
    )

    aspect_note = f" Aspects in scope: {', '.join(clean_aspects)}." if clean_aspects else ""
    brief_note = f" Context brief: {clean_brief}." if clean_brief else ""
    subagent_prompts: list[dict[str, Any]] = []
    for m in members:
        prompt = (
            f"You are {m.name} ({m.discipline}) serving in a {medium_profile.title} "
            f"({medium_profile.category}) reviewing '{clean_target}' (target_kind={eff_kind}). "
            f"Focus exclusively on: {m.focus}. Evaluate criteria: {', '.join(m.evaluation_criteria)}."
            f"{brief_note}{aspect_note} "
            f"Anchor terminology to pinned terms {pinned_terms[:10]}. "
            f"Deliver an independent blind assessment first (SOC-009), state your thesis upfront "
            f"with concrete examples (COMM-036), recap peer points before rebuttal (COMM-007), "
            f"use adult-to-adult non-coercive language (COMM-003), and return score (0-10), "
            f"strengths, risks, and prioritized recommendations."
        )
        subagent_prompts.append(
            {
                "member_id": m.member_id,
                "name": m.name,
                "discipline": m.discipline,
                "focus": m.focus,
                "evaluation_criteria": list(m.evaluation_criteria),
                "weight": m.default_weight,
                "prompt": prompt,
            }
        )

    wire_protocol = {
        "wire_format": "@turn <id> <speaker> <ACT>-><target> | C:<claim> | D:<data_ref> | W:<warrant>",
        "stages": [
            "charter",
            "blind_assessment",
            "cross_pollination",
            "collaborative_synthesis",
        ],
        "speech_acts": ["ruling", "propose", "cross_exam", "rebut", "synthesize"],
        "invariants": {
            "blind_precommit": "SOC-009",
            "recap_before_rebuttal": "COMM-007",
            "minority_dissent_shield": "SOC-007",
            "non_coercion": "COMM-003",
            "thesis_upfront": "COMM-036",
        },
    }

    charter_payload = {
        "identity": identity,
        "medium_profile": medium_profile.to_dict(),
        "target_profile": {
            "target": clean_target,
            "target_kind": eff_kind,
            "brief": clean_brief,
            "aspects": clean_aspects,
        },
        "pinned_terms": pinned_terms,
        "governing_rules": governing_rules,
        "team_roster": [m.to_dict() for m in members],
        "subagent_prompts": subagent_prompts,
        "wire_protocol": wire_protocol,
    }
    charter_payload["markdown_charter"] = _render_charter_markdown(charter_payload)
    return charter_payload


def _render_charter_markdown(charter: Mapping[str, Any]) -> str:
    mp = charter.get("medium_profile", {})
    tp = charter.get("target_profile", {})
    lines = [
        f"# Collaborative Review Team Charter: {tp.get('target', '')}",
        "",
        f"**Identity:** {charter.get('identity', '')}",
        f"**Medium:** {mp.get('title', '')} (`{mp.get('medium_id', '')}`, category=`{mp.get('category', '')}`)",
        f"**Topology & Decision Rule:** `{mp.get('topology', '')}` / `{mp.get('decision_rule', '')}`",
        f"**Facilitation Norm:** {mp.get('facilitation_norm', '')}",
        f"**Target Kind:** `{tp.get('target_kind', 'any')}`",
    ]
    if tp.get("brief"):
        lines.append(f"**Brief:** {tp['brief']}")
    if tp.get("aspects"):
        lines.append(f"**Aspects:** {', '.join(str(a) for a in tp['aspects'])}")
    pinned = charter.get("pinned_terms", [])
    if pinned:
        lines.append(f"**Pinned Terms:** {', '.join(f'`{t}`' for t in pinned[:15])}")
    lines.extend(
        [
            "",
            "## Team Roster",
            "",
            "| Member | Discipline | Weight | Focus |",
            "| --- | --- | ---: | --- |",
        ]
    )
    for m in charter.get("team_roster", []):
        lines.append(
            f"| {m.get('name', '')} | {m.get('discipline', '')} | {float(m.get('default_weight', 0.0)):.2f} | {m.get('focus', '')} |"
        )
    lines.extend(["", "## Governing Rules", ""])
    for r in charter.get("governing_rules", []):
        lines.append(
            f"- **{r.get('rule_id', '')}** ({r.get('severity', 'high')}): {r.get('title', '')} — {r.get('principle', '')}"
        )
    return "\n".join(lines)


_CRITICAL_RISK_TOKENS: tuple[str, ...] = (
    "rce",
    "remote code execution",
    "unauthenticated",
    "hardcoded secret",
    "sql injection",
    "command injection",
    "no rollback",
    "data loss",
    "cwe-",
    "critical",
    "plaintext password",
    "bypass",
)
_ELEVATED_RISK_TOKENS: tuple[str, ...] = (
    "no auth",
    "missing test",
    "untested",
    "single point of failure",
    "latency",
    "bottleneck",
    "ambiguous",
    "coupling",
    "tightly coupled",
    "no telemetry",
    "missing metrics",
    "risk",
    "blocker",
    "vulnerability",
)
_POSITIVE_SIGNALS: tuple[str, ...] = (
    "tested",
    "rollback",
    "modular",
    "zero-dependency",
    "deterministic",
    "typed",
    "audited",
    "isolated",
    "benchmarked",
    "documented",
    "sandboxed",
)


def _deterministic_specialist_seed(
    member: DisciplineMember,
    target: str,
    target_kind: str,
    brief: str,
    aspects: Sequence[str],
    override: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Generate a domain-specific baseline assessment, honoring any explicit custom seed."""
    combined_lower = f"{target} {brief} {' '.join(aspects)}".lower()
    disc_lower = member.discipline.lower()
    crit_label = (
        member.evaluation_criteria[0].replace("_", " ")
        if member.evaluation_criteria
        else "domain rigor"
    )

    base_score = 7.4
    pos_hits = sum(1 for tok in _POSITIVE_SIGNALS if tok in combined_lower)
    elevated_hits = sum(1 for tok in _ELEVATED_RISK_TOKENS if tok in combined_lower)
    crit_hits = sum(1 for tok in _CRITICAL_RISK_TOKENS if tok in combined_lower)

    base_score += min(1.2, pos_hits * 0.35)
    base_score -= min(2.0, elevated_hits * 0.45)

    is_security_or_risk = any(
        k in disc_lower for k in ("security", "risk", "counter", "qa", "verification")
    )
    if crit_hits > 0:
        base_score -= min(4.2, crit_hits * (1.8 if is_security_or_risk else 1.1))

    if aspects:
        aspect_phrase = ", ".join(aspects[:2])
        strength = f"{member.discipline} validates {crit_label} alignment across '{target}' ({aspect_phrase})."
    else:
        strength = f"{member.discipline} confirms clear {crit_label} framing for '{target}' ({target_kind})."

    if crit_hits > 0 and is_security_or_risk:
        risk = (
            f"Critical {member.discipline} exposure detected in '{target}': "
            f"unmitigated boundary or safety gap requires remediation before release."
        )
        rec = f"Eliminate critical {member.discipline} hazard in '{target}' with automated verification gates."
        severity = "critical"
    elif elevated_hits > 0 or base_score < 7.5:
        risk = f"{member.discipline} notes unverified assumptions on {crit_label} for '{target}' under stress."
        rec = f"Add measurable acceptance criteria and guardrails for {crit_label} in '{target}'."
        severity = "high" if base_score < 6.0 else "medium"
    else:
        risk = f"Monitor {crit_label} drift as '{target}' scales beyond initial scope."
        rec = f"Maintain periodic {member.discipline} checks and baseline telemetry for '{target}'."
        severity = "low"

    seed: dict[str, Any] = {
        "score": round(max(1.0, min(9.8, base_score)), 2),
        "strengths": [strength],
        "risks": [risk],
        "recommendations": [rec],
        "severity": severity,
    }

    if override:
        if "score" in override:
            seed["score"] = round(float(override["score"]), 2)
        if override.get("strengths"):
            seed["strengths"] = list(override["strengths"])
        if override.get("risks"):
            seed["risks"] = list(override["risks"])
        if override.get("recommendations"):
            seed["recommendations"] = list(override["recommendations"])
        score_val = float(seed["score"])
        if override.get("severity"):
            seed["severity"] = str(override["severity"]).lower()
        elif score_val < 4.5:
            seed["severity"] = "critical"
        elif score_val < 6.5:
            seed["severity"] = "high"
        elif score_val < 8.0:
            seed["severity"] = "medium"
        else:
            seed["severity"] = "low"

    return seed


def _extract_list_field(meta: Mapping[str, Any], key: str, fallback: list[str]) -> list[str]:
    if key not in meta or meta[key] is None:
        return fallback
    val = meta[key]
    if isinstance(val, str):
        return [val.strip()] if val.strip() else fallback
    if isinstance(val, Sequence):
        cleaned = [str(item).strip() for item in val if str(item).strip()]
        return cleaned or fallback
    return fallback


def _trim_cross_exam_question(text: str, pinned_term: str) -> str:
    """Ensure deterministic Pozner-Dodd cross-exam questions stay <= 22 words and end with '?'."""
    clean = " ".join(text.replace("?", "").split()).strip(" .;,:")
    words = clean.split()
    if len(words) > 20:
        clean = " ".join(words[:20])
    if pinned_term and pinned_term.lower() not in clean.lower():
        clean_words = clean.split()[:16]
        clean = f"{' '.join(clean_words)} on {pinned_term}"
    return f"{clean}?"


def _assessment_status(score: float, severity: str) -> str:
    if severity == "critical" or score < 4.5:
        return "critical"
    if severity == "high" or score < 7.5:
        return "conditional"
    return "strong"


def _compute_wire_stats(turns: Sequence[DebateTurn]) -> dict[str, Any]:
    raw_chars = sum(len(t.content) for t in turns)
    wire_chars = sum(len(t.compressed_wire) for t in turns)
    raw_tokens_est = sum(max(1, (len(t.content) + 3) // 4) for t in turns) if turns else 0
    wire_tokens_est = sum(max(1, (len(t.compressed_wire) + 3) // 4) for t in turns) if turns else 0
    savings_pct = (
        round(max(0.0, ((raw_tokens_est - wire_tokens_est) / raw_tokens_est) * 100.0), 2)
        if raw_tokens_est > 0
        else 0.0
    )
    return {
        "turn_count": len(turns),
        "raw_chars": raw_chars,
        "wire_chars": wire_chars,
        "raw_tokens_est": raw_tokens_est,
        "wire_tokens_est": wire_tokens_est,
        "savings_pct": savings_pct,
    }


def _build_mcda_options(assessments: Sequence[Mapping[str, Any]]) -> list[dict[str, Any]]:
    gate_specs = (
        ("READY", "Proceed Now (Ready)", 1.0),
        ("READY_WITH_REVISIONS", "Proceed With Targeted Revisions", 1.5),
        ("NEEDS_REDESIGN", "Redesign Before Proceeding", 2.0),
        ("BLOCKED", "Hold / Blocked Pending Remediation", 2.5),
    )
    options: list[dict[str, Any]] = []
    for gate_id, gate_name, complexity in gate_specs:
        scores: dict[str, float] = {}
        for item in assessments:
            mid = str(item["member_id"])
            sc = float(item["score"])
            sev = str(item["severity"])
            if gate_id == "READY":
                val = sc if sev not in {"critical", "high"} else max(1.0, sc - 2.5)
            elif gate_id == "READY_WITH_REVISIONS":
                val = 8.6 if 5.5 <= sc < 8.5 else (7.8 if sc >= 8.5 else max(2.5, sc + 1.0))
            elif gate_id == "NEEDS_REDESIGN":
                val = 8.2 if 3.5 <= sc < 6.0 else max(2.0, 10.0 - abs(sc - 4.5))
            else:
                val = 9.4 if (sev == "critical" or sc < 4.5) else max(1.0, 10.0 - sc)
            scores[mid] = round(val, 2)
        options.append({"name": gate_name, "scores": scores, "complexity": complexity})
    return options


class CollaborativeReviewTeam:
    """Multi-discipline collaborative review engine backed by Dung AF, MCDA, and R-1 audit."""

    def __init__(self, *, semantics: str = "grounded") -> None:
        self.semantics = semantics

    def run(
        self,
        target: str,
        *,
        medium: str = "roundtable",
        medium_type: str = "auto",
        target_kind: str = "auto",
        disciplines: Sequence[str | Mapping[str, Any]] | None = None,
        brief: str = "",
        aspects: Sequence[str] = (),
        mode: str = "both",
        agent_callback: AgentTurnCallback | None = None,
        include_charter: bool = True,
    ) -> dict[str, Any]:
        """Execute charter generation and/or 4-stage multi-discipline collaborative review."""
        clean_target = str(target or "").strip()
        if not clean_target:
            raise ValueError("target must be a non-empty string.")

        eff_mode = str(mode or "both").strip().lower()
        if eff_mode not in {"both", "run", "charter"}:
            raise ValueError(f"Unsupported mode '{mode}'. Expected 'both', 'run', or 'charter'.")

        medium_profile = resolve_medium_profile(medium=medium, medium_type=medium_type)
        eff_kind = infer_target_kind(clean_target, target_kind=target_kind)
        members, overrides = _normalize_discipline_specs(
            clean_target, target_kind=eff_kind, disciplines=disciplines
        )
        clean_brief = str(brief or "").strip()
        clean_aspects = [str(a).strip() for a in aspects if str(a).strip()]

        charter = build_review_team_charter(
            clean_target,
            medium=medium,
            medium_type=medium_type,
            target_kind=eff_kind,
            disciplines=disciplines,
            brief=clean_brief,
            aspects=clean_aspects,
        )

        if eff_mode == "charter":
            charter_digest_payload = json.dumps(
                charter, sort_keys=True, separators=(",", ":"), ensure_ascii=False
            )
            receipt = hashlib.sha256(charter_digest_payload.encode("utf-8")).hexdigest()
            return {
                "ok": True,
                "mode": "charter",
                "status": "CHARTER_READY",
                "verdict": "CHARTER_READY",
                "identity": charter["identity"],
                "medium": medium_profile.to_dict(),
                "target": charter["target_profile"],
                "team": charter["team_roster"],
                "charter": charter,
                "receipt_sha256": receipt,
            }

        pinned_terms = list(charter["pinned_terms"])
        member_terms = [m.discipline for m in members] + [m.member_id for m in members]
        turns: list[DebateTurn] = []
        points_of_order: list[dict[str, Any]] = []
        dung_nodes: list[dict[str, Any]] = [
            {
                "id": "target_ready",
                "author": "Collaborative Team Facilitator",
                "stance": "READY",
                "claim": f"Target '{clean_target}' meets multi-discipline readiness bar.",
                "evidence_weight": 0.80,
                "value_rank": 0.6,
                "is_minority": False,
            }
        ]
        dung_edges: list[dict[str, Any]] = []

        facilitator_card = DebateAgentCard(
            agent_id="rt-facilitator",
            name="Collaborative Team Facilitator",
            role="facilitator",
            capabilities=("charter_pinning", "recap_enforcement", "synthesis"),
            layer_focus=medium_profile.title,
            epistemic_stance="neutral_facilitator",
        )

        # Stage 0: Charter & Procedural Term Pinning
        stage0_content = (
            f"Charter for '{clean_target}' ({eff_kind}) in {medium_profile.title} "
            f"[{medium_profile.category}]: active rules {', '.join(medium_profile.rule_ids)}; "
            f"pinned terms={pinned_terms[:10]}; blind assessments precede cross-pollination."
        )
        _record_audited_turn(
            turns,
            points_of_order,
            motion=clean_target,
            round_num=0,
            stage="charter",
            card=facilitator_card,
            speech_act=SpeechAct.RULING,
            content=stage0_content,
            evidence_refs=("rostra:review_team_charter", *medium_profile.rule_ids),
            pinned_terms=pinned_terms,
            target_terms=member_terms,
        )

        # Stage 1: Blind Assessment (SOC-009)
        assessments: list[dict[str, Any]] = []
        blocker_nodes: list[dict[str, Any]] = []
        for idx, member in enumerate(members):
            card = member.to_agent_card()
            seed = _deterministic_specialist_seed(
                member,
                clean_target,
                eff_kind,
                clean_brief,
                clean_aspects,
                override=overrides.get(member.member_id),
            )
            default_content = (
                f"[{member.discipline}] Review of '{clean_target}': score {seed['score']:.1f}/10. "
                f"Strength: {seed['strengths'][0]} Risk: {seed['risks'][0]}"
            )
            prompt = charter["subagent_prompts"][idx]["prompt"]
            context = {
                "stage": "blind_assessment",
                "target": clean_target,
                "target_kind": eff_kind,
                "brief": clean_brief,
                "aspects": clean_aspects,
                "medium": medium_profile.to_dict(),
                "member": member.to_dict(),
                "pinned_terms": pinned_terms,
                "blind_mode": True,
            }
            content, act, targets, ev_refs, meta = _invoke_agent_turn(
                agent_callback,
                stage="blind_assessment",
                card=card,
                prompt=prompt,
                context=context,
                default_content=default_content,
                default_act=SpeechAct.PROPOSE,
                default_targets=("target_ready",),
                default_evidence=(f"discipline:{member.member_id}",),
            )

            raw_score = meta.get("score", seed["score"])
            try:
                score = round(max(0.0, min(10.0, float(raw_score))), 2)
            except (TypeError, ValueError):
                score = float(seed["score"])

            strengths = _extract_list_field(meta, "strengths", list(seed["strengths"]))
            risks = _extract_list_field(meta, "risks", list(seed["risks"]))
            recommendations = _extract_list_field(
                meta, "recommendations", list(seed["recommendations"])
            )
            severity = str(meta.get("severity", seed["severity"])).strip().lower()
            if severity not in {"critical", "high", "medium", "low"}:
                severity = "critical" if score < 4.5 else ("high" if score < 6.5 else "medium")

            prop_id = f"PROP-{member.member_id}"
            claim = ToulminClaim(
                claim_id=prop_id,
                claim=f"{member.discipline} scores '{clean_target}' at {score:.1f}/10",
                grounds=tuple(strengths[:2]),
                warrant=f"{member.discipline} criteria ({', '.join(member.evaluation_criteria)})",
                falsifier=risks[0],
                author=member.name,
                confidence=round(max(0.1, min(1.0, score / 10.0)), 4),
            )
            turn, struck = _record_audited_turn(
                turns,
                points_of_order,
                motion=clean_target,
                round_num=1,
                stage="blind_assessment",
                card=card,
                speech_act=act,
                content=content,
                claims=(claim,),
                targets=targets,
                evidence_refs=ev_refs,
                pinned_terms=pinned_terms,
                target_terms=(member.discipline, *member.evaluation_criteria),
                recap_target=str(meta.get("recap_target", "")),
                require_recap=bool(meta.get("require_recap", False)),
            )

            ev_weight = round(max(0.45, min(0.98, 0.55 + (score / 25.0))), 4)
            dung_nodes.append(
                {
                    "id": prop_id,
                    "author": member.name,
                    "stance": "READY" if score >= 7.0 else "REVISE",
                    "claim": content,
                    "evidence_weight": ev_weight,
                    "value_rank": round(member.default_weight * 5.0, 4),
                    "is_minority": False,
                }
            )
            if struck:
                po_id = f"PO-Strike-{prop_id}"
                dung_nodes.append(
                    {
                        "id": po_id,
                        "author": "Floor Parliamentarian",
                        "stance": "PROCEDURAL",
                        "claim": "Point of Order strike",
                        "evidence_weight": 1.0,
                        "value_rank": 1.0,
                        "is_minority": False,
                    }
                )
                dung_edges.append({"source": po_id, "target": prop_id, "relation": "attack"})
            elif score >= 7.0 and severity not in {"critical", "high"}:
                dung_edges.append(
                    {"source": prop_id, "target": "target_ready", "relation": "support"}
                )

            if severity in {"critical", "high"} or score < 6.0:
                blk_id = f"BLK-{member.member_id}"
                blk_weight = 0.96 if severity == "critical" else 0.88
                blocker_entry = {
                    "id": blk_id,
                    "member_id": member.member_id,
                    "discipline": member.discipline,
                    "author": member.name,
                    "severity": "critical" if (severity == "critical" or score < 4.5) else "high",
                    "risk": risks[0],
                    "score": score,
                }
                blocker_nodes.append(blocker_entry)
                dung_nodes.append(
                    {
                        "id": blk_id,
                        "author": member.name,
                        "stance": "BLOCK" if blocker_entry["severity"] == "critical" else "REVISE",
                        "claim": risks[0],
                        "evidence_weight": blk_weight,
                        "value_rank": 1.0,
                        "is_minority": True,
                    }
                )
                if not struck:
                    dung_edges.append(
                        {"source": blk_id, "target": "target_ready", "relation": "attack"}
                    )

            assessments.append(
                {
                    "member_id": member.member_id,
                    "name": member.name,
                    "discipline": member.discipline,
                    "focus": member.focus,
                    "weight": member.default_weight,
                    "score": score,
                    "status": _assessment_status(score, severity),
                    "severity": severity,
                    "strengths": strengths,
                    "risks": risks,
                    "recommendations": recommendations,
                    "evidence_refs": list(ev_refs),
                    "summary": content,
                    "turn_id": turn.turn_id,
                    "struck": struck,
                }
            )

        # Stage 2: Cross-Pollination (CROSS_EXAM & REBUT with Closed-Loop Recap Receipt)
        cross_discipline_synergies: list[dict[str, Any]] = []
        unresolved_tensions: list[dict[str, Any]] = []
        sorted_by_score = sorted(assessments, key=lambda a: float(a["score"]))
        lowest_a = sorted_by_score[0]
        highest_a = sorted_by_score[-1]
        pin_anchor = pinned_terms[0] if pinned_terms else clean_target

        # 2a. Tension cross-examination when divergence or elevated risks exist
        if len(assessments) >= 2:
            challenger_member = next(m for m in members if m.member_id == lowest_a["member_id"])
            responder_member = next(m for m in members if m.member_id == highest_a["member_id"])
            raw_q = f"Does {clean_target} resolve {lowest_a['discipline']} risk on {pin_anchor}?"
            default_q = _trim_cross_exam_question(raw_q, pin_anchor)
            q_content, q_act, q_tgts, q_ev, q_meta = _invoke_agent_turn(
                agent_callback,
                stage="cross_pollination",
                card=challenger_member.to_agent_card(),
                prompt=(
                    f"Ask one closed-ended Pozner-Dodd question (<=22 words) to "
                    f"{responder_member.discipline} about '{lowest_a['risks'][0]}'."
                ),
                context={
                    "stage": "cross_pollination",
                    "substage": "cross_exam",
                    "target": clean_target,
                    "challenger": lowest_a,
                    "responder": highest_a,
                    "pinned_terms": pinned_terms,
                },
                default_content=default_q,
                default_act=SpeechAct.CROSS_EXAM,
                default_targets=(f"PROP-{responder_member.member_id}",),
                default_evidence=(f"xexam:{challenger_member.member_id}",),
            )
            q_turn, q_struck = _record_audited_turn(
                turns,
                points_of_order,
                motion=clean_target,
                round_num=2,
                stage="cross_pollination",
                card=challenger_member.to_agent_card(),
                speech_act=q_act,
                content=q_content,
                prior_text=str(highest_a["summary"]),
                targets=q_tgts,
                evidence_refs=q_ev,
                pinned_terms=pinned_terms,
                target_terms=(responder_member.discipline, pin_anchor),
                recap_target=str(q_meta.get("recap_target", "")),
                require_recap=bool(q_meta.get("require_recap", False)),
            )

            recap_target_text = str(lowest_a["risks"][0])
            default_rebut = (
                f"Recapping {lowest_a['discipline']} concern on {recap_target_text}: "
                f"however, {clean_target} requires {lowest_a['recommendations'][0]}"
            )
            r_content, r_act, r_tgts, r_ev, _r_meta = _invoke_agent_turn(
                agent_callback,
                stage="cross_pollination",
                card=responder_member.to_agent_card(),
                prompt=(
                    f"First recap '{recap_target_text}' (COMM-007), then reply with concrete mitigation for '{clean_target}'."
                ),
                context={
                    "stage": "cross_pollination",
                    "substage": "rebuttal",
                    "target": clean_target,
                    "recap_target": recap_target_text,
                    "question": q_content,
                    "pinned_terms": pinned_terms,
                },
                default_content=default_rebut,
                default_act=SpeechAct.REBUT,
                default_targets=(f"PROP-{challenger_member.member_id}",),
                default_evidence=(f"recap:{responder_member.member_id}",),
            )
            recap_check = verify_recap_receipt(r_content, recap_target_text)
            r_turn, r_struck = _record_audited_turn(
                turns,
                points_of_order,
                motion=clean_target,
                round_num=2,
                stage="cross_pollination",
                card=responder_member.to_agent_card(),
                speech_act=r_act,
                content=r_content,
                prior_text=q_content,
                targets=r_tgts,
                evidence_refs=r_ev,
                pinned_terms=pinned_terms,
                target_terms=(challenger_member.discipline, pin_anchor),
                recap_target=recap_target_text,
                require_recap=True,
            )

            score_gap = round(float(highest_a["score"]) - float(lowest_a["score"]), 2)
            tension_unresolved = (
                score_gap >= 1.5
                or lowest_a["severity"] in {"critical", "high"}
                or not recap_check["verified"]
                or r_struck
            )
            if tension_unresolved:
                unresolved_tensions.append(
                    {
                        "challenger": lowest_a["discipline"],
                        "target_discipline": highest_a["discipline"],
                        "issue": lowest_a["risks"][0],
                        "severity": lowest_a["severity"],
                        "score_gap": score_gap,
                        "recap_verified": bool(recap_check["verified"]),
                        "question_turn_id": q_turn.turn_id,
                        "rebuttal_turn_id": r_turn.turn_id,
                        "resolved": False,
                    }
                )
                if not q_struck:
                    x_id = f"XEXAM-{challenger_member.member_id}"
                    dung_nodes.append(
                        {
                            "id": x_id,
                            "author": challenger_member.name,
                            "stance": "REVISE",
                            "claim": q_content,
                            "evidence_weight": 0.82,
                            "value_rank": 0.8,
                            "is_minority": False,
                        }
                    )
                    dung_edges.append(
                        {
                            "source": x_id,
                            "target": f"PROP-{responder_member.member_id}",
                            "relation": "attack",
                        }
                    )

            # 2b. Cross-discipline corroboration / synergy pairing
            for i in range(len(members) - 1):
                m_src = members[i]
                m_dst = members[i + 1]
                a_src = assessments[i]
                a_dst = assessments[i + 1]
                if not a_src["struck"] and not a_dst["struck"]:
                    syn_msg = (
                        f"Recapping {m_dst.discipline} strength on {clean_target} ({a_dst['strengths'][0]}): "
                        f"however, pairing it with {m_src.discipline} requires {a_src['recommendations'][0]}"
                    )
                    s_content, s_act, s_tgts, s_ev, _ = _invoke_agent_turn(
                        agent_callback,
                        stage="cross_pollination",
                        card=m_src.to_agent_card(),
                        prompt=(
                            f"Identify cross-discipline synergy between {m_src.discipline} and {m_dst.discipline} for '{clean_target}'."
                        ),
                        context={
                            "stage": "cross_pollination",
                            "substage": "synergy",
                            "target": clean_target,
                            "source_assessment": a_src,
                            "target_assessment": a_dst,
                            "recap_target": a_dst["strengths"][0],
                        },
                        default_content=syn_msg,
                        default_act=SpeechAct.REBUT,
                        default_targets=(f"PROP-{m_dst.member_id}",),
                        default_evidence=(f"synergy:{m_src.member_id}:{m_dst.member_id}",),
                    )
                    s_turn, s_struck = _record_audited_turn(
                        turns,
                        points_of_order,
                        motion=clean_target,
                        round_num=2,
                        stage="cross_pollination",
                        card=m_src.to_agent_card(),
                        speech_act=s_act,
                        content=s_content,
                        prior_text=str(a_dst["summary"]),
                        targets=s_tgts,
                        evidence_refs=s_ev,
                        pinned_terms=pinned_terms,
                        target_terms=(m_dst.discipline, pin_anchor),
                        recap_target=str(a_dst["strengths"][0]),
                        require_recap=False,
                    )
                    if not s_struck:
                        dung_edges.append(
                            {
                                "source": f"PROP-{m_src.member_id}",
                                "target": f"PROP-{m_dst.member_id}",
                                "relation": "support",
                            }
                        )
                        cross_discipline_synergies.append(
                            {
                                "from_discipline": m_src.discipline,
                                "to_discipline": m_dst.discipline,
                                "insight": s_content,
                                "turn_id": s_turn.turn_id,
                            }
                        )

        # Stage 3: Collaborative Synthesis (Dung AF + MCDA + Minority Shield + Action Plan)
        dung_res = solve_dung_raw(dung_nodes, dung_edges)
        grounded_ids = set(dung_res.get("grounded_ids", []))

        mcda_options = _build_mcda_options(assessments)
        mcda_weights = {m.member_id: m.default_weight for m in members}
        mcda_res = evaluate_mcda_bridge(mcda_options, mcda_weights, perturbation=0.15)

        total_weight = sum(float(a["weight"]) for a in assessments) or 1.0
        composite_score = round(
            sum(float(a["weight"]) * float(a["score"]) for a in assessments) / total_weight,
            2,
        )

        surviving_blockers = [b for b in blocker_nodes if b["id"] in grounded_ids]
        surviving_critical = [b for b in surviving_blockers if b["severity"] == "critical"]
        surviving_high = [b for b in surviving_blockers if b["severity"] == "high"]

        if surviving_critical or composite_score < 4.0:
            verdict = "BLOCKED"
        elif composite_score < 6.0 or len(surviving_high) >= 2:
            verdict = "NEEDS_REDESIGN"
        elif (
            composite_score < 8.0
            or surviving_high
            or any(a["severity"] in {"medium", "high"} for a in assessments)
        ):
            verdict = "READY_WITH_REVISIONS"
        else:
            verdict = "READY"

        # SOC-007 + COMM-036 Minority Dissent Shield
        minority_reports: list[dict[str, Any]] = []
        for a in assessments:
            sc = float(a["score"])
            sev = str(a["severity"])
            is_dissenting_warning = verdict in {"READY", "READY_WITH_REVISIONS"} and (
                sev in {"critical", "high"} or sc <= composite_score - 1.5 or sc < 6.0
            )
            is_optimistic_dissent = (
                verdict in {"BLOCKED", "NEEDS_REDESIGN"}
                and sc >= composite_score + 2.0
                and sc >= 7.5
            )
            if is_dissenting_warning or is_optimistic_dissent:
                mr = MinorityReport(
                    dissenter=str(a["name"]),
                    position=(
                        f"{a['discipline']} maintains heightened caution (score {sc:.1f}/10, severity={sev}) "
                        f"regarding '{clean_target}'."
                        if is_dissenting_warning
                        else f"{a['discipline']} sees strong viability (score {sc:.1f}/10) once blocking defects are isolated."
                    ),
                    unresolved_objections=tuple(a["risks"][:2]),
                    reopen_triggers=(
                        f"Reopen if {a['recommendations'][0]}"
                        if a["recommendations"]
                        else f"Reopen upon updated {a['discipline']} verification evidence.",
                    ),
                )
                minority_reports.append(mr.to_dict())

        # Deduplicated, prioritized action plan
        priority_order = {
            "critical": (0, "P0"),
            "high": (1, "P1"),
            "medium": (2, "P2"),
            "low": (3, "P3"),
        }
        raw_actions: list[tuple[int, float, dict[str, Any]]] = []
        seen_actions: set[str] = set()
        for a in assessments:
            rank, p_label = priority_order.get(str(a["severity"]), (2, "P2"))
            for idx_rec, rec in enumerate(a["recommendations"]):
                norm_rec = " ".join(rec.lower().split())
                if norm_rec in seen_actions:
                    continue
                seen_actions.add(norm_rec)
                risk_ref = a["risks"][min(idx_rec, len(a["risks"]) - 1)] if a["risks"] else ""
                raw_actions.append(
                    (
                        rank,
                        float(a["score"]),
                        {
                            "priority": p_label,
                            "action": rec,
                            "owner_discipline": a["discipline"],
                            "rationale": risk_ref,
                            "severity": a["severity"],
                        },
                    )
                )
        raw_actions.sort(key=lambda item: (item[0], item[1], item[2]["owner_discipline"]))
        action_plan = [item[2] for item in raw_actions]

        ruling_content = (
            f"Collaborative synthesis for '{clean_target}' in {medium_profile.title}: "
            f"verdict={verdict}, composite_score={composite_score:.2f}/10, "
            f"minority_reports={len(minority_reports)}, strikes={len(points_of_order)}."
        )
        _record_audited_turn(
            turns,
            points_of_order,
            motion=clean_target,
            round_num=3,
            stage="collaborative_synthesis",
            card=facilitator_card,
            speech_act=SpeechAct.RULING,
            content=ruling_content,
            targets=(verdict,),
            evidence_refs=("dung:extension", "mcda:ranking"),
            pinned_terms=pinned_terms,
            target_terms=(verdict, clean_target),
        )

        transcript_digest = compute_transcript_digest(turns)
        compressed_transcript = [t.compressed_wire for t in turns]
        wire_stats = _compute_wire_stats(turns)

        result: dict[str, Any] = {
            "ok": True,
            "mode": eff_mode,
            "status": verdict,
            "verdict": verdict,
            "identity": charter["identity"],
            "composite_score": composite_score,
            "medium": medium_profile.to_dict(),
            "target": charter["target_profile"],
            "team": charter["team_roster"],
            "disciplinary_assessments": assessments,
            "cross_discipline_synergies": cross_discipline_synergies,
            "unresolved_tensions": unresolved_tensions,
            "action_plan": action_plan,
            "charter": charter if include_charter else None,
            "compressed_transcript": compressed_transcript,
            "wire_stats": wire_stats,
            "points_of_order": points_of_order,
            "transcript": [t.to_dict() for t in turns],
            "transcript_digest": transcript_digest,
            "receipt_sha256": transcript_digest,
            "dung": dung_res,
            "mcda": mcda_res,
            "minority_reports": minority_reports,
        }
        return result


def run_collaborative_review(
    target: str,
    *,
    medium: str = "roundtable",
    medium_type: str = "auto",
    target_kind: str = "auto",
    disciplines: Sequence[str | Mapping[str, Any]] | None = None,
    brief: str = "",
    aspects: Sequence[str] = (),
    mode: str = "both",
    semantics: str = "grounded",
    agent_callback: AgentTurnCallback | None = None,
    include_charter: bool = True,
) -> dict[str, Any]:
    """Run CollaborativeReviewTeam ('charter', 'run', or 'both') and return JSON-serializable output."""
    team = CollaborativeReviewTeam(semantics=semantics)
    return team.run(
        target,
        medium=medium,
        medium_type=medium_type,
        target_kind=target_kind,
        disciplines=disciplines,
        brief=brief,
        aspects=aspects,
        mode=mode,
        agent_callback=agent_callback,
        include_charter=include_charter,
    )


def render_collaborative_review_markdown(
    result: Mapping[str, Any],
    *,
    mode: str = "both",
) -> str:
    """Render a collaborative review or charter result as clean English Markdown."""
    eff_mode = str(result.get("mode") or mode or "both").strip().lower()
    if eff_mode == "charter" or result.get("status") == "CHARTER_READY":
        charter = result.get("charter") or {}
        if isinstance(charter, Mapping) and charter.get("markdown_charter"):
            return str(charter["markdown_charter"])
        return _render_charter_markdown(charter if isinstance(charter, Mapping) else result)

    target_info = result.get("target", {})
    medium_info = result.get("medium", {})
    lines = [
        f"# Collaborative Multi-Discipline Review: {target_info.get('target', '')}",
        "",
        f"- **Identity:** {result.get('identity', '')}",
        f"- **Status / Verdict:** `{result.get('status', result.get('verdict', ''))}`",
        f"- **Composite Score:** `{result.get('composite_score', 0.0):.2f} / 10.0`",
        f"- **Medium:** {medium_info.get('title', '')} (`{medium_info.get('category', '')}`)",
        f"- **Target Kind:** `{target_info.get('target_kind', 'any')}`",
    ]
    if target_info.get("brief"):
        lines.append(f"- **Brief:** {target_info['brief']}")

    assessments = result.get("disciplinary_assessments", [])
    if assessments:
        lines.extend(
            [
                "",
                "## Disciplinary Assessments",
                "",
                "| Discipline | Specialist | Score | Status | Severity | Key Risk |",
                "| --- | --- | ---: | --- | --- | --- |",
            ]
        )
        for a in assessments:
            risks = a.get("risks") or []
            top_risk = risks[0] if risks else "None"
            lines.append(
                f"| {a.get('discipline', '')} | {a.get('name', '')} | "
                f"{float(a.get('score', 0.0)):.1f} | `{a.get('status', '')}` | "
                f"`{a.get('severity', '')}` | {top_risk} |"
            )

    synergies = result.get("cross_discipline_synergies", [])
    if synergies:
        lines.extend(["", "## Cross-Discipline Synergies", ""])
        for s in synergies:
            lines.append(
                f"- **{s.get('from_discipline', '')} -> {s.get('to_discipline', '')}:** {s.get('insight', '')}"
            )

    tensions = result.get("unresolved_tensions", [])
    if tensions:
        lines.extend(["", "## Unresolved Tensions", ""])
        for t in tensions:
            lines.append(
                f"- **{t.get('challenger', '')} vs {t.get('target_discipline', '')}** "
                f"[{t.get('severity', 'medium')}]: {t.get('issue', '')}"
            )

    plan = result.get("action_plan", [])
    if plan:
        lines.extend(["", "## Prioritized Action Plan", ""])
        for item in plan:
            lines.append(
                f"- **[{item.get('priority', 'P2')}] ({item.get('owner_discipline', '')})** {item.get('action', '')}"
            )

    minorities = result.get("minority_reports", [])
    if minorities:
        lines.extend(["", "## Minority Dissent Reports", ""])
        for mr in minorities:
            objs = "; ".join(str(x) for x in mr.get("unresolved_objections", ()))
            lines.append(
                f"- **{mr.get('dissenter', '')}:** {mr.get('position', '')} "
                f"(Objections: {objs or 'None'})"
            )

    if eff_mode == "both" and isinstance(result.get("charter"), Mapping):
        charter_md = result["charter"].get("markdown_charter")
        if charter_md:
            lines.extend(["", "---", "", str(charter_md)])

    wire_stats = result.get("wire_stats", {})
    lines.extend(
        [
            "",
            "## Verification & Wire Receipt",
            "",
            f"- **Turns:** {wire_stats.get('turn_count', 0)} | **Wire Savings:** {wire_stats.get('savings_pct', 0.0)}%",
            f"- **Points of Order:** {len(result.get('points_of_order', []))}",
            f"- **Receipt SHA-256:** `{result.get('receipt_sha256', '')}`",
        ]
    )
    return "\n".join(lines)
