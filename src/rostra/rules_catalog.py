"""Canonical dispute rules catalog, query APIs, fallacy counter-moves, and playbooks."""

from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass
from typing import Any

from .catalog_data import (
    ACADEMIC_AND_SCIENTIFIC_DISPUTE,
    CLASSICAL_AND_ANGLO_RHETORIC,
    COMMUNICATION_SCIENCE_AXIOMS,
    LOGICAL_ERISTIC_DEFENSE,
    MODERN_SUBAGENT_PROTOCOLS,
    PARLIAMENTARY_PROCEDURE,
    RAW_DISPUTE_RULES,
    SOCIAL_COMMUNICATIONS_ANTI_GROUPTHINK,
    TRIAL_ADVOCACY_ADVERSARIAL,
)

TRADITIONS: tuple[str, ...] = (
    PARLIAMENTARY_PROCEDURE,
    TRIAL_ADVOCACY_ADVERSARIAL,
    LOGICAL_ERISTIC_DEFENSE,
    CLASSICAL_AND_ANGLO_RHETORIC,
    ACADEMIC_AND_SCIENTIFIC_DISPUTE,
    SOCIAL_COMMUNICATIONS_ANTI_GROUPTHINK,
    MODERN_SUBAGENT_PROTOCOLS,
    COMMUNICATION_SCIENCE_AXIOMS,
)

KINDS: tuple[str, ...] = (
    "axiom",
    "rule",
    "mechanic",
    "theoretical_law",
    "standard",
    "practical_tip",
)

ARENAS: tuple[str, ...] = (
    "parliamentary",
    "judicial_trial",
    "eristic_dialectic",
    "rhetoric_persuasion",
    "scientific_review",
    "group_deliberation",
    "subagent_protocol",
)

_SEVERITY_RANK: dict[str, int] = {
    "critical": 0,
    "high": 1,
    "medium": 2,
    "low": 3,
}

_TRADITION_ALIASES: dict[str, str] = {
    "parliamentary": PARLIAMENTARY_PROCEDURE,
    "parliament": PARLIAMENTARY_PROCEDURE,
    "parliamentary_procedure": PARLIAMENTARY_PROCEDURE,
    "trial": TRIAL_ADVOCACY_ADVERSARIAL,
    "trial_advocacy": TRIAL_ADVOCACY_ADVERSARIAL,
    "trial_advocacy_adversarial": TRIAL_ADVOCACY_ADVERSARIAL,
    "eristic": LOGICAL_ERISTIC_DEFENSE,
    "logical_eristic": LOGICAL_ERISTIC_DEFENSE,
    "logical_eristic_defense": LOGICAL_ERISTIC_DEFENSE,
    "rhetoric": CLASSICAL_AND_ANGLO_RHETORIC,
    "classical_rhetoric": CLASSICAL_AND_ANGLO_RHETORIC,
    "classical_and_anglo_rhetoric": CLASSICAL_AND_ANGLO_RHETORIC,
    "academic": ACADEMIC_AND_SCIENTIFIC_DISPUTE,
    "scientific": ACADEMIC_AND_SCIENTIFIC_DISPUTE,
    "academic_and_scientific_dispute": ACADEMIC_AND_SCIENTIFIC_DISPUTE,
    "social": SOCIAL_COMMUNICATIONS_ANTI_GROUPTHINK,
    "anti_groupthink": SOCIAL_COMMUNICATIONS_ANTI_GROUPTHINK,
    "social_communications_anti_groupthink": SOCIAL_COMMUNICATIONS_ANTI_GROUPTHINK,
    "protocol": MODERN_SUBAGENT_PROTOCOLS,
    "subagent": MODERN_SUBAGENT_PROTOCOLS,
    "modern_subagent_protocols": MODERN_SUBAGENT_PROTOCOLS,
    "comm": COMMUNICATION_SCIENCE_AXIOMS,
    "communication": COMMUNICATION_SCIENCE_AXIOMS,
    "communication_science": COMMUNICATION_SCIENCE_AXIOMS,
    "communication_science_axioms": COMMUNICATION_SCIENCE_AXIOMS,
    "axioms": COMMUNICATION_SCIENCE_AXIOMS,
    "science_of_communication": COMMUNICATION_SCIENCE_AXIOMS,
}

