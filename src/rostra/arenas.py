"""Three flagship multi-subagent dialectical arenas: Rationale, Code Review, Red-Team."""

from __future__ import annotations

import inspect
from collections.abc import Callable, Mapping, Sequence
from typing import Any

from .bridges import compose_wire_compression, evaluate_mcda_bridge
from .protocol import (
    DebateAgentCard,
    DebateTurn,
    DebateVerdict,
    DiscardedOption,
    MinorityReport,
    SpeechAct,
    ToulminClaim,
)
from .rules_catalog import recommend_counter_moves
from .rust_core import audit_turn_raw, solve_dung_raw
from .wire import compute_transcript_digest

AgentTurnCallback = Callable[..., str | dict[str, Any]]

_COMM_STOPWORDS: frozenset[str] = frozenset(
    {
        "the",
        "and",
        "for",
        "that",
        "this",
        "with",
        "from",
        "are",
        "was",
        "were",
        "will",
        "can",
        "not",
        "into",
        "over",
        "does",
        "what",
        "how",
        "why",
        "who",
        "when",
        "where",
        "which",
        "your",
        "our",
        "their",
        "about",
        "across",
        "using",
        "have",
        "has",
        "had",
        "been",
        "should",
        "could",
        "would",
        "than",
        "then",
    }
)

_COERCION_PHRASES: tuple[str, ...] = (
    "accept this or else",
    "agree or else",
    "comply or else",
    "comply or be",
    "submit or",
    "or face consequences",
    "you have no choice",
    "have no choice",
    "do as i say",
    "obey without question",
    "accept without question",
    "shut up",
    "force you to",
    "punish you",
    "or get fired",
    "ultimatum",
    "my way or the highway",
    "non-negotiable demand",
    "threaten you",
)

_SEMANTIC_BARRIER_PHRASES: tuple[str, ...] = (
    "redefining the term",
    "by that i mean something completely different",
    "unrelated tangent",
    "off-topic diversion",
)


def _extract_domain_terms(text: str) -> list[str]:
    """Extract ordered unique lowercase domain tokens (length >= 3)."""
    seen: set[str] = set()
    terms: list[str] = []
    cur: list[str] = []
    for ch in text:
        if ch.isalnum():
            cur.append(ch.lower())
        elif cur:
            tok = "".join(cur)
            cur.clear()
            if len(tok) >= 3 and tok not in _COMM_STOPWORDS and tok not in seen:
                seen.add(tok)
                terms.append(tok)
    if cur:
        tok = "".join(cur)
        if len(tok) >= 3 and tok not in _COMM_STOPWORDS and tok not in seen:
            seen.add(tok)
            terms.append(tok)
    return terms


def _phrase_in_text(haystack_lower: str, phrase: str) -> bool:
    start = 0
    plen = len(phrase)
    hlen = len(haystack_lower)
    while start < hlen:
        idx = haystack_lower.find(phrase, start)
        if idx == -1:
            return False
        end = idx + plen
        left_ok = idx == 0 or not haystack_lower[idx - 1].isalnum()
        right_ok = end == hlen or not haystack_lower[end].isalnum()
        if left_ok and right_ok:
            return True
        start = idx + 1
    return False


def pin_motion_terms(motion: str, extra_terms: Sequence[str] = ()) -> list[str]:
    """Mechanic 1 (Code-Alignment): pin canonical domain terms from the motion."""
    pinned = _extract_domain_terms(motion)
    seen = set(pinned)
    for item in extra_terms:
        for tok in _extract_domain_terms(str(item)):
            if tok not in seen:
                seen.add(tok)
                pinned.append(tok)
    return pinned


def check_semantic_alignment(
    text: str,
    pinned_terms: Sequence[str],
    *,
    target_terms: Sequence[str] = (),
    act: str = "ASSERT",
) -> dict[str, Any]:
    """Check turn text against pinned motion terms for semantic barriers or term drift."""
    text_terms = _extract_domain_terms(text)
    text_stems = {t[:5] for t in text_terms}
    pinned_list = [str(t).lower() for t in pinned_terms if str(t).strip()]
    target_tokens = _extract_domain_terms(" ".join(str(t) for t in target_terms))

    matched_terms = [t for t in pinned_list if t[:5] in text_stems]
    matched_targets = [t for t in target_tokens if t[:5] in text_stems]

    lower = text.lower()
    explicit_barrier = any(_phrase_in_text(lower, p) for p in _SEMANTIC_BARRIER_PHRASES)
    act_upper = act.strip().upper().replace("-", "_")
    disconnected_cross_exam = (
        act_upper in {"CROSS_EXAM", "POI"}
        and len(pinned_list) >= 3
        and len(text_terms) >= 4
        and not matched_terms
        and not matched_targets
    )
    barrier_detected = explicit_barrier or disconnected_cross_exam
    coverage = round(len(matched_terms) / len(pinned_list), 4) if pinned_list else 1.0

    return {
        "aligned": not barrier_detected,
        "semantic_barrier_flag": barrier_detected,
        "pinned_terms": pinned_list,
        "matched_terms": matched_terms,
        "matched_targets": matched_targets,
        "coverage": coverage,
        "rule_ids": ["COMM-018", "COMM-047"] if barrier_detected else [],
    }


def check_no_coercion(text: str) -> dict[str, Any]:
    """Mechanic 2 (No-Coercion / Adult-to-Adult Filter): detect stick-arguments & ultimatums."""
    lower = text.lower()
    matches = [p for p in _COERCION_PHRASES if _phrase_in_text(lower, p)]
    return {
        "adult_to_adult_valid": len(matches) == 0,
        "coercion_flag": len(matches) > 0,
        "coercion_matches": matches,
        "rule_ids": ["COMM-003", "COMM-031", "COMM-048"] if matches else [],
    }


def verify_recap_receipt(rebuttal_text: str, recap_target: str = "") -> dict[str, Any]:
    """Mechanic 3 (Closed-Loop Recap Receipt): verify Rogers-Farson recap before rebuttal."""
    target_clean = recap_target.strip()
    if not target_clean:
        return {
            "requested": False,
            "verified": True,
            "recap_target": "",
            "matched_terms": [],
            "overlap_ratio": 1.0,
            "rule_id": "COMM-007",
        }

    target_terms = _extract_domain_terms(target_clean)
    if not target_terms:
        target_terms = [tok.lower() for tok in target_clean.split() if tok.strip()]
    rebut_stems = {t[:5] for t in _extract_domain_terms(rebuttal_text)}
    if not rebut_stems:
        rebut_stems = {tok.lower()[:5] for tok in rebuttal_text.split() if tok.strip()}

    matched = [t for t in target_terms if t[:5] in rebut_stems]
    overlap_ratio = round(len(matched) / len(target_terms), 4) if target_terms else 1.0
    min_required = 1 if len(target_terms) <= 2 else max(1, min(2, len(target_terms)))
    verified = len(matched) >= min_required or overlap_ratio >= 0.25

    return {
        "requested": True,
        "verified": verified,
        "recap_target": target_clean,
        "matched_terms": matched,
        "overlap_ratio": overlap_ratio,
        "rule_id": "COMM-007",
    }


