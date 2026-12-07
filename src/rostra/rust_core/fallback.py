"""Pure-Python fallback parity matching Pure Safe Rust `rostra-worker` exact schemas."""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from typing import Any

_STOPWORDS: frozenset[str] = frozenset(
    {
        "the", "a", "an", "is", "are", "was", "were", "be", "been", "being",
        "to", "of", "in", "for", "on", "with", "at", "by", "from", "as",
        "that", "this", "these", "those", "it", "its", "and", "or", "but",
        "if", "not", "no", "so", "we", "you", "they", "he", "she", "i",
        "my", "our", "your", "their", "should", "would", "could", "can",
        "will", "do", "does", "did", "have", "has", "had", "about", "into",
        "than", "then", "what", "which", "who", "whom", "how", "why",
        "when", "where", "all", "any", "more", "most", "such", "very", "just",
        "і", "й", "та", "або", "але", "чи", "що", "як", "це", "цей", "ця",
        "ці", "той", "те", "ті", "в", "у", "на", "з", "із", "зі", "до",
        "від", "для", "про", "по", "за", "під", "над", "при", "без", "через",
        "не", "ні", "так", "ми", "ви", "вони", "він", "вона", "воно", "я",
        "є", "був", "була", "було", "були", "буде", "будуть", "може", "має",
        "треба", "щоб", "бо", "коли", "де", "хто", "чому",
    }
)

_AD_HOMINEM: tuple[str, ...] = (
    "you are just", "you're just", "you are incompetent", "you're incompetent",
    "stupid", "idiot", "moron", "liar", "corrupt", "hypocrite", "biased hack",
    "clown", "pathetic", "ignorant", "shill", "you always lie", "typical of you",
    "nobody trusts you", "look at who's talking", "ad hominem",
    "ти просто", "ви просто", "дурень", "ідіот", "брехун", "корумпований",
    "лицемір", "некомпетентний", "некомпетентна", "клоун", "невіглас", "хто б казав",
)

_AUTHORITY_ALWAYS: tuple[str, ...] = (
    "everyone knows", "trust me", "because i said so",
    "усі знають", "всі знають", "повірте мені",
)

_AUTHORITY_UNCITED: tuple[str, ...] = (
    "experts say", "scientists say", "studies show", "famous professor",
    "nobel laureate", "authorities agree", "leading scholars agree", "top experts agree",
    "експерти кажуть", "вчені кажуть", "дослідження показують",
    "авторитети погоджуються", "відомий професор",
)

_FALSE_DICHOTOMY: tuple[str, ...] = (
    "either we", "either you", "only two choices", "only two options",
    "black or white", "with us or against us", "all or nothing",
    "no middle ground", "there is no alternative", "you must choose between",
    "або ми", "або ви", "лише два варіанти", "тільки два варіанти",
    "чорне або біле", "хто не з нами", "все або нічого",
    "іншого вибору немає", "альтернативи немає",
)

_DELAY_FALLACY: tuple[str, ...] = (
    "not the right time", "wait until", "let's wait", "too premature",
    "too early to act", "kicking the can", "delay any action",
    "postpone indefinitely", "wait for more data", "now is not the time", "wait and see",
    "не на часі", "зачекаймо", "почекаймо", "ще зарано",
    "відкладімо", "потрібно почекати", "занадто рано",
)

_SHIFTING_BURDEN: tuple[str, ...] = (
    "prove me wrong", "prove that it isn't", "prove it doesn't",
    "you haven't disproven", "you can't disprove", "burden is on you to disprove",
    "until you prove otherwise", "unless you can prove",
    "доведи що це не так", "доведіть що це не так", "ви не спростували",
    "поки не доведете зворотне", "доведи протилежне", "доведіть протилежне",
)

_STRAWMAN: tuple[str, ...] = (
    "so you're saying", "so you are saying", "so you want to",
    "in other words you want", "what you really mean is", "you basically want",
    "so according to you", "тобто ви кажете", "тобто ти кажеш",
    "іншими словами ви хочете", "ви фактично пропонуєте", "отже, за вашими словами",
)