_ARENA_ALIASES: dict[str, str] = {
    "parliamentary": "parliamentary",
    "parliament": "parliamentary",
    "assembly": "parliamentary",
    "legislative": "parliamentary",
    "judicial_trial": "judicial_trial",
    "trial": "judicial_trial",
    "courtroom": "judicial_trial",
    "judicial": "judicial_trial",
    "advocacy": "judicial_trial",
    "eristic_dialectic": "eristic_dialectic",
    "eristic": "eristic_dialectic",
    "dialectic": "eristic_dialectic",
    "logic": "eristic_dialectic",
    "rhetoric_persuasion": "rhetoric_persuasion",
    "rhetoric": "rhetoric_persuasion",
    "persuasion": "rhetoric_persuasion",
    "speech": "rhetoric_persuasion",
    "scientific_review": "scientific_review",
    "scientific": "scientific_review",
    "science": "scientific_review",
    "academic": "scientific_review",
    "peer_review": "scientific_review",
    "group_deliberation": "group_deliberation",
    "deliberation": "group_deliberation",
    "council": "group_deliberation",
    "group": "group_deliberation",
    "social": "group_deliberation",
    "collaborative_review": "group_deliberation",
    "review_team": "group_deliberation",
    "roundtable": "group_deliberation",
    "workshop": "group_deliberation",
    "symposium": "group_deliberation",
    "studio": "group_deliberation",
    "war_room": "group_deliberation",
    "colloquium": "group_deliberation",
    "subagent_protocol": "subagent_protocol",
    "subagent": "subagent_protocol",
    "protocol": "subagent_protocol",
    "multi_agent": "subagent_protocol",
    "wire": "subagent_protocol",
}

