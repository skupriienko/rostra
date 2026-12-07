"""Sparse A2A wire codec and deterministic transcript digesting."""

from __future__ import annotations

import hashlib
import json
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any

from .bridges import compose_wire_compression
from .protocol import DebateTurn
from .rust_core import compress_wire_raw

MAX_WIRE_BYTES = 16_384


@dataclass(frozen=True, slots=True)
class WireEnvelope:
    """Compact JSON wire frame for agent-to-agent debate turns."""

    turn_id: str
    speaker: str
    speech_act: str
    wire_text: str
    targets: tuple[str, ...]
    evidence_refs: tuple[str, ...]
    digest_sha256: str

    def to_json(self) -> str:
        payload = {
            "v": "1.0",
            "id": self.turn_id,
            "s": self.speaker,
            "act": self.speech_act,
            "w": self.wire_text,
            "tgt": list(self.targets),
            "ev": list(self.evidence_refs),
            "sha256": self.digest_sha256,
        }
        return json.dumps(payload, separators=(",", ":"), ensure_ascii=False)


def encode_turn_wire(
    turn: DebateTurn,
    *,
    max_claim_words: int = 20,
    compose_bridges: bool = True,
) -> WireEnvelope:
    """Compress and frame a DebateTurn into a bounded WireEnvelope."""
    target = turn.targets[0] if turn.targets else "NONE"
    data_ref = turn.evidence_refs[0] if turn.evidence_refs else "NONE"
    if compose_bridges:
        comp = compose_wire_compression(
            turn.content,
            turn_id=turn.turn_id,
            speaker=turn.speaker,
            act=turn.speech_act.value.upper(),
            target=target,
            data_ref=data_ref,
            max_claim_words=max_claim_words,
        )
    else:
        comp = compress_wire_raw(
            turn.content,
            turn_id=turn.turn_id,
            speaker=turn.speaker,
            act=turn.speech_act.value.upper(),
            target=target,
            data_ref=data_ref,
            max_claim_words=max_claim_words,
        )

    wire_text = str(comp.get("wire_line", "")).strip() or turn.content[:240]
    body = f"{turn.turn_id}|{turn.speaker}|{turn.speech_act.value}|{wire_text}"
    digest = hashlib.sha256(body.encode("utf-8")).hexdigest()[:16]
    return WireEnvelope(
        turn_id=turn.turn_id,
        speaker=turn.speaker,
        speech_act=turn.speech_act.value,
        wire_text=wire_text,
        targets=turn.targets,
        evidence_refs=turn.evidence_refs,
        digest_sha256=digest,
    )


def decode_wire(raw: str) -> dict[str, Any]:
    """Decode and verify a WireEnvelope JSON payload."""
    if len(raw.encode("utf-8")) > MAX_WIRE_BYTES:
        raise ValueError(f"Wire payload exceeds {MAX_WIRE_BYTES} bytes.")
    data = json.loads(raw)
    if not isinstance(data, dict):
        raise TypeError("Wire payload must be a JSON object.")
    for key in ("id", "s", "act", "w", "sha256"):
        if key not in data:
            raise ValueError(f"Wire payload missing required field '{key}'.")
    body = f"{data['id']}|{data['s']}|{data['act']}|{data['w']}"
    expected = hashlib.sha256(body.encode("utf-8")).hexdigest()[:16]
    if data["sha256"] != expected:
        raise ValueError("Wire payload checksum mismatch.")
    return data


def compute_transcript_digest(turns: Sequence[DebateTurn]) -> str:
    """Compute a deterministic SHA-256 receipt across the full debate transcript."""
    h = hashlib.sha256()
    for t in turns:
        line = json.dumps(t.to_dict(), sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        h.update(line.encode("utf-8"))
        h.update(b"\n")
    return h.hexdigest()