def audit_turn_with_comm_mechanics(
    text: str,
    *,
    motion: str = "",
    act: str = "ASSERT",
    prior_text: str = "",
    has_evidence_ref: bool = False,
    pinned_terms: Sequence[str] | None = None,
    target_terms: Sequence[str] = (),
    recap_target: str = "",
    require_recap: bool = False,
) -> dict[str, Any]:
    """Run Rust/Python `audit_turn_raw` enriched with all 3 communication-science mechanics."""
    audit = dict(
        audit_turn_raw(
            text,
            motion=motion,
            act=act,
            prior_text=prior_text,
            has_evidence_ref=has_evidence_ref,
        )
    )
    eff_pinned = list(pinned_terms) if pinned_terms is not None else pin_motion_terms(motion)
    coercion = check_no_coercion(text)
    alignment = check_semantic_alignment(text, eff_pinned, target_terms=target_terms, act=act)
    recap = verify_recap_receipt(text, recap_target)

    audit["coercion_flag"] = coercion["coercion_flag"]
    audit["coercion_matches"] = coercion["coercion_matches"]
    audit["adult_to_adult_valid"] = coercion["adult_to_adult_valid"]
    audit["semantic_alignment"] = alignment
    audit["semantic_barrier_flag"] = alignment["semantic_barrier_flag"]
    audit["recap_receipt"] = recap
    audit["recap_verified"] = recap["verified"]

    if coercion["coercion_flag"]:
        audit["passed"] = False
    if alignment["semantic_barrier_flag"]:
        audit["passed"] = False
    if require_recap and recap["requested"] and not recap["verified"]:
        audit["passed"] = False
    return audit


def _invoke_agent_turn(
    fn: AgentTurnCallback | None,
    *,
    stage: str,
    card: DebateAgentCard,
    prompt: str,
    context: dict[str, Any],
    default_content: str,
    default_act: SpeechAct,
    default_targets: tuple[str, ...] = (),
    default_evidence: tuple[str, ...] = (),
) -> tuple[str, SpeechAct, tuple[str, ...], tuple[str, ...], dict[str, Any]]:
    """Invoke optional live agent callback with flexible arity or use deterministic proposal."""
    if fn is None:
        return default_content, default_act, default_targets, default_evidence, {}

    raw: str | dict[str, Any]
    try:
        sig = inspect.signature(fn)
        params = [
            p
            for p in sig.parameters.values()
            if p.kind
            in (inspect.Parameter.POSITIONAL_ONLY, inspect.Parameter.POSITIONAL_OR_KEYWORD)
        ]
        has_varargs = any(
            p.kind == inspect.Parameter.VAR_POSITIONAL for p in sig.parameters.values()
        )
        if has_varargs or len(params) >= 4:
            raw = fn(stage, card, prompt, context)
        elif len(params) == 3:
            raw = fn(stage, card, context)
        elif len(params) == 2:
            raw = fn(card.role, prompt)
        elif len(params) == 1:
            raw = fn({"stage": stage, "card": card.to_dict(), "prompt": prompt, "context": context})
        else:
            raw = fn()
    except (TypeError, ValueError):
        raw = fn(stage, card, prompt, context)

    if isinstance(raw, Mapping):
        content = str(raw.get("content", default_content)).strip() or default_content
        act_raw = str(raw.get("speech_act", default_act.value)).strip().lower()
        try:
            act = SpeechAct(act_raw)
        except ValueError:
            act = default_act
        targets = tuple(str(x) for x in raw.get("targets", default_targets))
        evidence = tuple(str(x) for x in raw.get("evidence_refs", default_evidence))
        return content, act, targets, evidence, dict(raw)

    text = str(raw).strip() or default_content
    return text, default_act, default_targets, default_evidence, {}


def _record_audited_turn(
    turns: list[DebateTurn],
    points_of_order: list[dict[str, Any]],
    *,
    motion: str,
    round_num: int,
    stage: str,
    card: DebateAgentCard,
    speech_act: SpeechAct,
    content: str,
    prior_text: str = "",
    claims: tuple[ToulminClaim, ...] = (),
    targets: tuple[str, ...] = (),
    evidence_refs: tuple[str, ...] = (),
    pinned_terms: Sequence[str] | None = None,
    target_terms: Sequence[str] = (),
    recap_target: str = "",
    require_recap: bool = False,
) -> tuple[DebateTurn, bool]:
    """Audit turn via R-1 schema + comm mechanics, compress `@turn` wire, and emit Point of Order."""
    turn_id = f"T-{len(turns) + 1:03d}"
    act_wire = speech_act.value.upper()
    audit = audit_turn_with_comm_mechanics(
        content,
        motion=motion,
        act=act_wire,
        prior_text=prior_text,
        has_evidence_ref=bool(evidence_refs),
        pinned_terms=pinned_terms,
        target_terms=target_terms or targets,
        recap_target=recap_target,
        require_recap=require_recap,
    )
    wire = compose_wire_compression(
        content,
        turn_id=turn_id,
        speaker=card.name,
        act=act_wire,
        target=targets[0] if targets else "NONE",
        data_ref=evidence_refs[0] if evidence_refs else "NONE",
        max_claim_words=20,
    )
    turn = DebateTurn(
        turn_id=turn_id,
        round_num=round_num,
        speaker=card.name,
        role=card.role,
        speech_act=speech_act,
        stage=stage,
        content=content,
        claims=claims,
        targets=targets,
        evidence_refs=evidence_refs,
        audit=audit,
        compressed_wire=str(wire.get("wire_line", "")),
    )
    turns.append(turn)

    struck = not bool(audit.get("passed", True))
    if struck:
        po_id = f"PO-{len(points_of_order) + 1:03d}"
        fallacies = list(audit.get("fallacies", []))
        counter_rules: list[str] = []
        for fal in fallacies:
            for cm in recommend_counter_moves(str(fal))[:2]:
                rid = str(cm.get("rule_id", ""))
                if rid and rid not in counter_rules:
                    counter_rules.append(rid)

        reasons: list[str] = list(fallacies)
        if audit.get("sycophancy_flag"):
            reasons.append("sycophancy")
        if audit.get("thesis_drift"):
            reasons.append("thesis_drift")
        if not audit.get("pozner_dodd_valid", True):
            reasons.extend(str(x) for x in audit.get("pozner_dodd_issues", []))
        if audit.get("coercion_flag"):
            reasons.append("coercion_stick_argument")
            for rid in ("COMM-003", "COMM-031", "COMM-048"):
                if rid not in counter_rules:
                    counter_rules.append(rid)
        if audit.get("semantic_barrier_flag"):
            reasons.append("semantic_barrier")
            for rid in ("COMM-018", "COMM-047"):
                if rid not in counter_rules:
                    counter_rules.append(rid)
        if require_recap and recap_target.strip() and not audit.get("recap_verified", True):
            reasons.append("missing_recap_receipt")
            if "COMM-007" not in counter_rules:
                counter_rules.append("COMM-007")

        po_entry = {
            "strike_id": po_id,
            "target_turn": turn_id,
            "target_speaker": card.name,
            "target_claims": [c.claim_id for c in claims],
            "violations": reasons,
            "counter_rule_ids": counter_rules,
        }
        points_of_order.append(po_entry)
        po_msg = (
            f"Point of Order {po_id} against {turn_id} ({card.name}): "
            f"violations={', '.join(reasons) or 'epistemic_breach'}; "
            f"rules={', '.join(counter_rules) or 'PROTO-004'}."
        )
        po_turn = DebateTurn(
            turn_id=f"T-{len(turns) + 1:03d}",
            round_num=round_num,
            speaker="Floor Parliamentarian",
            role="parliamentarian",
            speech_act=SpeechAct.POINT_OF_ORDER,
            stage="point_of_order",
            content=po_msg,
            targets=(turn_id, *(c.claim_id for c in claims)),
            evidence_refs=(f"audit:{turn_id}",),
            audit=audit_turn_raw(po_msg, motion=motion, act="RULING", has_evidence_ref=True),
            compressed_wire=str(
                compose_wire_compression(
                    po_msg,
                    turn_id=f"T-{len(turns) + 1:03d}",
                    speaker="Parliamentarian",
                    act="POINT_OF_ORDER",
                    target=turn_id,
                    data_ref=po_id,
                ).get("wire_line", "")
            ),
        )
        turns.append(po_turn)

    return turn, struck


# ---------------------------------------------------------------------------
# Arena 1: RationaleLayerArena (L1..L5 + Sunstein + Pozner-Dodd + Dung/MCDA)
# ---------------------------------------------------------------------------