_FALLACY_TO_RULE_IDS: dict[str, tuple[str, ...]] = {
    "AD_HOMINEM": ("ERIS-003", "ERIS-011", "PARL-002", "PARL-007"),
    "AD_PERSONAM": ("ERIS-003", "ERIS-011", "PARL-002"),
    "TU_QUOQUE": ("ERIS-003", "ERIS-011", "TRIAL-018"),
    "STRAWMAN": ("ACAD-005", "ACAD-006", "ERIS-002", "ERIS-007"),
    "THESIS_SUBSTITUTION": ("ERIS-002", "ERIS-001", "PARL-004", "TRIAL-003"),
    "IGNORATIO_ELENCHI": ("ERIS-002", "ERIS-001", "TRIAL-003"),
    "MOTTE_AND_BAILEY": ("ERIS-007", "ERIS-001", "ERIS-008", "ACAD-002"),
    "SHIFTING_BURDEN": ("ERIS-004", "ERIS-019", "TRIAL-019", "TRIAL-021"),
    "ONUS_PROBANDI": ("ERIS-004", "ERIS-019", "PARL-019"),
    "AD_IGNORANTIAM": ("ERIS-004", "TRIAL-019", "TRIAL-021"),
    "EQUIVOCATION": ("ERIS-006", "ERIS-008", "PROTO-009", "TRIAL-003"),
    "HOMONYMY": ("ERIS-008", "ERIS-006", "PROTO-009"),
    "TERM_DRIFT": ("ERIS-006", "ERIS-008", "PROTO-009"),
    "APPEAL_TO_AUTHORITY": ("ERIS-012", "ERIS-017", "PARL-012", "SOC-005"),
    "AD_VERECUNDIAM": ("ERIS-012", "ERIS-017", "PARL-012"),
    "FALSE_DILEMMA": ("PARL-008", "ERIS-015", "ERIS-016", "RHET-009"),
    "FALSE_DICHOTOMY": ("PARL-008", "ERIS-015", "RHET-009"),
    "COMPOUND_QUESTION": ("PARL-008", "ERIS-020", "TRIAL-013"),
    "LOADED_QUESTION": ("ERIS-020", "TRIAL-013", "TRIAL-014", "PARL-008"),
    "PLURIUM_INTERROGATIONUM": ("ERIS-020", "TRIAL-013", "PARL-008"),
    "HASTY_GENERALIZATION": ("ERIS-009", "ERIS-015", "ACAD-012", "TRIAL-013"),
    "CIRCULAR_REASONING": ("ERIS-013", "ERIS-014", "RHET-002", "ACAD-001"),
    "PETITIO_PRINCIPII": ("ERIS-013", "ERIS-014", "RHET-002"),
    "BEGGING_THE_QUESTION": ("ERIS-013", "ERIS-014", "RHET-002"),
    "RED_HERRING": ("ERIS-011", "SOC-003", "PARL-004", "ERIS-003"),
    "DIVERSION": ("ERIS-011", "SOC-003", "PARL-004"),
    "NON_SEQUITUR": ("ERIS-010", "ERIS-013", "ERIS-014", "TRIAL-009"),
    "AD_POPULUM": ("ERIS-010", "SOC-007", "SOC-009", "RHET-003"),
    "BANDWAGON": ("SOC-009", "SOC-007", "SOC-011", "ERIS-010"),
    "GROUPTHINK": ("SOC-011", "SOC-009", "SOC-007", "PARL-015"),
    "SYCOPHANCY": ("PROTO-004", "SOC-008", "SOC-012", "ACAD-005"),
    "UNFALSIFIABLE": ("ACAD-001", "ACAD-002", "ACAD-004", "ACAD-009"),
    "MOVING_GOALPOSTS": ("ACAD-002", "ACAD-004", "ACAD-009", "ERIS-001"),
    "AD_HOC_RESCUE": ("ACAD-002", "ACAD-004", "ACAD-003"),
    "HARKING": ("ACAD-010", "ACAD-009", "ACAD-011"),
    "CHERRY_PICKING": ("ACAD-010", "ACAD-012", "TRIAL-006", "SOC-001"),
    "P_HACKING": ("ACAD-009", "ACAD-010", "ACAD-012"),
    "GISH_GALLOP": ("PROTO-007", "PROTO-008", "PROTO-011", "TRIAL-013"),
    "TOKEN_FLOOD": ("PROTO-002", "PROTO-011", "PROTO-012", "SOC-001"),
    "DELAY_FALLACY": ("PARL-013", "PARL-005", "PROTO-012"),
    "FALSE_ANALOGY": ("ERIS-018", "TRIAL-012", "ERIS-014", "RHET-005"),
    "HIDDEN_PREMISE": ("RHET-002", "ERIS-013", "ERIS-014"),
    "PATHOS_HIJACK": ("RHET-001", "TRIAL-001", "TRIAL-019", "SOC-005"),
    "GUILT_BY_ASSOCIATION": ("ERIS-012", "PARL-002", "RHET-004"),
    "NO_TRUE_SCOTSMAN": ("RHET-004", "ACAD-002", "ERIS-006"),
    "CYCLE_STALEMATE": ("PROTO-005", "PROTO-006", "PROTO-013", "PARL-003"),
    "AMBIGUITY": ("PROTO-009", "PROTO-010", "SOC-004", "ERIS-008"),
    "COERCION": ("COMM-003", "COMM-031", "COMM-048", "ERIS-003"),
    "STICK_ARGUMENT": ("COMM-031", "COMM-003", "COMM-048", "ERIS-003"),
    "AD_BACULUM": ("COMM-031", "COMM-003", "COMM-048"),
    "SEMANTIC_BARRIER": ("COMM-018", "COMM-047", "COMM-021", "PROTO-009"),
    "CODE_MISMATCH": ("COMM-018", "COMM-047", "COMM-021"),
    "SELF_REFUTATION": ("COMM-041", "ERIS-013", "ERIS-014"),
    "RECAP_MISSING": ("COMM-007", "COMM-004", "ACAD-005"),
}

_TOKEN_RE = re.compile(r"[\w\-]+", re.UNICODE)


@dataclass(frozen=True)
class DisputeRule:
    """Immutable canonical dispute, deliberation, or advocacy rule."""

    rule_id: str
    tradition: str
    arena: str
    author: str
    source_work: str
    title: str
    principle: str
    tactical_move: str
    counter_move: str
    wire_invariant: str
    severity: str
    tags: tuple[str, ...]
    kind: str = "rule"

    def to_dict(self) -> dict[str, Any]:
        """Serialize rule into a JSON-compatible dictionary."""
        return {
            "rule_id": self.rule_id,
            "tradition": self.tradition,
            "arena": self.arena,
            "kind": self.kind,
            "author": self.author,
            "source_work": self.source_work,
            "title": self.title,
            "principle": self.principle,
            "tactical_move": self.tactical_move,
            "counter_move": self.counter_move,
            "wire_invariant": self.wire_invariant,
            "severity": self.severity,
            "tags": list(self.tags),
        }


