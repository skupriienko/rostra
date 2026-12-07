"""A2A Dialectical Debate Protocol primitives: Agent Cards, Toulmin Claims, Turns, Verdicts."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class SpeechAct(str, Enum):
    """Illocutionary speech acts permitted on the rostra debate floor."""

    PROPOSE = "propose"
    ASSERT = "assert"
    CHALLENGE = "challenge"
    REBUT = "rebut"
    CONCEDE = "concede"
    CROSS_EXAM = "cross_exam"
    POINT_OF_ORDER = "point_of_order"
    RULING = "ruling"
    ABSTAIN = "abstain"
    SYNTHESIZE = "synthesize"


@dataclass(frozen=True, slots=True)
class DebateAgentCard:
    """A2A-compatible agent capability and epistemic stance card."""

    agent_id: str
    name: str
    role: str
    capabilities: tuple[str, ...] = ()
    layer_focus: str = "general"
    epistemic_stance: str = "adversarial"
    supported_acts: tuple[str, ...] = tuple(act.value for act in SpeechAct)
    version: str = "1.0.0"

    def to_dict(self) -> dict[str, Any]:
        return {
            "agent_id": self.agent_id,
            "name": self.name,
            "role": self.role,
            "capabilities": list(self.capabilities),
            "layer_focus": self.layer_focus,
            "epistemic_stance": self.epistemic_stance,
            "supported_acts": list(self.supported_acts),
            "version": self.version,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> DebateAgentCard:
        return cls(
            agent_id=str(data["agent_id"]),
            name=str(data.get("name", data["agent_id"])),
            role=str(data.get("role", "counsel")),
            capabilities=tuple(str(x) for x in data.get("capabilities", ())),
            layer_focus=str(data.get("layer_focus", "general")),
            epistemic_stance=str(data.get("epistemic_stance", "adversarial")),
            supported_acts=tuple(
                str(x) for x in data.get("supported_acts", (act.value for act in SpeechAct))
            ),
            version=str(data.get("version", "1.0.0")),
        )


@dataclass(frozen=True, slots=True)
class ToulminClaim:
    """Structured Toulmin argumentation claim with explicit falsifier."""

    claim_id: str
    claim: str
    grounds: tuple[str, ...] = ()
    warrant: str = ""
    backing: str = ""
    qualifier: str = "presumably"
    rebuttal: str = ""
    falsifier: str = ""
    author: str = ""
    confidence: float = 0.7

    def validate(self) -> list[str]:
        issues: list[str] = []
        if not self.claim_id.strip():
            issues.append("claim_id must be non-empty")
        if not self.claim.strip():
            issues.append("claim must be non-empty")
        if not self.grounds:
            issues.append("grounds must contain at least one piece of evidence")
        if not self.warrant.strip():
            issues.append("warrant must be non-empty")
        if not self.falsifier.strip():
            issues.append("falsifier must be non-empty")
        if not (0.0 <= self.confidence <= 1.0):
            issues.append("confidence must be within [0.0, 1.0]")
        return issues

    def to_dict(self) -> dict[str, Any]:
        return {
            "claim_id": self.claim_id,
            "claim": self.claim,
            "grounds": list(self.grounds),
            "warrant": self.warrant,
            "backing": self.backing,
            "qualifier": self.qualifier,
            "rebuttal": self.rebuttal,
            "falsifier": self.falsifier,
            "author": self.author,
            "confidence": round(float(self.confidence), 4),
        }


@dataclass(frozen=True, slots=True)
class DebateTurn:
    """Single audited and wire-compressed turn on the dialectical floor."""

    turn_id: str
    round_num: int
    speaker: str
    role: str
    speech_act: SpeechAct
    content: str
    claims: tuple[ToulminClaim, ...] = ()
    targets: tuple[str, ...] = ()
    evidence_refs: tuple[str, ...] = ()
    audit: dict[str, Any] = field(default_factory=dict)
    compressed_wire: str = ""
    stage: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "turn_id": self.turn_id,
            "round_num": self.round_num,
            "speaker": self.speaker,
            "role": self.role,
            "speech_act": self.speech_act.value,
            "stage": self.stage,
            "content": self.content,
            "compressed_wire": self.compressed_wire,
            "claims": [c.to_dict() for c in self.claims],
            "targets": list(self.targets),
            "evidence_refs": list(self.evidence_refs),
            "audit": dict(self.audit),
        }


@dataclass(frozen=True, slots=True)
class DiscardedOption:
    """Explicit rationale for why a candidate option or vector was defeated."""

    option: str
    reason: str
    killer_evidence: str
    attacked_by: tuple[str, ...] = ()

    def to_dict(self) -> dict[str, Any]:
        return {
            "option": self.option,
            "reason": self.reason,
            "killer_evidence": self.killer_evidence,
            "attacked_by": list(self.attacked_by),
        }


@dataclass(frozen=True, slots=True)
class MinorityReport:
    """Preserved dissenting position and explicit conditions to reopen the ruling."""

    dissenter: str
    position: str
    unresolved_objections: tuple[str, ...] = ()
    reopen_triggers: tuple[str, ...] = ()

    def to_dict(self) -> dict[str, Any]:
        return {
            "dissenter": self.dissenter,
            "position": self.position,
            "unresolved_objections": list(self.unresolved_objections),
            "reopen_triggers": list(self.reopen_triggers),
        }


@dataclass(frozen=True, slots=True)
class DebateVerdict:
    """Final deterministic ruling emitted by a rostra multi-subagent arena."""

    arena: str
    motion: str
    winner: str
    door_type: str
    consensus_status: str
    rules_of_the_road: dict[str, Any]
    blind_precommits: list[dict[str, Any]]
    accepted_claims: tuple[str, ...]
    rejected_claims: tuple[str, ...]
    undecided_claims: tuple[str, ...]
    dung_result: dict[str, Any]
    mcda_result: dict[str, Any]
    discarded_options: tuple[DiscardedOption, ...]
    minority_report: MinorityReport | None
    points_of_order: list[dict[str, Any]]
    transcript: tuple[DebateTurn, ...]
    receipt_sha256: str
    counsel_cards: tuple[DebateAgentCard, ...] = ()

    def to_dict(self) -> dict[str, Any]:
        return {
            "ok": True,
            "arena": self.arena,
            "motion": self.motion,
            "winner": self.winner,
            "door_type": self.door_type,
            "consensus_status": self.consensus_status,
            "rules_of_the_road": self.rules_of_the_road,
            "blind_precommits": self.blind_precommits,
            "accepted_claims": list(self.accepted_claims),
            "rejected_claims": list(self.rejected_claims),
            "undecided_claims": list(self.undecided_claims),
            "dung_result": self.dung_result,
            "mcda_result": self.mcda_result,
            "discarded_options": [d.to_dict() for d in self.discarded_options],
            "minority_report": self.minority_report.to_dict() if self.minority_report else None,
            "points_of_order": self.points_of_order,
            "counsel_cards": [c.to_dict() for c in self.counsel_cards],
            "transcript": [t.to_dict() for t in self.transcript],
            "receipt_sha256": self.receipt_sha256,
        }