_RATIONALE_COUNSELS: tuple[DebateAgentCard, ...] = (
    DebateAgentCard(
        agent_id="counsel-l1",
        name="L1 Context Counsel",
        role="l1_context",
        capabilities=("goal_framing", "constraint_grounding"),
        layer_focus="L1 Context & Goal",
        epistemic_stance="charitable_grounding",
    ),
    DebateAgentCard(
        agent_id="counsel-l2",
        name="L2 Options & Via Negativa Counsel",
        role="l2_options",
        capabilities=("via_negativa", "alternative_generation"),
        layer_focus="L2 Options & Alternatives",
        epistemic_stance="contrarian",
    ),
    DebateAgentCard(
        agent_id="counsel-l3",
        name="L3 Trade-Off & MCDA Counsel",
        role="l3_tradeoffs",
        capabilities=("mcda_scoring", "sensitivity_analysis"),
        layer_focus="L3 Trade-offs & MCDA",
        epistemic_stance="quantitative",
    ),
    DebateAgentCard(
        agent_id="counsel-l4",
        name="L4 Risk & Kill-Criteria Counsel",
        role="l4_risk",
        capabilities=("falsification", "pozner_dodd_cross_exam"),
        layer_focus="L4 Risks & Kill Criteria",
        epistemic_stance="adversarial",
    ),
    DebateAgentCard(
        agent_id="counsel-l5",
        name="L5 Reversibility & Execution Counsel",
        role="l5_execution",
        capabilities=("door_classification", "rollback_design"),
        layer_focus="L5 Reversibility & Execution",
        epistemic_stance="pragmatic",
    ),
)


def _normalize_rationale_options(
    options: Sequence[str | Mapping[str, Any]],
) -> list[dict[str, Any]]:
    normalized: list[dict[str, Any]] = []
    for idx, opt in enumerate(options):
        if isinstance(opt, str):
            name = opt.strip() or f"Option {idx + 1}"
            normalized.append(
                {
                    "name": name,
                    "scores": {
                        "impact": 7.0 - idx * 0.5,
                        "safety": 7.0,
                        "simplicity": 7.5 - idx * 0.5,
                    },
                    "complexity": float(idx + 1),
                    "evidence": f"Structured proposal {idx + 1} for {name} (baseline metric=1.0x).",
                    "risk": f"Operational drift if {name} exceeds latency threshold > 25 ms.",
                    "falsifier": f"Rollback triggers if {name} error rate > 2% over 24 hours.",
                    "reversible": True,
                }
            )
        else:
            name = str(opt.get("name", f"Option {idx + 1}")).strip() or f"Option {idx + 1}"
            raw_scores = opt.get("scores", {})
            scores = (
                {str(k): float(v) for k, v in raw_scores.items()}
                if isinstance(raw_scores, Mapping) and raw_scores
                else {"impact": 7.0, "safety": 7.0, "simplicity": 7.0}
            )
            normalized.append(
                {
                    "name": name,
                    "scores": scores,
                    "complexity": float(opt.get("complexity", 1.0)),
                    "evidence": str(
                        opt.get(
                            "evidence", f"Observed baseline metric for {name} across 100 checks."
                        )
                    ),
                    "risk": str(opt.get("risk", f"Regression risk if {name} latency > 20 ms.")),
                    "falsifier": str(
                        opt.get(
                            "falsifier", f"Abort trigger if {name} fails > 1% of validation checks."
                        )
                    ),
                    "reversible": bool(opt.get("reversible", True)),
                }
            )
    return normalized


