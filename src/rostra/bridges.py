"""Optional dynamic bridges to rationale-engine, eloquence-engine, pause-effect, and ste-writer."""

from __future__ import annotations

import importlib
import logging
from collections.abc import Mapping, Sequence
from typing import Any

from .rust_core import audit_turn_raw, compress_wire_raw

_LOGGER = logging.getLogger(__name__)


def _try_import(module_name: str) -> Any | None:
    try:
        return importlib.import_module(module_name)
    except ImportError:
        _LOGGER.debug("Optional module '%s' unavailable", module_name)
        return None


def available_bridges() -> dict[str, bool]:
    """Report availability of optional sibling OSS packages."""
    return {
        "rationale_engine": _try_import("rationale_engine") is not None,
        "eloquence_engine": _try_import("eloquence_engine") is not None,
        "pause_effect": _try_import("pause_effect") is not None,
        "ste_writer": _try_import("ste_writer") is not None,
    }


_ENCYCLOPEDIC_SURFACES: frozenset[str] = frozenset(
    {
        "encyclopedic_article",
        "encyclopedic",
        "encyclopedia",
        "encyclopedic_entry",
        "\u0435\u043d\u0446\u0438\u043a\u043b\u043e\u043f\u0435\u0434\u0438\u0447\u043d\u0430_\u0441\u0442\u0430\u0442\u0442\u044f",
    }
)


def audit_ste_bridge(text: str, target_surface: str = "general") -> dict[str, Any]:
    """Run STE-100 & anti-fluff compliance audit via ste_writer / eloquence_engine or fallback."""
    ste_mod = _try_import("ste_writer")
    eloq_mod = _try_import("eloquence_engine")
    norm_surface = str(target_surface or "general").strip().lower()
    if norm_surface in _ENCYCLOPEDIC_SURFACES:
        norm_surface = "encyclopedic_article"

    details: dict[str, Any] = {
        "source": "rostra.fallback",
        "ste_score": 100.0,
        "ai_fluff_count": 0,
        "passive_voice_count": 0,
        "passed": True,
    }

    if norm_surface == "encyclopedic_article" and eloq_mod is not None:
        audit_fn = getattr(eloq_mod, "audit_eloquence", None) or getattr(
            eloq_mod, "audit_human_presentation", None
        )
        if callable(audit_fn):
            try:
                rep = audit_fn(text, target_surface="encyclopedic_article")
                details["source"] = "eloquence_engine"
                details["ste_score"] = float(rep.get("score", 100.0))
                details["passed"] = bool(rep.get("passed", True))
                return details
            except Exception:
                _LOGGER.debug(
                    "eloquence_engine encyclopedic audit fallback triggered", exc_info=True
                )

    if ste_mod is not None and hasattr(ste_mod, "audit_text"):
        try:
            rep = ste_mod.audit_text(text)
            details["source"] = "ste_writer"
            details["ste_score"] = float(rep.get("ste_compliance_score", 100.0))
            details["ai_fluff_count"] = int(rep.get("ai_fluff_count", 0))
            details["passive_voice_count"] = int(rep.get("passive_voice_count", 0))
            details["passed"] = details["ste_score"] >= 70.0 and details["ai_fluff_count"] == 0
            return details
        except Exception:
            _LOGGER.debug("ste_writer.audit_text fallback triggered", exc_info=True)

    if eloq_mod is not None and hasattr(eloq_mod, "audit_ste100"):
        try:
            rep = eloq_mod.audit_ste100(text, mode="strict")
            details["source"] = "eloquence_engine"
            details["ste_score"] = float(rep.get("score", 100.0))
            details["passed"] = bool(rep.get("passed", True))
            return details
        except Exception:
            _LOGGER.debug("eloquence_engine.audit_ste100 fallback triggered", exc_info=True)

    turn_audit = audit_turn_raw(text, act="CLAIM")
    details["passed"] = bool(turn_audit.get("passed", True))
    details["ste_score"] = 100.0 if details["passed"] else 60.0
    return details