def _build_rules() -> tuple[DisputeRule, ...]:
    rules: list[DisputeRule] = []
    seen_ids: set[str] = set()
    for raw in RAW_DISPUTE_RULES:
        rule_id = str(raw["rule_id"])
        if rule_id in seen_ids:
            msg = f"Duplicate rule_id in catalog_data: {rule_id}"
            raise ValueError(msg)
        seen_ids.add(rule_id)
        rules.append(
            DisputeRule(
                rule_id=rule_id,
                tradition=str(raw["tradition"]),
                arena=str(raw["arena"]),
                author=str(raw["author"]),
                source_work=str(raw["source_work"]),
                title=str(raw["title"]),
                principle=str(raw["principle"]),
                tactical_move=str(raw["tactical_move"]),
                counter_move=str(raw["counter_move"]),
                wire_invariant=str(raw["wire_invariant"]),
                severity=str(raw["severity"]),
                tags=tuple(str(t) for t in raw["tags"]),
                kind=str(raw.get("kind", "rule")),
            )
        )
    return tuple(rules)


DISPUTE_RULES: tuple[DisputeRule, ...] = _build_rules()
RULES_BY_ID: dict[str, DisputeRule] = {rule.rule_id: rule for rule in DISPUTE_RULES}


def _normalize_key(value: str) -> str:
    return re.sub(r"[\s\-]+", "_", value.strip().lower())


def _normalize_tradition(tradition: str) -> str:
    key = _normalize_key(tradition)
    return _TRADITION_ALIASES.get(key, tradition.strip().upper())


def _normalize_arena(arena: str) -> str:
    key = _normalize_key(arena)
    return _ARENA_ALIASES.get(key, key)


def get_rule(rule_id: str) -> DisputeRule | None:
    """Return a rule by exact case-insensitive ``rule_id``, or ``None``."""
    if not rule_id or not rule_id.strip():
        return None
    return RULES_BY_ID.get(rule_id.strip().upper())


def list_rules(
    tradition: str | None = None,
    arena: str | None = None,
    tag: str | None = None,
    kind: str | None = None,
) -> list[DisputeRule]:
    """Filter catalog rules by optional tradition, arena, tag, and/or kind."""
    trad_norm = _normalize_tradition(tradition) if tradition and tradition.strip() else None
    arena_norm = _normalize_arena(arena) if arena and arena.strip() else None
    tag_norm = tag.strip().lower() if tag and tag.strip() else None
    kind_norm = _normalize_key(kind) if kind and kind.strip() else None

    result: list[DisputeRule] = []
    for rule in DISPUTE_RULES:
        if trad_norm is not None and rule.tradition.upper() != trad_norm:
            continue
        if arena_norm is not None and rule.arena.lower() != arena_norm:
            continue
        if tag_norm is not None and not any(t.lower() == tag_norm for t in rule.tags):
            continue
        if kind_norm is not None and rule.kind.lower() != kind_norm:
            continue
        result.append(rule)
    return result


def _score_rule(rule: DisputeRule, phrase: str, tokens: list[str]) -> int:
    rule_id_l = rule.rule_id.lower()
    if phrase == rule_id_l:
        return 1000

    title_l = rule.title.lower()
    author_l = rule.author.lower()
    source_l = rule.source_work.lower()
    tags_l = " ".join(rule.tags).lower()
    body_l = (
        f"{rule.tradition} {rule.arena} {rule.kind} {rule.principle} "
        f"{rule.tactical_move} {rule.counter_move} {rule.wire_invariant}"
    ).lower()

    score = 0
    if phrase in title_l or phrase in author_l:
        score += 40
    elif phrase in source_l or phrase in tags_l:
        score += 25
    elif phrase in body_l:
        score += 15

    matched_tokens = 0
    for tok in tokens:
        tok_hit = False
        if tok == rule_id_l or tok in rule_id_l:
            score += 30
            tok_hit = True
        if tok in title_l:
            score += 12
            tok_hit = True
        if tok in author_l or tok in source_l:
            score += 10
            tok_hit = True
        if tok in tags_l:
            score += 9
            tok_hit = True
        if tok in body_l:
            score += 4
            tok_hit = True
        if tok_hit:
            matched_tokens += 1

    if tokens and matched_tokens == len(tokens):
        score += 20
    return score


def search_rules(query: str, limit: int = 15) -> list[DisputeRule]:
    """Search rules by keyword, author, title, or invariant."""
    if limit <= 0:
        return []
    cleaned = query.strip().lower()
    if not cleaned:
        return list(DISPUTE_RULES[:limit])

    tokens = _TOKEN_RE.findall(cleaned)
    if not tokens:
        tokens = [cleaned]

    scored: list[tuple[int, str, DisputeRule]] = []
    for rule in DISPUTE_RULES:
        score = _score_rule(rule, cleaned, tokens)
        if score > 0:
            scored.append((-score, rule.rule_id, rule))

    scored.sort(key=lambda item: (item[0], item[1]))
    return [item[2] for item in scored[:limit]]