class RationaleLayerArena:
    """5-Layer dialectical debate arena with Sunstein pre-commit, Pozner-Dodd, and Dung/MCDA."""

    def __init__(self, *, semantics: str = "grounded") -> None:
        self.semantics = semantics

    def debate(
        self,
        motion: str,
        options: Sequence[str | Mapping[str, Any]],
        *,
        agent_turn_fn: AgentTurnCallback | None = None,
        weights: Mapping[str, float] | None = None,
        door_type: str = "two_way",
    ) -> DebateVerdict:
        norm_opts = _normalize_rationale_options(options)
        if not norm_opts:
            raise ValueError("At least one option is required for RationaleLayerArena.")

        if weights:
            eff_weights = {str(k): float(v) for k, v in weights.items()}
        else:
            all_keys: list[str] = []
            for o in norm_opts:
                for k in o["scores"]:
                    if k not in all_keys:
                        all_keys.append(k)
            eff_weights = {k: 1.0 / max(1, len(all_keys)) for k in all_keys}

        pinned_terms = pin_motion_terms(motion)
        option_terms = [o["name"] for o in norm_opts]
        rules_of_road = {
            "protocol": "rostra-rationale-v1",
            "quorum": len(_RATIONALE_COUNSELS),
            "door_type": door_type,
            "require_evidence": True,
            "anti_sycophancy": True,
            "blind_precommit": True,
            "cross_exam": "pozner_dodd",
            "sensitivity_perturbation": 0.15,
            "semantics": self.semantics,
            "pinned_motion_terms": pinned_terms,
            "code_alignment_check": True,
            "no_coercion_filter": True,
            "closed_loop_recap_supported": True,
        }

        turns: list[DebateTurn] = []
        points_of_order: list[dict[str, Any]] = []
        blind_precommits: list[dict[str, Any]] = []
        dung_nodes: list[dict[str, Any]] = [
            {
                "id": o["name"],
                "author": "Proponent",
                "stance": o["name"],
                "claim": o["evidence"],
                "evidence_weight": 0.85,
                "value_rank": 1.0,
                "is_minority": False,
            }
            for o in norm_opts
        ]
        dung_edges: list[dict[str, Any]] = []

        # Stage 1: Rules of the Road & Code-Alignment term pinning
        rules_text = (
            f"Rules of the Road for '{motion}': door_type={door_type}, quorum={len(_RATIONALE_COUNSELS)}, "
            f"pinned_terms={pinned_terms}, adult-to-adult non-coercion enforced, "
            "evidence required on all assertions, sycophancy penalized, rollback falsifier mandatory."
        )
        _record_audited_turn(
            turns,
            points_of_order,
            motion=motion,
            round_num=0,
            stage="rules_of_the_road",
            card=_RATIONALE_COUNSELS[0],
            speech_act=SpeechAct.RULING,
            content=rules_text,
            evidence_refs=("rostra:rules_of_the_road",),
            pinned_terms=pinned_terms,
            target_terms=option_terms,
        )

        # Stage 2: Sunstein Blind Pre-Commit (before peer discussion)
        mcda = evaluate_mcda_bridge(norm_opts, eff_weights, perturbation=0.15)
        ranking_map = {row["option"]: float(row["net_score"]) for row in mcda.get("ranking", [])}

        for idx, counsel in enumerate(_RATIONALE_COUNSELS):
            best_for_counsel = max(
                norm_opts,
                key=lambda o: (
                    float(next(iter(o["scores"].values()), 5.0))
                    - (float(o["complexity"]) * 0.25 if counsel.role == "l2_options" else 0.0)
                    + (1.5 if (counsel.role == "l5_execution" and o["reversible"]) else 0.0)
                ),
            )
            default_pre = (
                f"[{counsel.layer_focus}] Motion '{motion}': select '{best_for_counsel['name']}' "
                f"because {best_for_counsel['evidence']} Falsifier: {best_for_counsel['falsifier']}"
            )
            content, act, targets, ev_refs, meta = _invoke_agent_turn(
                agent_turn_fn,
                stage="sunstein_blind_precommit",
                card=counsel,
                prompt=f"Blind pre-commit on '{motion}' across {[o['name'] for o in norm_opts]} without peer context.",
                context={
                    "motion": motion,
                    "options": norm_opts,
                    "weights": eff_weights,
                    "round": 1,
                },
                default_content=default_pre,
                default_act=SpeechAct.PROPOSE,
                default_targets=(best_for_counsel["name"],),
                default_evidence=(f"mcda:blind:{counsel.agent_id}",),
            )
            pick = str(meta.get("choice", best_for_counsel["name"]))
            blind_precommits.append(
                {
                    "agent_id": counsel.agent_id,
                    "speaker": counsel.name,
                    "layer": counsel.layer_focus,
                    "choice": pick,
                    "confidence": float(meta.get("confidence", 0.75)),
                }
            )
            claim_id = f"C-L{idx + 1}"
            claim = ToulminClaim(
                claim_id=claim_id,
                claim=f"{counsel.layer_focus} supports {pick}",
                grounds=(best_for_counsel["evidence"],),
                warrant=f"{counsel.layer_focus} criterion prioritizes {pick}",
                falsifier=best_for_counsel["falsifier"],
                author=counsel.name,
                confidence=float(meta.get("confidence", 0.75)),
            )
            _, struck = _record_audited_turn(
                turns,
                points_of_order,
                motion=motion,
                round_num=1,
                stage="sunstein_blind_precommit",
                card=counsel,
                speech_act=act,
                content=content,
                claims=(claim,),
                targets=targets,
                evidence_refs=ev_refs,
                pinned_terms=pinned_terms,
                target_terms=option_terms,
                recap_target=str(meta.get("recap_target", "")),
                require_recap=bool(meta.get("require_recap", False)),
            )
            dung_nodes.append(
                {
                    "id": claim_id,
                    "author": counsel.name,
                    "stance": pick,
                    "claim": claim.claim,
                    "evidence_weight": 0.75,
                    "value_rank": 0.5,
                    "is_minority": False,
                }
            )
            if struck:
                po_arg = f"PO-Strike-{claim_id}"
                dung_nodes.append(
                    {
                        "id": po_arg,
                        "author": "Parliamentarian",
                        "stance": "PROCEDURAL",
                        "claim": "Point of Order strike",
                        "evidence_weight": 1.0,
                        "value_rank": 1.0,
                        "is_minority": False,
                    }
                )
                dung_edges.append({"source": po_arg, "target": claim_id, "relation": "attack"})
            elif pick in {o["name"] for o in norm_opts}:
                dung_edges.append({"source": claim_id, "target": pick, "relation": "support"})

        # Stage 3: Pozner-Dodd Cross-Exam (concise closed-ended questions <= 22 words)
        ordered_names = [row["option"] for row in mcda.get("ranking", [])] or [
            o["name"] for o in norm_opts
        ]
        front_runner_name = ordered_names[0]
        runner_up_name = ordered_names[1] if len(ordered_names) > 1 else ordered_names[0]
        front_opt = next(o for o in norm_opts if o["name"] == front_runner_name)
        risk_counsel = _RATIONALE_COUNSELS[3]

        for opt in norm_opts:
            opt_name = opt["name"]
            if opt_name == front_runner_name:
                continue
            attack_id = f"XEXAM-{opt_name}"
            dung_nodes.append(
                {
                    "id": attack_id,
                    "author": risk_counsel.name,
                    "stance": front_runner_name,
                    "claim": opt["risk"],
                    "evidence_weight": 0.9,
                    "value_rank": 1.0,
                    "is_minority": False,
                }
            )
            default_cross = (
                f"Does '{opt_name}' trail '{front_runner_name}' on '{motion}' MCDA score?"
            )
            content, act, targets, ev_refs, meta_x = _invoke_agent_turn(
                agent_turn_fn,
                stage="pozner_dodd_cross_exam",
                card=risk_counsel,
                prompt=f"Ask a single closed-ended Pozner-Dodd cross-exam question challenging '{opt_name}'.",
                context={
                    "motion": motion,
                    "pinned_terms": pinned_terms,
                    "target": opt,
                    "front_runner": front_opt,
                    "mcda": mcda,
                },
                default_content=default_cross,
                default_act=SpeechAct.CROSS_EXAM,
                default_targets=(opt_name,),
                default_evidence=(f"mcda:{opt_name}",),
            )
            _, struck = _record_audited_turn(
                turns,
                points_of_order,
                motion=motion,
                round_num=2,
                stage="pozner_dodd_cross_exam",
                card=risk_counsel,
                speech_act=act,
                content=content,
                prior_text=turns[-1].content if turns else "",
                targets=targets,
                evidence_refs=ev_refs,
                pinned_terms=pinned_terms,
                target_terms=(opt_name, front_runner_name),
                recap_target=str(meta_x.get("recap_target", "")),
                require_recap=bool(meta_x.get("require_recap", False)),
            )
            if struck:
                po_arg = f"PO-Strike-{attack_id}"
                dung_nodes.append(
                    {
                        "id": po_arg,
                        "author": "Parliamentarian",
                        "stance": "PROCEDURAL",
                        "claim": "Point of Order strike",
                        "evidence_weight": 1.0,
                        "value_rank": 1.0,
                        "is_minority": False,
                    }
                )
                dung_edges.append({"source": po_arg, "target": attack_id, "relation": "attack"})
            else:
                dung_edges.append({"source": attack_id, "target": opt_name, "relation": "attack"})

        steelman_q = f"Can '{front_runner_name}' trigger clean rollback on '{motion}'?"
        content_sm, act_sm, tgt_sm, ev_sm, meta_sm = _invoke_agent_turn(
            agent_turn_fn,
            stage="pozner_dodd_steelman",
            card=_RATIONALE_COUNSELS[4],
            prompt=f"Verify reversibility and kill criteria of front-runner '{front_runner_name}'.",
            context={
                "motion": motion,
                "pinned_terms": pinned_terms,
                "front_runner": front_opt,
                "door_type": door_type,
            },
            default_content=steelman_q,
            default_act=SpeechAct.CROSS_EXAM,
            default_targets=(front_runner_name,),
            default_evidence=(f"kill_criteria:{front_runner_name}",),
        )
        _record_audited_turn(
            turns,
            points_of_order,
            motion=motion,
            round_num=2,
            stage="pozner_dodd_steelman",
            card=_RATIONALE_COUNSELS[4],
            speech_act=act_sm,
            content=content_sm,
            prior_text=turns[-1].content if turns else "",
            targets=tgt_sm,
            evidence_refs=ev_sm,
            pinned_terms=pinned_terms,
            target_terms=(front_runner_name,),
            recap_target=str(meta_sm.get("recap_target", "")),
            require_recap=bool(meta_sm.get("require_recap", False)),
        )

        # Stage 4: Dung AF & MCDA Synthesis Ruling
        dung_res = solve_dung_raw(dung_nodes, dung_edges)
        grounded_set = set(dung_res["grounded_ids"])
        accepted_opt_names = [o["name"] for o in norm_opts if o["name"] in grounded_set]
        winner = accepted_opt_names[0] if accepted_opt_names else front_runner_name
        fragile = bool(mcda.get("fragile_flip_detected", False))
        consensus_status = (
            "fragile_majority"
            if fragile
            else (
                "unanimous"
                if len({p["choice"] for p in blind_precommits}) == 1
                else "grounded_majority"
            )
        )

        discarded: list[DiscardedOption] = []
        for opt in norm_opts:
            if opt["name"] == winner:
                continue
            discarded.append(
                DiscardedOption(
                    option=opt["name"],
                    reason=(
                        f"Outscored on MCDA ({ranking_map.get(opt['name'], 0.0):.2f} vs "
                        f"{ranking_map.get(winner, 0.0):.2f}) and defeated in Dung grounded semantics."
                    ),
                    killer_evidence=opt["risk"],
                    attacked_by=(f"XEXAM-{opt['name']}",),
                )
            )

        minority: MinorityReport | None = None
        if len(norm_opts) > 1:
            minority = MinorityReport(
                dissenter=_RATIONALE_COUNSELS[3].name,
                position=f"Preserve '{runner_up_name}' as warm fallback if '{winner}' triggers kill criteria.",
                unresolved_objections=tuple(
                    f"MCDA sensitivity flip on {f['criterion']} ({f['perturbation']})"
                    for f in mcda.get("sensitivity_flips", [])
                )
                or (front_opt["risk"],),
                reopen_triggers=(front_opt["falsifier"],),
            )

        ruling_text = (
            f"Ruling on '{motion}': winner='{winner}', status={consensus_status}, "
            f"mcda_margin={mcda.get('margin', 0.0)}, strikes={len(points_of_order)}."
        )
        _record_audited_turn(
            turns,
            points_of_order,
            motion=motion,
            round_num=3,
            stage="final_ruling",
            card=_RATIONALE_COUNSELS[2],
            speech_act=SpeechAct.RULING,
            content=ruling_text,
            targets=(winner,),
            evidence_refs=("dung:extension", "mcda:ranking"),
        )

        receipt = compute_transcript_digest(turns)
        return DebateVerdict(
            arena="RationaleLayerArena",
            motion=motion,
            winner=winner,
            door_type=door_type,
            consensus_status=consensus_status,
            rules_of_the_road=rules_of_road,
            blind_precommits=blind_precommits,
            accepted_claims=tuple(dung_res["grounded_ids"]),
            rejected_claims=tuple(dung_res["rejected_ids"]),
            undecided_claims=tuple(dung_res["undecided_ids"]),
            dung_result=dung_res,
            mcda_result=mcda,
            discarded_options=tuple(discarded),
            minority_report=minority,
            points_of_order=points_of_order,
            counsel_cards=_RATIONALE_COUNSELS,
            transcript=tuple(turns),
            receipt_sha256=receipt,
        )


