"""rostra: Dialectical multi-agent debate protocol, Dung argumentation solver, and adversarial arenas."""

from __future__ import annotations

from .arenas import (
    CodeReviewTribunal,
    RationaleLayerArena,
    RedTeamCrucible,
    debate_rationale_layers,
    run_code_review_tribunal,
    run_redteam_crucible,
)
from .bridges import (
    audit_ste_bridge,
    available_bridges,
    compose_wire_compression,
    evaluate_mcda_bridge,
)
from .protocol import (
    DebateAgentCard,
    DebateTurn,
    DebateVerdict,
    DiscardedOption,
    MinorityReport,
    SpeechAct,
    ToulminClaim,
)
from .rules_catalog import (
    ARENAS,
    DISPUTE_RULES,
    RULES_BY_ID,
    TRADITIONS,
    DisputeRule,
    catalog_summary,
    get_arena_playbook,
    get_rule,
    list_rules,
    recommend_counter_moves,
    search_rules,
)
from .rust_core import (
    audit_turn_raw,
    benchmark_backends,
    compress_wire_raw,
    solve_dung_raw,
    using_rust_backend,
)
from .wire import (
    WireEnvelope,
    compute_transcript_digest,
    decode_wire,
    encode_turn_wire,
)

__version__ = "1.0.0"

__all__ = [
    "ARENAS",
    "DISPUTE_RULES",
    "RULES_BY_ID",
    "TRADITIONS",
    "CodeReviewTribunal",
    "DebateAgentCard",
    "DebateTurn",
    "DebateVerdict",
    "DiscardedOption",
    "DisputeRule",
    "MinorityReport",
    "RationaleLayerArena",
    "RedTeamCrucible",
    "SpeechAct",
    "ToulminClaim",
    "WireEnvelope",
    "__version__",
    "audit_ste_bridge",
    "audit_turn_raw",
    "available_bridges",
    "benchmark_backends",
    "catalog_summary",
    "compose_wire_compression",
    "compress_wire_raw",
    "compute_transcript_digest",
    "debate_rationale_layers",
    "decode_wire",
    "encode_turn_wire",
    "evaluate_mcda_bridge",
    "get_arena_playbook",
    "get_rule",
    "list_rules",
    "recommend_counter_moves",
    "run_code_review_tribunal",
    "run_redteam_crucible",
    "search_rules",
    "solve_dung_raw",
    "using_rust_backend",
]