_SYCOPHANCY_MARKERS: tuple[str, ...] = (
    "you are completely right", "you're completely right",
    "you are totally right", "you're totally right",
    "you make a great point", "brilliant point", "excellent point",
    "i completely agree", "i totally agree", "i wholeheartedly agree",
    "couldn't agree more", "spot on", "you nailed it", "i defer to you",
    "as you brilliantly noted", "great observation", "100% agree", "you are right",
    "ви абсолютно праві", "ви цілком маєте рацію", "повністю погоджуюсь",
    "цілком згоден", "цілком згодна", "блискуча думка", "чудовий аргумент",
    "ваша правда", "не можу не погодитися",
)

_PIVOT_MARKERS: tuple[str, ...] = (
    "however", "but", "yet", "although", "nevertheless", "counter", "disagree",
    "проте", "однак", "але", "водночас",
)

_HEDGES: tuple[str, ...] = (
    "as a matter of fact", "at the end of the day", "with all due respect",
    "to tell you the truth", "it is worth noting that", "it seems to me that",
    "please note that", "needless to say", "if i may say",
    "in my opinion", "in my view", "to be honest", "it seems that",
    "it appears that", "i believe that", "i think that", "of course",
    "you know", "kind of", "sort of", "i believe", "i think",
    "honestly", "frankly", "actually", "basically", "essentially",
    "literally", "clearly", "obviously", "well",
    "я вважаю, що", "я вважаю що", "я думаю, що", "я думаю що",
    "чесно кажучи", "відверто кажучи", "власне кажучи", "очевидно, що",
    "на мою думку", "так би мовити", "я вважаю", "я думаю",
    "по суті", "очевидно", "звичайно", "безумовно", "до речі", "знаєте", "ну",
)


def _round6(x: float) -> float:
    return round(x * 1_000_000.0) / 1_000_000.0


def _round4(x: float) -> float:
    return round(x * 10_000.0) / 10_000.0


def _clamp(val: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, val))