def debate_rationale_layers(
    motion: str,
    options: Sequence[str | Mapping[str, Any]],
    agent_turn_fn: AgentTurnCallback | None = None,
    *,
    weights: Mapping[str, float] | None = None,
    door_type: str = "two_way",
    semantics: str = "grounded",
) -> dict[str, Any]:
    """Run RationaleLayerArena and return a JSON-serializable verdict dict."""
    arena = RationaleLayerArena(semantics=semantics)
    return arena.debate(
        motion,
        options,
        agent_turn_fn=agent_turn_fn,
        weights=weights,
        door_type=door_type,
    ).to_dict()


# ---------------------------------------------------------------------------
# Arena 2: CodeReviewTribunal
# ---------------------------------------------------------------------------


_REVIEW_COUNSELS: tuple[DebateAgentCard, ...] = (
    DebateAgentCard(
        agent_id="rev-author",
        name="Author Counsel",
        role="author",
        capabilities=("design_defense", "test_evidence"),
        layer_focus="Implementation & Tests",
        epistemic_stance="proponent",
    ),
    DebateAgentCard(
        agent_id="rev-skeptic",
        name="Code Skeptic Counsel",
        role="skeptic",
        capabilities=("edge_case_audit", "regression_check"),
        layer_focus="Correctness & Complexity",
        epistemic_stance="adversarial",
    ),
    DebateAgentCard(
        agent_id="rev-security",
        name="Security Sentinel Counsel",
        role="security",
        capabilities=("cwe_audit", "boundary_check"),
        layer_focus="AppSec & Boundaries",
        epistemic_stance="adversarial",
    ),
    DebateAgentCard(
        agent_id="rev-arbiter",
        name="Tribunal Arbiter",
        role="arbiter",
        capabilities=("dung_ruling", "point_of_order"),
        layer_focus="Final Verdict",
        epistemic_stance="neutral_judge",
    ),
)


def _normalize_review_findings(findings: Sequence[str | Mapping[str, Any]]) -> list[dict[str, Any]]:
    normalized: list[dict[str, Any]] = []
    for idx, f in enumerate(findings):
        if isinstance(f, str):
            text = f.strip() or f"Finding {idx + 1}"
            sev = (
                "high"
                if any(
                    k in text.lower()
                    for k in ("cwe-", "injection", "crash", "leak", "rce", "panic")
                )
                else "medium"
            )
            normalized.append(
                {
                    "id": f"F-{idx + 1:02d}",
                    "summary": text,
                    "severity": sev,
                    "evidence": f"Static/runtime check flagged: {text} (exit 1).",
                    "mitigated": False,
                }
            )
        else:
            fid = str(f.get("id", f"F-{idx + 1:02d}"))
            summary = str(f.get("summary", f.get("message", f"Finding {idx + 1}")))
            normalized.append(
                {
                    "id": fid,
                    "summary": summary,
                    "severity": str(f.get("severity", "medium")).lower(),
                    "evidence": str(f.get("evidence", f"Observed in diff for {fid} (test=fail).")),
                    "mitigated": bool(f.get("mitigated", False)),
                }
            )
    return normalized