def compose_wire_compression(
    text: str,
    *,
    turn_id: str = "T0",
    speaker: str = "Agent",
    act: str = "CLAIM",
    target: str = "NONE",
    data_ref: str = "NONE",
    warrant: str = "",
    max_claim_words: int = 20,
    target_ratio: float = 0.35,
) -> dict[str, Any]:
    """Compose pause-effect skeletonization + STE-100 lexical compression + rostra `@turn` wire."""
    clean = str(text or "").strip()
    if not clean:
        res = compress_wire_raw(
            "",
            turn_id=turn_id,
            speaker=speaker,
            act=act,
            target=target,
            data_ref=data_ref,
            warrant=warrant,
            max_claim_words=max_claim_words,
        )
        return {**res, "bridges_used": [], "ste_score": 100.0}

    bridges_used: list[str] = []
    working = clean

    pe_mod = _try_import("pause_effect")
    if (
        pe_mod is not None
        and hasattr(pe_mod, "compress_context")
        and len(working.split()) > max_claim_words
    ):
        try:
            skel = pe_mod.compress_context(working, target_ratio=max(0.25, target_ratio))
            skel_text = getattr(skel, "skeleton_text", "")
            if isinstance(skel_text, str) and skel_text.strip():
                working = skel_text.strip()
                bridges_used.append("pause_effect")
        except Exception:
            _LOGGER.debug("pause_effect.compress_context fallback triggered", exc_info=True)

    wire_res = compress_wire_raw(
        working,
        turn_id=turn_id,
        speaker=speaker,
        act=act,
        target=target,
        data_ref=data_ref,
        warrant=warrant,
        max_claim_words=max_claim_words,
    )

    ste_info = audit_ste_bridge(str(wire_res.get("clean_claim", "")))
    if ste_info["source"] != "rostra.fallback":
        bridges_used.append(ste_info["source"])

    return {
        **wire_res,
        "ste_score": ste_info["ste_score"],
        "bridges_used": bridges_used,
    }


def evaluate_mcda_bridge(
    options: Sequence[Mapping[str, Any]],
    weights: Mapping[str, float],
    *,
    perturbation: float = 0.15,
) -> dict[str, Any]:
    """Evaluate MCDA trade-offs via rationale_engine if installed, else built-in parity."""
    re_mod = _try_import("rationale_engine")
    if re_mod is not None and hasattr(re_mod, "evaluate_tradeoff_matrix"):
        try:
            res = re_mod.evaluate_tradeoff_matrix(options, weights, perturbation=perturbation)
            return {**dict(res), "source": "rationale_engine"}
        except Exception:
            _LOGGER.debug(
                "rationale_engine.evaluate_tradeoff_matrix fallback triggered", exc_info=True
            )

    if not options or not weights:
        return {
            "winner": options[0].get("name", "") if options else "",
            "margin": 0.0,
            "fragile_flip_detected": False,
            "sensitivity_flips": [],
            "ranking": [],
            "source": "rostra.builtin",
        }

    total_w = sum(max(0.0, float(v)) for v in weights.values()) or 1.0
    norm_w = {str(k): max(0.0, float(v)) / total_w for k, v in weights.items()}

    def _rank(w_map: dict[str, float]) -> list[dict[str, Any]]:
        rows: list[dict[str, Any]] = []
        for opt in options:
            name = str(opt.get("name", "Option"))
            scores = opt.get("scores", {})
            raw = sum(w_map[c] * float(scores.get(c, 0.0)) for c in w_map)
            comp = float(opt.get("complexity", 0.0)) * 0.10
            rows.append(
                {
                    "option": name,
                    "raw_weighted_score": round(raw, 4),
                    "net_score": round(raw - comp, 4),
                    "complexity_penalty": round(comp, 4),
                }
            )
        rows.sort(key=lambda r: float(r["net_score"]), reverse=True)
        return rows

    baseline = _rank(norm_w)
    winner = str(baseline[0]["option"])
    margin = (
        round(float(baseline[0]["net_score"]) - float(baseline[1]["net_score"]), 4)
        if len(baseline) > 1
        else round(float(baseline[0]["net_score"]), 4)
    )
    flips: list[dict[str, Any]] = []
    pct = max(0.01, min(float(perturbation), 0.50))
    if len(baseline) > 1:
        for crit in norm_w:
            for factor, label in (
                (1.0 + pct, f"+{int(pct * 100)}%"),
                (1.0 - pct, f"-{int(pct * 100)}%"),
            ):
                p_w = dict(norm_w)
                p_w[crit] = max(0.0001, p_w[crit] * factor)
                s = sum(p_w.values())
                p_w = {k: v / s for k, v in p_w.items()}
                p_rank = _rank(p_w)
                if p_rank[0]["option"] != winner:
                    flips.append(
                        {
                            "criterion": crit,
                            "perturbation": label,
                            "new_winner": p_rank[0]["option"],
                        }
                    )

    return {
        "winner": winner,
        "margin": margin,
        "fragile_flip_detected": bool(flips),
        "sensitivity_flips": flips,
        "ranking": baseline,
        "source": "rostra.builtin",
    }