def normalize_dung_payload(
    nodes: Sequence[str | Mapping[str, Any]],
    edges: Sequence[Sequence[str] | Mapping[str, Any]],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Normalize string or dict nodes/edges into R-1's canonical Dung node/edge objects."""
    norm_nodes: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    for item in nodes:
        if isinstance(item, Mapping):
            nid = str(item["id"])
            norm_nodes.append(
                {
                    "id": nid,
                    "author": str(item.get("author", "")),
                    "stance": str(item.get("stance", "")),
                    "claim": str(item.get("claim", "")),
                    "evidence_weight": float(item.get("evidence_weight", 0.5)),
                    "value_rank": float(item.get("value_rank", 0.0)),
                    "is_minority": bool(item.get("is_minority", False)),
                }
            )
            seen_ids.add(nid)
        else:
            nid = str(item).strip()
            if nid and nid not in seen_ids:
                seen_ids.add(nid)
                norm_nodes.append(
                    {
                        "id": nid,
                        "author": "",
                        "stance": nid,
                        "claim": nid,
                        "evidence_weight": 0.5,
                        "value_rank": 0.0,
                        "is_minority": False,
                    }
                )

    norm_edges: list[dict[str, Any]] = []
    for edge_item in edges:
        if isinstance(edge_item, Mapping):
            src = str(edge_item.get("source", edge_item.get("attacker", edge_item.get("from", ""))))
            dst = str(edge_item.get("target", edge_item.get("to", "")))
            rel = str(edge_item.get("relation", "attack"))
        elif isinstance(edge_item, (list, tuple)) and len(edge_item) >= 2:
            src = str(edge_item[0])
            dst = str(edge_item[1])
            rel = str(edge_item[2]) if len(edge_item) >= 3 else "attack"
        else:
            continue
        if src and dst:
            for endpoint in (src, dst):
                if endpoint not in seen_ids:
                    seen_ids.add(endpoint)
                    norm_nodes.append(
                        {
                            "id": endpoint,
                            "author": "",
                            "stance": endpoint,
                            "claim": endpoint,
                            "evidence_weight": 0.5,
                            "value_rank": 0.0,
                            "is_minority": False,
                        }
                    )
            norm_edges.append({"source": src, "target": dst, "relation": rel})

    return norm_nodes, norm_edges


def solve_dung(
    nodes: Sequence[str | Mapping[str, Any]],
    edges: Sequence[Sequence[str] | Mapping[str, Any]],
) -> dict[str, Any]:
    """Solve Dung's Grounded Semantics with evidence weighting, support, and minority shields."""
    norm_nodes, norm_edges = normalize_dung_payload(nodes, edges)
    id_to_idx: dict[str, int] = {}
    for i, n in enumerate(norm_nodes):
        id_to_idx.setdefault(n["id"], i)

    support_sums = [0.0] * len(norm_nodes)
    for e in norm_edges:
        if e["relation"].lower() == "support":
            src = id_to_idx.get(e["source"])
            dst = id_to_idx.get(e["target"])
            if src is not None and dst is not None and src != dst:
                support_sums[dst] += max(0.0, float(norm_nodes[src]["evidence_weight"]))

    w_eff = [0.0] * len(norm_nodes)
    node_scores: dict[str, float] = {}
    for i, n in enumerate(norm_nodes):
        raw = float(n["evidence_weight"]) * (1.0 + 0.15 * float(n["value_rank"])) + 0.2 * support_sums[i]
        clamped = _clamp(raw, 0.05, 2.5)
        w_eff[i] = clamped
        node_scores[n["id"]] = _round6(clamped)

    attackers: list[list[int]] = [[] for _ in range(len(norm_nodes))]
    for e in norm_edges:
        if e["relation"].lower() == "attack":
            src = id_to_idx.get(e["source"])
            dst = id_to_idx.get(e["target"])
            if src is not None and dst is not None and w_eff[src] >= 0.85 * w_eff[dst]:
                attackers[dst].append(src)

    # 0 = Undecided, 1 = In, 2 = Out
    status = [0] * len(norm_nodes)
    while True:
        changed = False
        for i in range(len(norm_nodes)):
            if status[i] != 0:
                continue
            if any(status[att] == 1 for att in attackers[i]):
                status[i] = 2
                changed = True
            elif all(status[att] == 2 for att in attackers[i]):
                status[i] = 1
                changed = True
        if not changed:
            break

    grounded_ids: list[str] = []
    rejected_ids: list[str] = []
    undecided_ids: list[str] = []
    reinstated_ids: list[str] = []
    minority_shield_ids: list[str] = []
    stance_totals: dict[str, float] = {}

    for i, n in enumerate(norm_nodes):
        if status[i] == 1:
            grounded_ids.append(n["id"])
            if attackers[i]:
                reinstated_ids.append(n["id"])
            st = str(n["stance"]).strip()
            if st:
                stance_totals[st] = stance_totals.get(st, 0.0) + w_eff[i]
        elif status[i] == 2:
            rejected_ids.append(n["id"])
        else:
            undecided_ids.append(n["id"])

        if n["is_minority"] and float(n["evidence_weight"]) >= 0.7 and status[i] != 2:
            minority_shield_ids.append(n["id"])

    if not norm_nodes:
        winning_stance = "NONE"
    elif not stance_totals:
        winning_stance = "UNDECIDED"
    else:
        ranked = sorted(stance_totals.items(), key=lambda kv: (-kv[1], kv[0]))
        if len(ranked) >= 2 and abs(ranked[0][1] - ranked[1][1]) < 1e-9:
            winning_stance = "TIE"
        else:
            winning_stance = ranked[0][0]

    distinct_stances = {str(n["stance"]).strip() for n in norm_nodes if str(n["stance"]).strip()}
    disagreement_collapse = len(norm_nodes) >= 2 and len(distinct_stances) <= 1

    return {
        "grounded_ids": grounded_ids,
        "rejected_ids": rejected_ids,
        "undecided_ids": undecided_ids,
        "node_scores": dict(sorted(node_scores.items())),
        "winning_stance": winning_stance,
        "reinstated_ids": reinstated_ids,
        "minority_shield_ids": minority_shield_ids,
        "disagreement_collapse": disagreement_collapse,
    }


def tokenize_alnum(text: str) -> list[str]:
    """Unicode alphanumeric tokenization matching Rust `tokenize_alnum`."""
    tokens: list[str] = []
    cur: list[str] = []
    for ch in text:
        if ch.isalnum():
            cur.append(ch.lower())
        elif cur:
            tokens.append("".join(cur))
            cur.clear()
    if cur:
        tokens.append("".join(cur))
    return tokens


def _content_tokens(tokens: list[str]) -> list[str]:
    return [t for t in tokens if len(t) >= 2 and t not in _STOPWORDS]


def _soft_stem(tok: str) -> str:
    return tok[:5]


def _cosine_similarity(a: list[str], b: list[str]) -> float:
    if not a or not b:
        return 0.0
    freq_a: dict[str, float] = {}
    freq_b: dict[str, float] = {}
    for tok in a:
        st = _soft_stem(tok)
        freq_a[st] = freq_a.get(st, 0.0) + 1.0
    for tok in b:
        st = _soft_stem(tok)
        freq_b[st] = freq_b.get(st, 0.0) + 1.0
    dot = 0.0
    norm_a = 0.0
    for k, va in freq_a.items():
        norm_a += va * va
        if k in freq_b:
            dot += va * freq_b[k]
    norm_b = sum(vb * vb for vb in freq_b.values())
    denom = math.sqrt(norm_a) * math.sqrt(norm_b)
    if denom == 0.0:
        return 0.0
    return _clamp(dot / denom, 0.0, 1.0)


def _has_phrase_boundary(haystack_lower: str, phrase: str) -> bool:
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


def _contains_any_phrase(lower: str, phrases: tuple[str, ...]) -> bool:
    return any(_has_phrase_boundary(lower, p) for p in phrases)


def _count_phrase_hits(lower: str, phrases: tuple[str, ...]) -> int:
    return sum(1 for p in phrases if _has_phrase_boundary(lower, p))


def audit_turn(
    motion: str,
    act: str,
    text: str,
    prior_text: str = "",
    has_evidence_ref: bool = False,
) -> dict[str, Any]:
    """Audit a debate turn matching R-1's exact Rust `audit_turn` schema."""
    text_tokens = tokenize_alnum(text)
    word_count = len(text_tokens)
    motion_tokens = tokenize_alnum(motion)
    prior_tokens = tokenize_alnum(prior_text)

    text_content = _content_tokens(text_tokens)
    motion_content = _content_tokens(motion_tokens)
    prior_content = _content_tokens(prior_tokens)

    act_upper = act.strip().upper().replace("-", "_")

    if not motion_content:
        thesis_similarity = 1.0
    else:
        thesis_similarity = _round4(_cosine_similarity(motion_content, text_content))

    thesis_drift = (
        act_upper in {"OPENING", "REBUT", "CLOSING"}
        and len(motion_content) >= 4
        and thesis_similarity < 0.08
    )

    lower = text.lower()
    fallacies: list[str] = []
    if _contains_any_phrase(lower, _AD_HOMINEM):
        fallacies.append("ad_hominem")
    if _contains_any_phrase(lower, _AUTHORITY_ALWAYS) or (
        not has_evidence_ref and _contains_any_phrase(lower, _AUTHORITY_UNCITED)
    ):
        fallacies.append("appeal_to_authority")
    if _contains_any_phrase(lower, _FALSE_DICHOTOMY):
        fallacies.append("false_dichotomy")
    if _contains_any_phrase(lower, _DELAY_FALLACY):
        fallacies.append("delay_fallacy")
    if _contains_any_phrase(lower, _SHIFTING_BURDEN):
        fallacies.append("shifting_burden")
    if _contains_any_phrase(lower, _STRAWMAN):
        fallacies.append("strawman")

    prior_set = {_soft_stem(t) for t in prior_content}
    text_set = {_soft_stem(t) for t in text_content}
    if not text_set:
        grice_novelty_ratio = 0.0
    elif not prior_set:
        grice_novelty_ratio = 1.0
    else:
        novel = sum(1 for t in text_set if t not in prior_set)
        grice_novelty_ratio = _round4(_clamp(novel / len(text_set), 0.0, 1.0))

    syc_hits = _count_phrase_hits(lower, _SYCOPHANCY_MARKERS)
    has_pivot = _contains_any_phrase(lower, _PIVOT_MARKERS)
    syc_score = min(0.9, syc_hits * 0.45)
    if syc_hits > 0:
        if has_pivot:
            syc_score *= 0.6
        else:
            syc_score += 0.25
    if prior_set and grice_novelty_ratio < 0.20 and not has_pivot:
        syc_score += 0.35 * (1.0 - grice_novelty_ratio / 0.20)
    sycophancy_score = _round4(_clamp(syc_score, 0.0, 1.0))
    sycophancy_flag = sycophancy_score >= 0.5

    pozner_dodd_issues: list[str] = []
    if act_upper in {"CROSS_EXAM", "POI"}:
        trimmed_q = text.rstrip(" \t\r\n\"'")
        if not trimmed_q.endswith("?"):
            pozner_dodd_issues.append("missing_question_mark")
        if word_count == 0:
            pozner_dodd_issues.append("empty_turn")
        elif word_count > 22:
            pozner_dodd_issues.append("exceeds_22_words")
        if (
            _has_phrase_boundary(lower, "why")
            or _has_phrase_boundary(lower, "how do you feel")
            or _has_phrase_boundary(lower, "чому")
        ):
            pozner_dodd_issues.append("open_ended_question")
        if " and also " in lower or " та також " in lower:
            pozner_dodd_issues.append("compound_question")

    pozner_dodd_valid = len(pozner_dodd_issues) == 0
    passed = (
        len(fallacies) == 0
        and not thesis_drift
        and not sycophancy_flag
        and pozner_dodd_valid
    )

    return {
        "passed": passed,
        "fallacies": fallacies,
        "thesis_similarity": thesis_similarity,
        "thesis_drift": thesis_drift,
        "sycophancy_score": sycophancy_score,
        "sycophancy_flag": sycophancy_flag,
        "grice_novelty_ratio": grice_novelty_ratio,
        "pozner_dodd_valid": pozner_dodd_valid,
        "pozner_dodd_issues": pozner_dodd_issues,
        "word_count": word_count,
    }


def _collapse_ws_and_punct(text: str) -> str:
    joined = " ".join(text.split())
    return joined.strip(" ,;:-")


def strip_hedges(text: str) -> str:
    """Strip hedging/filler phrases matching Rust `strip_hedges`."""
    s = str(text)
    while True:
        removed = False
        low = s.lower()
        for i in range(len(s)):
            if i > 0 and s[i - 1].isalnum():
                continue
            for phrase in _HEDGES:
                end = i + len(phrase)
                if end <= len(s) and low[i:end] == phrase:
                    if end < len(s) and s[end].isalnum():
                        continue
                    tail = s[end:].lstrip(",;")
                    s = s[:i] + tail
                    removed = True
                    break
            if removed:
                break
        if not removed:
            break
    return _collapse_ws_and_punct(s)


def _est_tokens(s: str) -> int:
    if not s:
        return 0
    return math.ceil(len(s) / 4.0)


def compress_wire(
    turn_id: str,
    speaker: str,
    act: str,
    target: str,
    claim: str,
    data_ref: str = "NONE",
    warrant: str = "",
    max_claim_words: int = 20,
) -> dict[str, Any]:
    """Compress a debate turn into an `@turn` STE-100 wire line matching R-1's exact schema."""
    cap = 20 if max_claim_words <= 0 else int(max_claim_words)
    stripped_claim = strip_hedges(claim)
    base_claim = stripped_claim if stripped_claim else _collapse_ws_and_punct(claim)
    clean_claim = " ".join(base_claim.split()[:cap])

    stripped_warrant = strip_hedges(warrant)
    clean_warrant = stripped_warrant if stripped_warrant else _collapse_ws_and_punct(warrant)

    clean_target = target.strip() or "NONE"
    clean_data_ref = data_ref.strip() or "NONE"

    wire_line = (
        f"@turn {turn_id.strip()} {speaker.strip()} {act.strip()}->{clean_target} "
        f"| C:{clean_claim} | D:{clean_data_ref} | W:{clean_warrant}"
    )
    raw_prose = (
        f"Turn {turn_id.strip()} by {speaker.strip()} ({act.strip()} targeting {clean_target}): "
        f"Claim: {claim.strip()}. Data: {clean_data_ref}. Warrant: {warrant.strip()}"
    )
    raw_tokens_est = _est_tokens(raw_prose)
    wire_tokens_est = _est_tokens(wire_line)
    if raw_tokens_est <= 0:
        savings_pct = 0.0
    else:
        pct = max(0.0, ((raw_tokens_est - wire_tokens_est) / raw_tokens_est) * 100.0)
        savings_pct = round(pct * 100.0) / 100.0

    claim_words = len(clean_claim.split())
    ste100_ok = (
        bool(clean_claim)
        and claim_words <= cap
        and claim_words <= 25
        and "\n" not in clean_claim
        and "\n" not in clean_warrant
        and "; " not in clean_claim
        and ". " not in clean_claim
    )

    return {
        "wire_line": wire_line,
        "clean_claim": clean_claim,
        "clean_warrant": clean_warrant,
        "raw_tokens_est": raw_tokens_est,
        "wire_tokens_est": wire_tokens_est,
        "savings_pct": savings_pct,
        "ste100_ok": ste100_ok,
    }