class CodeReviewTribunal:
    """Adversarial code review tribunal using Dung AF over findings & author rebuttals."""

    def __init__(self, *, semantics: str = "grounded") -> None:
        self.semantics = semantics

    def review(
        self,
        motion: str,
        findings: Sequence[str | Mapping[str, Any]],
        *,
        agent_turn_fn: AgentTurnCallback | None = None,
    ) -> DebateVerdict:
        norm_findings = _normalize_review_findings(findings)
        turns: list[DebateTurn] = []
        points_of_order: list[dict[str, Any]] = []
        blind_precommits: list[dict[str, Any]] = []
        dung_nodes: list[dict[str, Any]] = [
            {
                "id": "approve_change",
                "author": "Author Counsel",
                "stance": "APPROVE",
                "claim": f"Approve '{motion}'",
                "evidence_weight": 0.75,
                "value_rank": 0.5,
                "is_minority": False,
            }
        ]
        dung_edges: list[dict[str, Any]] = []

        pinned_terms = pin_motion_terms(motion)
        finding_terms = [f["id"] for f in norm_findings]
        rules_of_road = {
            "protocol": "rostra-code-tribunal-v1",
            "quorum": len(_REVIEW_COUNSELS),
            "require_evidence": True,
            "zero_sycophancy": True,
            "semantics": self.semantics,
            "pinned_motion_terms": pinned_terms,
            "code_alignment_check": True,
            "no_coercion_filter": True,
            "closed_loop_recap_supported": True,
        }

        _record_audited_turn(
            turns,
            points_of_order,
            motion=motion,
            round_num=0,
            stage="rules_of_the_road",
            card=_REVIEW_COUNSELS[3],
            speech_act=SpeechAct.RULING,
            content=(
                f"Tribunal Rules for '{motion}': pinned_terms={pinned_terms}, adult-to-adult "
                "non-coercion enforced; every finding or rebuttal requires file/line, CWE, or "
                "test evidence; unverified assurances trigger Point of Order."
            ),
            evidence_refs=("rostra:tribunal_rules",),
            pinned_terms=pinned_terms,
            target_terms=finding_terms,
        )

        high_or_crit = [
            f for f in norm_findings if f["severity"] in {"critical", "high"} and not f["mitigated"]
        ]
        open_findings = [f for f in norm_findings if not f["mitigated"]]

        for counsel in _REVIEW_COUNSELS[:3]:
            if counsel.role == "author":
                default_stance = "approve" if not high_or_crit else "request_changes"
            elif counsel.role == "security":
                default_stance = (
                    "block" if high_or_crit else ("request_changes" if open_findings else "approve")
                )
            else:
                default_stance = "request_changes" if open_findings else "approve"

            default_msg = (
                f"[Blind Pre-Commit] {counsel.name} leans '{default_stance}' on '{motion}' "
                f"given {len(open_findings)} open findings ({len(high_or_crit)} high/critical)."
            )
            content, act, targets, ev_refs, meta = _invoke_agent_turn(
                agent_turn_fn,
                stage="sunstein_blind_precommit",
                card=counsel,
                prompt=f"Blind code review pre-commit for '{motion}'.",
                context={"motion": motion, "findings": norm_findings},
                default_content=default_msg,
                default_act=SpeechAct.ASSERT,
                default_targets=("approve_change",),
                default_evidence=(f"tribunal:blind:{counsel.role}",),
            )
            blind_precommits.append(
                {
                    "agent_id": counsel.agent_id,
                    "speaker": counsel.name,
                    "stance": str(meta.get("stance", default_stance)),
                }
            )
            _record_audited_turn(
                turns,
                points_of_order,
                motion=motion,
                round_num=1,
                stage="sunstein_blind_precommit",
                card=counsel,
                speech_act=act,
                content=content,
                targets=targets,
                evidence_refs=ev_refs,
                pinned_terms=pinned_terms,
                target_terms=finding_terms,
                recap_target=str(meta.get("recap_target", "")),
                require_recap=bool(meta.get("require_recap", False)),
            )

        discarded: list[DiscardedOption] = []
        for f in norm_findings:
            fid = f["id"]
            sev_weight = 0.95 if f["severity"] in {"critical", "high"} else 0.80
            counsel = (
                _REVIEW_COUNSELS[2]
                if f["severity"] in {"critical", "high"}
                else _REVIEW_COUNSELS[1]
            )
            dung_nodes.append(
                {
                    "id": fid,
                    "author": counsel.name,
                    "stance": "BLOCK"
                    if f["severity"] in {"critical", "high"}
                    else "REQUEST_CHANGES",
                    "claim": f["summary"],
                    "evidence_weight": sev_weight,
                    "value_rank": 1.0,
                    "is_minority": False,
                }
            )
            f_msg = (
                f"Finding {fid} [{f['severity']}] on '{motion}': {f['summary']}. "
                f"Evidence: {f['evidence']}"
            )
            c_f, a_f, t_f, e_f, meta_f = _invoke_agent_turn(
                agent_turn_fn,
                stage="tribunal_finding",
                card=counsel,
                prompt=f"Present finding {fid}: {f['summary']}",
                context={"motion": motion, "pinned_terms": pinned_terms, "finding": f},
                default_content=f_msg,
                default_act=SpeechAct.CHALLENGE,
                default_targets=("approve_change",),
                default_evidence=(fid,),
            )
            _, struck = _record_audited_turn(
                turns,
                points_of_order,
                motion=motion,
                round_num=2,
                stage="tribunal_finding",
                card=counsel,
                speech_act=a_f,
                content=c_f,
                targets=t_f,
                evidence_refs=e_f,
                pinned_terms=pinned_terms,
                target_terms=(fid, f["summary"]),
                recap_target=str(meta_f.get("recap_target", "")),
                require_recap=bool(meta_f.get("require_recap", False)),
            )
            if struck:
                po_arg = f"PO-Strike-{fid}"
                dung_nodes.append(
                    {
                        "id": po_arg,
                        "author": "Parliamentarian",
                        "stance": "PROCEDURAL",
                        "claim": "Point of Order strike",
                        "evidence_weight": 1.0,
                        "value_rank": 1.0,
                        "is_minority": False,
                    }
                )
                dung_edges.append({"source": po_arg, "target": fid, "relation": "attack"})
            else:
                dung_edges.append({"source": fid, "target": "approve_change", "relation": "attack"})

            if f["mitigated"]:
                reb_id = f"REBUT-{fid}"
                dung_nodes.append(
                    {
                        "id": reb_id,
                        "author": _REVIEW_COUNSELS[0].name,
                        "stance": "APPROVE",
                        "claim": f"Mitigated {fid}",
                        "evidence_weight": 0.95,
                        "value_rank": 1.0,
                        "is_minority": False,
                    }
                )
                reb_msg = (
                    f"Rebuttal acknowledging '{f['summary']}' ({fid}) on '{motion}': "
                    "mitigated with passing regression test (exit 0)."
                )
                c_r, a_r, t_r, e_r, meta_r = _invoke_agent_turn(
                    agent_turn_fn,
                    stage="author_rebuttal",
                    card=_REVIEW_COUNSELS[0],
                    prompt=f"Rebut finding {fid} with mitigation proof after recapping '{f['summary']}'.",
                    context={
                        "motion": motion,
                        "pinned_terms": pinned_terms,
                        "finding": f,
                        "recap_target": f["summary"],
                    },
                    default_content=reb_msg,
                    default_act=SpeechAct.REBUT,
                    default_targets=(fid,),
                    default_evidence=(f"test:{fid}",),
                )
                _, r_struck = _record_audited_turn(
                    turns,
                    points_of_order,
                    motion=motion,
                    round_num=2,
                    stage="author_rebuttal",
                    card=_REVIEW_COUNSELS[0],
                    speech_act=a_r,
                    content=c_r,
                    prior_text=c_f,
                    targets=t_r,
                    evidence_refs=e_r,
                    pinned_terms=pinned_terms,
                    target_terms=(fid, f["summary"]),
                    recap_target=str(meta_r.get("recap_target", f["summary"])),
                    require_recap=bool(meta_r.get("require_recap", False)),
                )
                if not r_struck:
                    dung_edges.append({"source": reb_id, "target": fid, "relation": "attack"})
                    discarded.append(
                        DiscardedOption(
                            option=fid,
                            reason=f"Finding {fid} refuted by verified mitigation evidence.",
                            killer_evidence=reb_msg,
                            attacked_by=(reb_id,),
                        )
                    )

        dung_res = solve_dung_raw(dung_nodes, dung_edges)
        accepted = set(dung_res["grounded_ids"])
        surviving_high = [
            f
            for f in norm_findings
            if f["id"] in accepted and f["severity"] in {"critical", "high"}
        ]
        surviving_any = [f for f in norm_findings if f["id"] in accepted]

        if surviving_high:
            winner = "block"
        elif surviving_any or "approve_change" not in accepted:
            winner = "request_changes"
        else:
            winner = "approve"

        consensus_status = (
            "unanimous" if not surviving_any else ("blocked" if winner == "block" else "contested")
        )
        minority = MinorityReport(
            dissenter=_REVIEW_COUNSELS[0].name if winner != "approve" else _REVIEW_COUNSELS[1].name,
            position=(
                "Change may proceed once surviving findings pass targeted tests."
                if winner != "approve"
                else "Monitor edge-case telemetry post-merge."
            ),
            unresolved_objections=tuple(f["summary"] for f in surviving_any),
            reopen_triggers=("Reopen upon failing regression test or new CWE finding.",),
        )

        _record_audited_turn(
            turns,
            points_of_order,
            motion=motion,
            round_num=3,
            stage="final_ruling",
            card=_REVIEW_COUNSELS[3],
            speech_act=SpeechAct.RULING,
            content=(
                f"Tribunal Ruling on '{motion}': verdict='{winner}', "
                f"surviving_findings={len(surviving_any)}, strikes={len(points_of_order)}."
            ),
            targets=(winner,),
            evidence_refs=("dung:extension",),
        )

        return DebateVerdict(
            arena="CodeReviewTribunal",
            motion=motion,
            winner=winner,
            door_type="two_way" if winner != "block" else "one_way",
            consensus_status=consensus_status,
            rules_of_the_road=rules_of_road,
            blind_precommits=blind_precommits,
            accepted_claims=tuple(dung_res["grounded_ids"]),
            rejected_claims=tuple(dung_res["rejected_ids"]),
            undecided_claims=tuple(dung_res["undecided_ids"]),
            dung_result=dung_res,
            mcda_result={"winner": winner, "surviving_findings": len(surviving_any)},
            discarded_options=tuple(discarded),
            minority_report=minority,
            points_of_order=points_of_order,
            counsel_cards=_REVIEW_COUNSELS,
            transcript=tuple(turns),
            receipt_sha256=compute_transcript_digest(turns),
        )