def _format_counter_move(fallacy_code: str, rule: DisputeRule) -> dict[str, Any]:
    return {
        "fallacy_code": fallacy_code,
        "rule_id": rule.rule_id,
        "tradition": rule.tradition,
        "arena": rule.arena,
        "kind": rule.kind,
        "author": rule.author,
        "title": rule.title,
        "counter_move": rule.counter_move,
        "tactical_move": rule.tactical_move,
        "wire_invariant": rule.wire_invariant,
        "severity": rule.severity,
        "tags": list(rule.tags),
    }


def recommend_counter_moves(fallacy_code: str) -> list[dict[str, Any]]:
    """Recommend structured counter-moves for a named fallacy or debate defect."""
    if not fallacy_code or not fallacy_code.strip():
        return []

    normalized = _normalize_key(fallacy_code).upper()
    mapped_ids = _FALLACY_TO_RULE_IDS.get(normalized)
    if mapped_ids:
        matched = [RULES_BY_ID[rid] for rid in mapped_ids if rid in RULES_BY_ID]
        return [_format_counter_move(normalized, rule) for rule in matched]

    fallback_query = " ".join(normalized.lower().split("_"))
    fallback_rules = search_rules(fallback_query, limit=5)
    return [_format_counter_move(normalized, rule) for rule in fallback_rules]


def get_arena_playbook(arena: str) -> dict[str, Any]:
    """Build an actionable deliberation playbook for a given dispute arena."""
    arena_norm = _normalize_arena(arena) if arena and arena.strip() else ""
    rules = list_rules(arena=arena_norm) if arena_norm else []
    if not rules and arena and arena.strip():
        rules = search_rules(arena, limit=12)

    ordered = sorted(
        rules,
        key=lambda r: (_SEVERITY_RANK.get(r.severity, 99), r.rule_id),
    )

    traditions = sorted({r.tradition for r in ordered})
    authors = sorted({r.author for r in ordered})
    critical_invariants = [
        {
            "rule_id": r.rule_id,
            "severity": r.severity,
            "wire_invariant": r.wire_invariant,
        }
        for r in ordered
        if r.severity in ("critical", "high")
    ]
    tactical_moves = [
        {
            "rule_id": r.rule_id,
            "title": r.title,
            "author": r.author,
            "tactical_move": r.tactical_move,
            "counter_move": r.counter_move,
        }
        for r in ordered
    ]

    return {
        "arena": arena_norm or arena.strip().lower(),
        "rule_count": len(ordered),
        "traditions": traditions,
        "authors": authors,
        "critical_invariants": critical_invariants,
        "tactical_moves": tactical_moves,
        "rules": [r.to_dict() for r in ordered],
    }


def catalog_summary() -> dict[str, Any]:
    """Return aggregate statistics and distribution counts for the full catalog."""
    tradition_counts = Counter(r.tradition for r in DISPUTE_RULES)
    arena_counts = Counter(r.arena for r in DISPUTE_RULES)
    severity_counts = Counter(r.severity for r in DISPUTE_RULES)
    kind_counts = Counter(r.kind for r in DISPUTE_RULES)
    tag_counts: Counter[str] = Counter()
    for rule in DISPUTE_RULES:
        tag_counts.update(rule.tags)

    authors = sorted({r.author for r in DISPUTE_RULES})
    top_tags = dict(
        sorted(tag_counts.items(), key=lambda item: (-item[1], item[0]))[:20]
    )
    ordered_kinds = tuple(dict.fromkeys((*KINDS, *sorted(kind_counts))))

    return {
        "total_rules": len(DISPUTE_RULES),
        "traditions": {t: tradition_counts.get(t, 0) for t in TRADITIONS},
        "arenas": {a: arena_counts.get(a, 0) for a in ARENAS},
        "kind_counts": {k: kind_counts.get(k, 0) for k in ordered_kinds},
        "severities": {
            s: severity_counts.get(s, 0) for s in ("critical", "high", "medium", "low")
        },
        "unique_authors": len(authors),
        "authors": authors,
        "total_tags": len(tag_counts),
        "top_tags": top_tags,
        "rule_ids": [r.rule_id for r in DISPUTE_RULES],
    }