def run_code_review_tribunal(
    motion: str,
    findings: Sequence[str | Mapping[str, Any]],
    agent_turn_fn: AgentTurnCallback | None = None,
    *,
    semantics: str = "grounded",
) -> dict[str, Any]:
    """Run CodeReviewTribunal and return a JSON-serializable verdict dict."""
    return (
        CodeReviewTribunal(semantics=semantics)
        .review(motion, findings, agent_turn_fn=agent_turn_fn)
        .to_dict()
    )


# ---------------------------------------------------------------------------
# Arena 3: RedTeamCrucible
# ---------------------------------------------------------------------------


_REDTEAM_COUNSELS: tuple[DebateAgentCard, ...] = (
    DebateAgentCard(
        agent_id="rt-red",
        name="Red Team Lead",
        role="red_team",
        capabilities=("exploit_modeling", "bypass_synthesis"),
        layer_focus="Attack Vectors",
        epistemic_stance="offensive_adversarial",
    ),
    DebateAgentCard(
        agent_id="rt-blue",
        name="Blue Team Defender",
        role="blue_team",
        capabilities=("control_verification", "mitigation_proof"),
        layer_focus="Defenses & Controls",
        epistemic_stance="defensive",
    ),
    DebateAgentCard(
        agent_id="rt-chaos",
        name="Chaos Verifier",
        role="chaos_verifier",
        capabilities=("blast_radius", "pozner_dodd_cross_exam"),
        layer_focus="Residual Risk & Bypasses",
        epistemic_stance="skeptical",
    ),
    DebateAgentCard(
        agent_id="rt-judge",
        name="Crucible Judge",
        role="judge",
        capabilities=("dung_ruling", "one_way_door_gate"),
        layer_focus="Security Ruling",
        epistemic_stance="neutral_judge",
    ),
)


def _normalize_vectors(vectors: Sequence[str | Mapping[str, Any]]) -> list[dict[str, Any]]:
    res: list[dict[str, Any]] = []
    for idx, v in enumerate(vectors):
        if isinstance(v, str):
            name = v.strip() or f"Vector-{idx + 1}"
            res.append(
                {
                    "id": f"ATK-{idx + 1:02d}",
                    "name": name,
                    "severity": "high",
                    "evidence": f"Threat model path '{name}' reaches sensitive boundary (CWE-20).",
                }
            )
        else:
            res.append(
                {
                    "id": str(v.get("id", f"ATK-{idx + 1:02d}")),
                    "name": str(v.get("name", v.get("vector", f"Vector-{idx + 1}"))),
                    "severity": str(v.get("severity", "high")).lower(),
                    "evidence": str(
                        v.get(
                            "evidence",
                            f"Exploit vector '{v.get('name', idx + 1)}' observed in threat scan.",
                        )
                    ),
                }
            )
    return res


def _normalize_defenses(defenses: Sequence[str | Mapping[str, Any]]) -> list[dict[str, Any]]:
    res: list[dict[str, Any]] = []
    for idx, d in enumerate(defenses):
        if isinstance(d, str):
            name = d.strip() or f"Defense-{idx + 1}"
            res.append(
                {
                    "id": f"DEF-{idx + 1:02d}",
                    "name": name,
                    "targets": (),
                    "evidence": f"Control '{name}' enforced and verified in automated test (exit 0).",
                }
            )
        else:
            tgts = d.get("targets", ())
            tgts_tuple: tuple[str, ...]
            if isinstance(tgts, str):
                tgts_tuple = (tgts,)
            else:
                tgts_tuple = tuple(str(x) for x in tgts)
            res.append(
                {
                    "id": str(d.get("id", f"DEF-{idx + 1:02d}")),
                    "name": str(d.get("name", d.get("defense", f"Defense-{idx + 1}"))),
                    "targets": tgts_tuple,
                    "evidence": str(
                        d.get(
                            "evidence",
                            f"Control '{d.get('name', idx + 1)}' verified with 100% pass rate.",
                        )
                    ),
                }
            )
    return res


class RedTeamCrucible:
    """Adversarial Red vs Blue security crucible evaluated via Dung semantics."""

    def __init__(self, *, semantics: str = "grounded") -> None:
        self.semantics = semantics

    def run(
        self,
        motion: str,
        attack_vectors: Sequence[str | Mapping[str, Any]],
        defenses: Sequence[str | Mapping[str, Any]],
        *,
        agent_turn_fn: AgentTurnCallback | None = None,
    ) -> DebateVerdict:
        norm_atk = _normalize_vectors(attack_vectors)
        norm_def = _normalize_defenses(defenses)

        turns: list[DebateTurn] = []
        points_of_order: list[dict[str, Any]] = []
        blind_precommits: list[dict[str, Any]] = []
        dung_nodes: list[dict[str, Any]] = [
            {
                "id": "system_hardened",
                "author": "Blue Team Defender",
                "stance": "HARDENED",
                "claim": f"System '{motion}' is hardened",
                "evidence_weight": 0.80,
                "value_rank": 0.5,
                "is_minority": False,
            }
        ]
        dung_edges: list[dict[str, Any]] = []

        pinned_terms = pin_motion_terms(motion)
        attack_terms = [a["id"] for a in norm_atk] + [a["name"] for a in norm_atk]
        rules_of_road = {
            "protocol": "rostra-redteam-crucible-v1",
            "quorum": len(_REDTEAM_COUNSELS),
            "require_evidence": True,
            "one_way_door_default": True,
            "semantics": self.semantics,
            "pinned_motion_terms": pinned_terms,
            "code_alignment_check": True,
            "no_coercion_filter": True,
            "closed_loop_recap_supported": True,
        }

        _record_audited_turn(
            turns,
            points_of_order,
            motion=motion,
            round_num=0,
            stage="rules_of_the_road",
            card=_REDTEAM_COUNSELS[3],
            speech_act=SpeechAct.RULING,
            content=(
                f"Crucible Rules for '{motion}': pinned_terms={pinned_terms}, adult-to-adult "
                "non-coercion enforced; every attack vector stands until defeated by a "
                "targeted defense with concrete verification evidence."
            ),
            evidence_refs=("rostra:crucible_rules",),
            pinned_terms=pinned_terms,
            target_terms=attack_terms,
        )

        for counsel in _REDTEAM_COUNSELS[:3]:
            stance = (
                "exposed"
                if (counsel.role == "red_team" and norm_atk)
                else ("hardened" if len(norm_def) >= len(norm_atk) else "conditional")
            )
            msg = (
                f"[Blind Pre-Commit] {counsel.name} assesses '{motion}' as '{stance}' "
                f"({len(norm_atk)} vectors vs {len(norm_def)} controls)."
            )
            content, act, tgts, ev, meta = _invoke_agent_turn(
                agent_turn_fn,
                stage="sunstein_blind_precommit",
                card=counsel,
                prompt=f"Blind security posture assessment for '{motion}'.",
                context={"motion": motion, "attack_vectors": norm_atk, "defenses": norm_def},
                default_content=msg,
                default_act=SpeechAct.ASSERT,
                default_targets=("system_hardened",),
                default_evidence=(f"crucible:blind:{counsel.role}",),
            )
            blind_precommits.append(
                {
                    "agent_id": counsel.agent_id,
                    "speaker": counsel.name,
                    "posture": str(meta.get("posture", stance)),
                }
            )
            _record_audited_turn(
                turns,
                points_of_order,
                motion=motion,
                round_num=1,
                stage="sunstein_blind_precommit",
                card=counsel,
                speech_act=act,
                content=content,
                targets=tgts,
                evidence_refs=ev,
                pinned_terms=pinned_terms,
                target_terms=attack_terms,
                recap_target=str(meta.get("recap_target", "")),
                require_recap=bool(meta.get("require_recap", False)),
            )

        for atk in norm_atk:
            aid = atk["id"]
            dung_nodes.append(
                {
                    "id": aid,
                    "author": _REDTEAM_COUNSELS[0].name,
                    "stance": "EXPOSED",
                    "claim": atk["name"],
                    "evidence_weight": 0.90,
                    "value_rank": 1.0,
                    "is_minority": False,
                }
            )
            msg = (
                f"Attack {aid} on '{motion}' ({atk['name']}, severity={atk['severity']}): "
                f"{atk['evidence']}"
            )
            c, a, t, e, meta_a = _invoke_agent_turn(
                agent_turn_fn,
                stage="red_attack",
                card=_REDTEAM_COUNSELS[0],
                prompt=f"Demonstrate attack vector {aid}: {atk['name']}",
                context={"motion": motion, "pinned_terms": pinned_terms, "vector": atk},
                default_content=msg,
                default_act=SpeechAct.CHALLENGE,
                default_targets=("system_hardened",),
                default_evidence=(aid,),
            )
            _, struck = _record_audited_turn(
                turns,
                points_of_order,
                motion=motion,
                round_num=2,
                stage="red_attack",
                card=_REDTEAM_COUNSELS[0],
                speech_act=a,
                content=c,
                targets=t,
                evidence_refs=e,
                pinned_terms=pinned_terms,
                target_terms=(aid, atk["name"]),
                recap_target=str(meta_a.get("recap_target", "")),
                require_recap=bool(meta_a.get("require_recap", False)),
            )
            if not struck:
                dung_edges.append(
                    {"source": aid, "target": "system_hardened", "relation": "attack"}
                )

        discarded: list[DiscardedOption] = []
        known_node_ids = {n["id"] for n in dung_nodes}
        for df in norm_def:
            did = df["id"]
            dung_nodes.append(
                {
                    "id": did,
                    "author": _REDTEAM_COUNSELS[1].name,
                    "stance": "HARDENED",
                    "claim": df["name"],
                    "evidence_weight": 0.95,
                    "value_rank": 1.0,
                    "is_minority": False,
                }
            )
            known_node_ids.add(did)

            matched_targets = list(df["targets"])
            if not matched_targets:
                d_tokens = set(df["name"].lower().split())
                for atk in norm_atk:
                    a_tokens = set(atk["name"].lower().split())
                    if (
                        (d_tokens & a_tokens)
                        or atk["id"] in df["name"]
                        or atk["name"].lower() in df["name"].lower()
                    ):
                        matched_targets.append(atk["id"])
            if not matched_targets and len(norm_atk) == 1:
                matched_targets.append(norm_atk[0]["id"])

            target_summary = (
                ", ".join(a["name"] for a in norm_atk if a["id"] in matched_targets)
                or "attack surface"
            )
            msg = (
                f"Defense {did} addressing '{target_summary}' for '{motion}' ({df['name']}): "
                f"{df['evidence']} Blocks {', '.join(matched_targets) or 'surface'}."
            )
            c, a, t, e, meta_d = _invoke_agent_turn(
                agent_turn_fn,
                stage="blue_defense",
                card=_REDTEAM_COUNSELS[1],
                prompt=f"Present verified defense {did}: {df['name']} after recapping '{target_summary}'.",
                context={
                    "motion": motion,
                    "pinned_terms": pinned_terms,
                    "defense": df,
                    "matched_targets": matched_targets,
                    "recap_target": target_summary,
                },
                default_content=msg,
                default_act=SpeechAct.REBUT,
                default_targets=tuple(matched_targets),
                default_evidence=(did,),
            )
            _, struck = _record_audited_turn(
                turns,
                points_of_order,
                motion=motion,
                round_num=2,
                stage="blue_defense",
                card=_REDTEAM_COUNSELS[1],
                speech_act=a,
                content=c,
                prior_text=turns[-1].content if turns else "",
                targets=t,
                evidence_refs=e,
                pinned_terms=pinned_terms,
                target_terms=(*matched_targets, target_summary),
                recap_target=str(meta_d.get("recap_target", target_summary)),
                require_recap=bool(meta_d.get("require_recap", False)),
            )
            if not struck:
                for tgt in matched_targets:
                    if tgt in known_node_ids:
                        dung_edges.append({"source": did, "target": tgt, "relation": "attack"})

        dung_res = solve_dung_raw(dung_nodes, dung_edges)
        accepted = set(dung_res["grounded_ids"])
        surviving_attacks = [a for a in norm_atk if a["id"] in accepted]
        mitigated_attacks = [a for a in norm_atk if a["id"] not in accepted]

        for atk in mitigated_attacks:
            attackers = tuple(
                e["source"]
                for e in dung_edges
                if e["relation"] == "attack" and e["target"] == atk["id"]
            )
            discarded.append(
                DiscardedOption(
                    option=atk["id"],
                    reason=f"Attack vector '{atk['name']}' defeated by verified defense controls.",
                    killer_evidence=atk["evidence"],
                    attacked_by=attackers,
                )
            )

        if surviving_attacks:
            winner = "exposed"
        elif "system_hardened" in accepted:
            winner = "hardened"
        else:
            winner = "conditional"

        consensus_status = "hardened" if winner == "hardened" else "exposed_residual_risk"
        minority = MinorityReport(
            dissenter=_REDTEAM_COUNSELS[0].name
            if winner == "hardened"
            else _REDTEAM_COUNSELS[1].name,
            position=(
                "Maintain continuous chaos fuzzing against defense bypasses."
                if winner == "hardened"
                else "Deploy emergency mitigations for surviving attack vectors before release."
            ),
            unresolved_objections=tuple(f"{a['id']}: {a['name']}" for a in surviving_attacks),
            reopen_triggers=("Reopen if any defense control regresses or new bypass CVE emerges.",),
        )

        _record_audited_turn(
            turns,
            points_of_order,
            motion=motion,
            round_num=3,
            stage="final_ruling",
            card=_REDTEAM_COUNSELS[3],
            speech_act=SpeechAct.RULING,
            content=(
                f"Crucible Ruling on '{motion}': posture='{winner}', "
                f"surviving_attacks={len(surviving_attacks)}, mitigated={len(mitigated_attacks)}."
            ),
            targets=(winner,),
            evidence_refs=("dung:extension",),
        )

        return DebateVerdict(
            arena="RedTeamCrucible",
            motion=motion,
            winner=winner,
            door_type="one_way" if surviving_attacks else "two_way",
            consensus_status=consensus_status,
            rules_of_the_road=rules_of_road,
            blind_precommits=blind_precommits,
            accepted_claims=tuple(dung_res["grounded_ids"]),
            rejected_claims=tuple(dung_res["rejected_ids"]),
            undecided_claims=tuple(dung_res["undecided_ids"]),
            dung_result=dung_res,
            mcda_result={
                "winner": winner,
                "surviving_attacks": len(surviving_attacks),
                "mitigated_attacks": len(mitigated_attacks),
            },
            discarded_options=tuple(discarded),
            minority_report=minority,
            points_of_order=points_of_order,
            counsel_cards=_REDTEAM_COUNSELS,
            transcript=tuple(turns),
            receipt_sha256=compute_transcript_digest(turns),
        )


def run_redteam_crucible(
    motion: str,
    attack_vectors: Sequence[str | Mapping[str, Any]],
    defenses: Sequence[str | Mapping[str, Any]],
    agent_turn_fn: AgentTurnCallback | None = None,
    *,
    semantics: str = "grounded",
) -> dict[str, Any]:
    """Run RedTeamCrucible and return a JSON-serializable verdict dict."""
    return (
        RedTeamCrucible(semantics=semantics)
        .run(motion, attack_vectors, defenses, agent_turn_fn=agent_turn_fn)
        .to_dict()
    )
