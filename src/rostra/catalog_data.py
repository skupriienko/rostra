"""Canonical raw dispute, deliberation, and advocacy entries across 8 traditions.

This module stores ``RAW_DISPUTE_RULES``, a curated corpus of 164 structured
entries (rules, axioms, mechanics, theoretical laws, standards, practical tips)
spanning parliamentary procedure, trial advocacy, logical eristic defense,
classical/Anglo rhetoric, scientific dispute, anti-groupthink social norms,
modern multi-agent deliberation protocols, and communication-science axioms.
"""

from __future__ import annotations

from typing import Any

PARLIAMENTARY_PROCEDURE = "PARLIAMENTARY_PROCEDURE"
TRIAL_ADVOCACY_ADVERSARIAL = "TRIAL_ADVOCACY_ADVERSARIAL"
LOGICAL_ERISTIC_DEFENSE = "LOGICAL_ERISTIC_DEFENSE"
CLASSICAL_AND_ANGLO_RHETORIC = "CLASSICAL_AND_ANGLO_RHETORIC"
ACADEMIC_AND_SCIENTIFIC_DISPUTE = "ACADEMIC_AND_SCIENTIFIC_DISPUTE"
SOCIAL_COMMUNICATIONS_ANTI_GROUPTHINK = "SOCIAL_COMMUNICATIONS_ANTI_GROUPTHINK"
MODERN_SUBAGENT_PROTOCOLS = "MODERN_SUBAGENT_PROTOCOLS"
COMMUNICATION_SCIENCE_AXIOMS = "COMMUNICATION_SCIENCE_AXIOMS"

RAW_DISPUTE_RULES: tuple[dict[str, Any], ...] = (
    # =========================================================================
    # 1. PARLIAMENTARY_PROCEDURE (20 rules: PARL-001 .. PARL-020)
    # =========================================================================
    {
        "rule_id": "PARL-001",
        "tradition": PARLIAMENTARY_PROCEDURE,
        "arena": "parliamentary",
        "author": "Erskine May (26th ed.)",
        "source_work": (
            "Erskine May's Treatise on the Law, Privileges, "
            "Proceedings and Usage of Parliament (26th ed.)"
        ),
        "title": "Sub Judice Restraint & Active Adjudication Shield",
        "title_uk": "Правило sub judice та невтручання в активне провадження",
        "principle": (
            "Deliberative chambers must refrain from debating factual merits of "
            "matters awaiting active judicial or arbitral resolution to prevent "
            "prejudicial contamination of the fact-finder."
        ),
        "tactical_move": (
            "Invoke the sub judice boundary when an opponent attempts to litigate "
            "an active docket or unverified investigation inside a policy debate."
        ),
        "counter_move": (
            "Distinguish general systemic policy reform from specific pending "
            "factual adjudication so general legislative debate remains lawful."
        ),
        "wire_invariant": (
            "Reject turn payloads asserting contested adjudication outcomes while "
            "status == 'ACTIVE_PROCEEDING' unless scoped strictly to policy."
        ),
        "severity": "high",
        "tags": ("parliament", "sub-judice", "jurisdiction", "restraint"),
    },
    {
        "rule_id": "PARL-002",
        "tradition": PARLIAMENTARY_PROCEDURE,
        "arena": "parliamentary",
        "author": "Erskine May (26th ed.)",
        "source_work": (
            "Erskine May's Treatise on the Law, Privileges, "
            "Proceedings and Usage of Parliament (26th ed.)"
        ),
        "title": "Ban Unparliamentary Language & Motive Imputation",
        "title_uk": "Заборона непарламентської лексики та приписування мотивів",
        "principle": (
            "Speakers may challenge the coherence, legality, or consequences of a "
            "measure, but may never impute bad faith, corruption, or dishonorable "
            "motives to another member."
        ),
        "tactical_move": (
            "Demand immediate withdrawal of motive-based accusations and redirect "
            "the floor to verifiable effects of the motion text."
        ),
        "counter_move": (
            "Reframe critique objectively around documented incentives, structural "
            "conflicts of interest, and observable outputs rather than inner intent."
        ),
        "wire_invariant": (
            "Flag turns containing ad hominem or unattributed bad-faith motive "
            "claims for mandatory retraction before scoring."
        ),
        "severity": "critical",
        "tags": ("parliament", "decorum", "ad-hominem", "motive-imputation"),
    },
    {
        "rule_id": "PARL-003",
        "tradition": PARLIAMENTARY_PROCEDURE,
        "arena": "parliamentary",
        "author": "Erskine May (26th ed.)",
        "source_work": (
            "Erskine May's Treatise on the Law, Privileges, "
            "Proceedings and Usage of Parliament (26th ed.)"
        ),
        "title": "Same-Session Res Judicata Rule",
        "title_uk": "Заборона повторного розгляду вирішеного питання в сесії",
        "principle": (
            "A question once decided in substance cannot be re-tabled in the same "
            "session under a thinly disguised paraphrase, protecting deliberation "
            "against attrition loops."
        ),
        "tactical_move": (
            "Raise a point of order comparing the new motion's operative clause "
            "against the already-resolved disposition record."
        ),
        "counter_move": (
            "Demonstrate material new evidence or a genuinely distinct operative "
            "mechanism that alters the legal or empirical premise."
        ),
        "wire_invariant": (
            "Block duplicate motion hashes or semantically equivalent proposals "
            "within the same session epoch without a MATERIAL_DELTA flag."
        ),
        "severity": "high",
        "tags": ("parliament", "res-judicata", "anti-loop", "idempotence"),
    },
    {
        "rule_id": "PARL-004",
        "tradition": PARLIAMENTARY_PROCEDURE,
        "arena": "parliamentary",
        "author": "Henry Martyn Robert (12th ed.)",
        "source_work": "Robert's Rules of Order Newly Revised (12th ed.)",
        "title": "One Question at a Time & Amendment Germaneness",
        "title_uk": "Одне питання за раз і доречність поправок",
        "principle": (
            "Only one main motion may occupy the floor at a time, and any "
            "amendment must be strictly germane to the subject of that motion."
        ),
        "tactical_move": (
            "Rule non-germane riders out of order so unrelated disputes cannot "
            "hijack a focused vote."
        ),
        "counter_move": (
            "Split the unrelated proposal into a separate main motion or show "
            "explicit structural dependency on the pending clause."
        ),
        "wire_invariant": (
            "Enforce single active motion_id per turn and verify amendment "
            "semantic overlap against the root motion scope."
        ),
        "severity": "critical",
        "tags": ("parliament", "germaneness", "scope-lock", "red-herring"),
    },
    {
        "rule_id": "PARL-005",
        "tradition": PARLIAMENTARY_PROCEDURE,
        "arena": "parliamentary",
        "author": "Henry Martyn Robert (12th ed.)",
        "source_work": "Robert's Rules of Order Newly Revised (12th ed.)",
        "title": "Precedence of Motions & Privileged Interruptions",
        "title_uk": "Ієрархія пропозицій і пріоритет процедурних рішень",
        "principle": (
            "Subsidiary, privileged, and incidental motions obey a strict rank "
            "hierarchy so procedural integrity is resolved before substantive votes."
        ),
        "tactical_move": (
            "Use higher-precedence motions (commit, postpone, recess) to cure "
            "defective drafts before a premature up-or-down vote."
        ),
        "counter_move": (
            "Call out dilatory misuse of privileged motions when no genuine "
            "procedural defect or new information exists."
        ),
        "wire_invariant": (
            "Evaluate motion_rank(meta_motion) > motion_rank(main_motion) "
            "strictly before committing substantive state transitions."
        ),
        "severity": "high",
        "tags": ("parliament", "precedence", "procedural-order", "motions"),
    },
    {
        "rule_id": "PARL-006",
        "tradition": PARLIAMENTARY_PROCEDURE,
        "arena": "parliamentary",
        "author": "Henry Martyn Robert (12th ed.)",
        "source_work": "Robert's Rules of Order Newly Revised (12th ed.)",
        "title": "Point of Order With Immediate Ruling & Right of Appeal",
        "title_uk": "Зауваження щодо порядку та право апеляції до зібрання",
        "principle": (
            "Any breach of standing rules triggers an immediate point of order; "
            "the chair rules promptly, and two members may appeal to the assembly."
        ),
        "tactical_move": (
            "Interrupt immediately on rule violations—stale points of order "
            "raised after subsequent business are waived."
        ),
        "counter_move": (
            "Cite the exact rule clause supporting the chair's ruling or put the "
            "question cleanly to an immediate non-debatable appeal vote."
        ),
        "wire_invariant": (
            "Require contemporaneous rule_violation citations in the immediate "
            "next turn; stale procedural objections default to waived."
        ),
        "severity": "high",
        "tags": ("parliament", "point-of-order", "appeal", "enforcement"),
    },
    {
        "rule_id": "PARL-007",
        "tradition": PARLIAMENTARY_PROCEDURE,
        "arena": "parliamentary",
        "author": "Henry Martyn Robert (12th ed.)",
        "source_work": "Robert's Rules of Order Newly Revised (12th ed.)",
        "title": "Address the Chair, Never the Opponent Directly",
        "title_uk": "Звернення до головуючого, а не до опонента напряму",
        "principle": (
            "Routing all remarks through the presiding officer de-escalates "
            "interpersonal hostility and preserves third-party adjudicative framing."
        ),
        "tactical_move": (
            "Direct every rebuttal to the chair in third person to highlight "
            "the opponent's personalization as a breach of decorum."
        ),
        "counter_move": (
            "Maintain strictly third-person propositional framing when answering "
            "provocations so the record shows superior composure."
        ),
        "wire_invariant": (
            "Normalize agent utterances to address the adjudicator/shared record "
            "rather than second-person hostile targeting."
        ),
        "severity": "medium",
        "tags": ("parliament", "decorum", "ad-hominem", "de-escalation"),
    },
    {
        "rule_id": "PARL-008",
        "tradition": PARLIAMENTARY_PROCEDURE,
        "arena": "parliamentary",
        "author": "Thomas Jefferson",
        "source_work": "A Manual of Parliamentary Practice",
        "title": "Division of a Compound Question",
        "title_uk": "Поділ складного питання на самостійні частини",
        "principle": (
            "When a motion bundles independent propositions such that one can "
            "stand if the other fails, any member may demand division for separate "
            "deliberation and voting."
        ),
        "tactical_move": (
            "Sever bundled omnibus claims to force isolated evaluation of the "
            "weak or unpopular rider."
        ),
        "counter_move": (
            "Show indivisible operational coupling if two clauses truly cannot "
            "function independently without breaking safety or budget."
        ),
        "wire_invariant": (
            "Decompose conjunctive propositions (A AND B) into independent "
            "votable claims whenever A and B lack shared dependency edges."
        ),
        "severity": "critical",
        "tags": ("parliament", "compound-question", "false-dilemma", "atomicity"),
    },
    {
        "rule_id": "PARL-009",
        "tradition": PARLIAMENTARY_PROCEDURE,
        "arena": "parliamentary",
        "author": "Thomas Jefferson",
        "source_work": "A Manual of Parliamentary Practice",
        "title": "Procedural Equality as the Shield of the Minority",
        "title_uk": "Процедурна точність як гарантія прав меншості",
        "principle": (
            "Majorities possess numbers and can prevail at the vote; strict "
            "procedural regularity is the sole institutional shield protecting the "
            "minority's right to be heard before the vote."
        ),
        "tactical_move": (
            "Enforce notice periods, reading rules, and debate floors against "
            "rushed majority steamrolling."
        ),
        "counter_move": (
            "Demonstrate full satisfaction of notice and debate quotas before "
            "moving closure or previous question."
        ),
        "wire_invariant": (
            "Block majority consensus finalization until minority_turn_quota and "
            "dissent_record_attached invariants are satisfied."
        ),
        "severity": "high",
        "tags": ("parliament", "minority-rights", "due-process", "groupthink"),
    },
    {
        "rule_id": "PARL-010",
        "tradition": PARLIAMENTARY_PROCEDURE,
        "arena": "parliamentary",
        "author": "William Gerard Hamilton",
        "source_work": "Parliamentary Logic",
        "title": "Concede Weak Outposts Early to Fortify the Core",
        "title_uk": "Завчасна поступка слабкими позиціями заради захисту ядра",
        "principle": (
            "Surrendering non-essential peripheral points voluntarily denies "
            "the opponent easy victories and concentrates credibility on the "
            "decisive core thesis."
        ),
        "tactical_move": (
            "Open by explicitly conceding secondary defects while isolating the "
            "indispensable invariant that carries the vote."
        ),
        "counter_move": (
            "Test whether the conceded periphery actually undermines the core "
            "premise's feasibility or legality."
        ),
        "wire_invariant": (
            "Maintain explicit conceded_claims[] separate from core_claims[] "
            "so peripheral concessions do not count as core defeat."
        ),
        "severity": "medium",
        "tags": ("parliament", "strategy", "concession", "triage"),
    },
    {
        "rule_id": "PARL-011",
        "tradition": PARLIAMENTARY_PROCEDURE,
        "arena": "parliamentary",
        "author": "William Gerard Hamilton",
        "source_work": "Parliamentary Logic",
        "title": "Pin the Debate to the Decisive Hinge Question",
        "title_uk": "Утримання дебатів на вирішальному вузлі розбіжності",
        "principle": (
            "Every complex controversy turns on one or two hinge propositions; "
            "winning peripheral skirmishes without deciding the hinge wastes "
            "deliberative capital."
        ),
        "tactical_move": (
            "Summarize the dispute into the single conditional hinge upon which "
            "the whole decision depends and demand the opponent answer it."
        ),
        "counter_move": (
            "Expose false narrowing if the opponent's hinge omits a second "
            "independent constraint such as cost, safety, or compliance."
        ),
        "wire_invariant": (
            "Track hinge_claim_id in state and penalize turns whose argument "
            "edges fail to connect to the active hinge subgraph."
        ),
        "severity": "high",
        "tags": ("parliament", "hinge-issue", "focus", "synthesis"),
    },
    {
        "rule_id": "PARL-012",
        "tradition": PARLIAMENTARY_PROCEDURE,
        "arena": "parliamentary",
        "author": "Jeremy Bentham",
        "source_work": "The Book of Fallacies",
        "title": "Expose the Fallacy of Ancestor-Worship Authority",
        "title_uk": "Викриття софізму сліпого авторитету минулого",
        "principle": (
            "Appealing to antiquity ('the wisdom of our ancestors') substitutes "
            "chronological veneration for present-day empirical fitness and "
            "actually privileges less-informed earlier observers."
        ),
        "tactical_move": (
            "Challenge appeals to legacy custom by demanding the concrete causal "
            "mechanism that still holds under current conditions."
        ),
        "counter_move": (
            "Show specific battle-tested failure modes that the legacy rule "
            "prevents rather than relying on age alone."
        ),
        "wire_invariant": (
            "Require causal_mechanism or failure_witness whenever a claim cites "
            "historical precedent or legacy convention."
        ),
        "severity": "high",
        "tags": ("parliament", "bentham", "authority-fallacy", "tradition"),
    },
    {
        "rule_id": "PARL-013",
        "tradition": PARLIAMENTARY_PROCEDURE,
        "arena": "parliamentary",
        "author": "Jeremy Bentham",
        "source_work": "The Book of Fallacies",
        "title": "Expose Procrastinator's Delay & Vague Generality Fallacies",
        "title_uk": "Викриття софізмів зволікання («ще не час») та туманної загальності",
        "principle": (
            "Opponents evade substantive refutation by praising an abstract ideal "
            "while condemning every concrete step as 'premature', 'unripe', or "
            "'impractical right now'."
        ),
        "tactical_move": (
            "Force the procrastinating critic to state the exact observable "
            "threshold and date at which action would become 'timely'."
        ),
        "counter_move": (
            "Specify concrete readiness preconditions and objective telemetry "
            "milestones if deferral is genuinely warranted."
        ),
        "wire_invariant": (
            "Reject 'defer'/'wait' objections lacking explicit exit_condition "
            "and verification_deadline parameters."
        ),
        "severity": "high",
        "tags": ("parliament", "bentham", "delay-fallacy", "procrastination"),
    },
    {
        "rule_id": "PARL-014",
        "tradition": PARLIAMENTARY_PROCEDURE,
        "arena": "parliamentary",
        "author": "Jeremy Bentham",
        "source_work": "Political Tactics",
        "title": "Publicity & Recorded Roll-Call Accountability",
        "title_uk": "Публічність дебатів і поіменна відповідальність за рішення",
        "principle": (
            "Open records and attributed votes discipline speakers against "
            "self-serving sophistry by binding public rationales to persistent "
            "audit trails."
        ),
        "tactical_move": (
            "Demand a recorded division and written rationale attachment so "
            "vague consensus cannot mask dissent or accountability."
        ),
        "counter_move": (
            "Ensure secret-ballot exceptions are strictly bounded to coercion "
            "prevention (e.g., blind pre-commit before open debate)."
        ),
        "wire_invariant": (
            "Persist immutable (agent_id, vote, rationale_ref) ledger entries "
            "for every terminal adjudication."
        ),
        "severity": "medium",
        "tags": ("parliament", "bentham", "transparency", "audit-trail"),
    },
    {
        "rule_id": "PARL-015",
        "tradition": PARLIAMENTARY_PROCEDURE,
        "arena": "parliamentary",
        "author": "John Stuart Mill",
        "source_work": "Considerations on Representative Government",
        "title": "Congress of Opinions: Adversarial Inclusion Requirement",
        "title_uk": "Конгрес думок: обов’язкове включення опонуючих позицій",
        "principle": (
            "A deliberative body fulfills its epistemic purpose only when every "
            "significant dissenting opinion is articulated in the strongest "
            "terms by its actual proponents in open collision."
        ),
        "tactical_move": (
            "Object to unanimous rubber-stamping when affected minority "
            "perspectives have not been represented on the record."
        ),
        "counter_move": (
            "Synthesize the strongest opposing arguments into the record and "
            "rebut them directly before closing debate."
        ),
        "wire_invariant": (
            "Require >= 1 distinct counter-hypothesis evaluation before closing "
            "deliberation on high-stakes or one-way-door decisions."
        ),
        "severity": "critical",
        "tags": ("parliament", "mill", "congress-of-opinions", "anti-groupthink"),
    },
    {
        "rule_id": "PARL-016",
        "tradition": PARLIAMENTARY_PROCEDURE,
        "arena": "parliamentary",
        "author": "John Stuart Mill",
        "source_work": "Considerations on Representative Government",
        "title": "Separate Deliberative Critique From Executive Drafting",
        "title_uk": "Розмежування деліберативного контролю та фахового виконання",
        "principle": (
            "Assemblies excel at debating principles, calling officials to "
            "account, and approving or rejecting measures, not at committee-style "
            "micro-authoring of technical execution details."
        ),
        "tactical_move": (
            "Keep floor debate focused on verifiable acceptance criteria and "
            "guardrails rather than ad-hoc line-editing of technical artifacts."
        ),
        "counter_move": (
            "Commit technical drafting fixes to a specialized drafting panel "
            "with explicit policy instructions from the chamber."
        ),
        "wire_invariant": (
            "Separate adjudicator critique/veto roles from artifact-patching "
            "execution roles across debate turns."
        ),
        "severity": "medium",
        "tags": ("parliament", "mill", "separation-of-powers", "governance"),
    },
    {
        "rule_id": "PARL-017",
        "tradition": PARLIAMENTARY_PROCEDURE,
        "arena": "parliamentary",
        "author": "John Hatsell",
        "source_work": "Precedents of Proceedings in the House of Commons",
        "title": "Fix Exact Written Motion Text Before Debate Opens",
        "title_uk": "Фіксація точного письмового тексту питання до початку дебатів",
        "principle": (
            "No orderly debate can proceed until the exact operative wording of "
            "the question is read, recorded, and frozen as the shared target."
        ),
        "tactical_move": (
            "Halt oral sparring when speakers debate vague impressions and "
            "demand the written operative text be placed on the record."
        ),
        "counter_move": (
            "Submit an unambiguous, falsifiable resolution text with explicit "
            "scope before requesting floor time."
        ),
        "wire_invariant": (
            "Require immutable proposal_text and proposal_hash in Turn 0 "
            "before opening rebuttal turns."
        ),
        "severity": "critical",
        "tags": ("parliament", "hatsell", "motion-text", "precision"),
    },
    {
        "rule_id": "PARL-018",
        "tradition": PARLIAMENTARY_PROCEDURE,
        "arena": "parliamentary",
        "author": "John Hatsell",
        "source_work": "Precedents of Proceedings in the House of Commons",
        "title": "Chair Impartiality & Conservative Tie-Break Norm",
        "title_uk": "Безсторонність головуючого та нейтральне розв’язання нічиєї",
        "principle": (
            "The presiding officer must remain strictly impartial during debate "
            "and, on a tied vote, cast the deciding vote to preserve the status "
            "quo or permit further deliberation rather than force finality."
        ),
        "tactical_move": (
            "Challenge chair commentary that advocates substantive merits and "
            "insist on tie-break neutrality."
        ),
        "counter_move": (
            "On a tie, keep the question open or preserve the baseline invariant "
            "until a decisive majority or proof emerges."
        ),
        "wire_invariant": (
            "Adjudicator/chair agent must not inject new primary evidence and "
            "defaults to STATUS_QUO on exact tie."
        ),
        "severity": "high",
        "tags": ("parliament", "hatsell", "impartiality", "tie-break"),
    },
    {
        "rule_id": "PARL-019",
        "tradition": PARLIAMENTARY_PROCEDURE,
        "arena": "parliamentary",
        "author": "Neill Harvey-Smith",
        "source_work": (
            "The Practical Guide to Debating: Worlds Style / British Parliamentary"
        ),
        "title": "Points of Information & Comparative Burden Weighing",
        "title_uk": "Запитання з місця (POI) та порівняльне зважування тягаря",
        "principle": (
            "Competitive parliamentary debate forbids ignoring live Points of "
            "Information and requires explicit comparative weighing—why our "
            "impact outweighs the opponent's even if their premise holds."
        ),
        "tactical_move": (
            "Accept at least two POIs, dismantle the opponent's best case via "
            "even-if comparative weighing, and lock the metric of victory."
        ),
        "counter_move": (
            "Expose dropped rebuttal burdens ('no response to clash X') and "
            "refuse unweighed parallel assertions."
        ),
        "wire_invariant": (
            "Require explicit comparative_weighing edge between competing "
            "metrics rather than isolated pro-only assertions."
        ),
        "severity": "high",
        "tags": ("parliament", "british-parliamentary", "poi", "weighing"),
    },
    {
        "rule_id": "PARL-020",
        "tradition": PARLIAMENTARY_PROCEDURE,
        "arena": "parliamentary",
        "author": "Валентина Гошовська",
        "source_work": "Основи парламентського права",
        "title": "Parliamentary Opposition Rights & Procedural Discipline",
        "title_uk": "Права парламентської опозиції та регламентна дисципліна",
        "principle": (
            "Legitimate parliamentary governance depends on guaranteed floor "
            "time, committee representation, and documented dissent rights for "
            "the opposition combined with strict adherence to standing orders."
        ),
        "tactical_move": (
            "Invoke statutory opposition guarantees when majority fast-tracking "
            "curtails committee scrutiny or alternative bills."
        ),
        "counter_move": (
            "Publish side-by-side comparative tables of majority and minority "
            "amendments within the official committee report."
        ),
        "wire_invariant": (
            "Verify minority_dissent_attached == True and committee_review_done "
            "before legislative commit."
        ),
        "severity": "high",
        "tags": ("parliament", "ukrainian-canon", "opposition", "standing-orders"),
    },
    # =========================================================================
    # 2. TRIAL_ADVOCACY_ADVERSARIAL (22 rules: TRIAL-001 .. TRIAL-022)
    # =========================================================================
    {
        "rule_id": "TRIAL-001",
        "tradition": TRIAL_ADVOCACY_ADVERSARIAL,
        "arena": "judicial_trial",
        "author": "Quintilian",
        "source_work": "Institutio Oratoria",
        "title": "Ethos of Earned Authority Over Theatrical Aggression",
        "title_uk": "Авторитет стриманої доброчесності замість театральної агресії",
        "principle": (
            "Judges trust advocates who display restraint, candor about weak "
            "facts, and proportionality; theatrical outrage signals weakness of "
            "proof."
        ),
        "tactical_move": (
            "State adverse facts calmly before the opponent reveals them, "
            "neutralizing ambush impact."
        ),
        "counter_move": (
            "Contrast an opponent's hyperbolic rhetoric against the bare, "
            "unadorned documentary timeline."
        ),
        "wire_invariant": (
            "Penalize unverified superlatives and exclamation inflation in "
            "evidentiary submissions."
        ),
        "severity": "medium",
        "tags": ("trial", "quintilian", "ethos", "restraint"),
    },
    {
        "rule_id": "TRIAL-002",
        "tradition": TRIAL_ADVOCACY_ADVERSARIAL,
        "arena": "judicial_trial",
        "author": "Quintilian",
        "source_work": "Institutio Oratoria",
        "title": "Narratio: Lucid, Plausible, Chronological Case Theory",
        "title_uk": "Нарація: прозора, правдоподібна й хронологічна теорія справи",
        "principle": (
            "Every trial submission requires a concise narrative of facts that "
            "is clear, internally consistent, plausible, and tightly anchored to "
            "the legal claim."
        ),
        "tactical_move": (
            "Present an unbroken chronological timeline where every contested "
            "step maps to a corroborated record."
        ),
        "counter_move": (
            "Highlight chronological gaps, physical impossibilities, or "
            "motiveless actions in the opponent's story."
        ),
        "wire_invariant": (
            "Validate monotonic timestamp consistency across all cited event "
            "records in a case narrative."
        ),
        "severity": "high",
        "tags": ("trial", "quintilian", "narratio", "timeline"),
    },
    {
        "rule_id": "TRIAL-003",
        "tradition": TRIAL_ADVOCACY_ADVERSARIAL,
        "arena": "judicial_trial",
        "author": "Marcus Tullius Cicero",
        "source_work": "De Inventione / Topica",
        "title": "Fourfold Stasis Localization",
        "title_uk": "Чотирирівнева локалізація стасису (факт, дефініція, якість, форум)",
        "principle": (
            "Before arguing, locate the exact stasis: (1) conjecture/fact (did "
            "it happen?), (2) definition (what is it?), (3) quality (was it "
            "justified?), or (4) competence/jurisdiction (is this the right forum?)."
        ),
        "tactical_move": (
            "Pin the opponent to one stasis level so they cannot evade a factual "
            "loss by silently sliding into policy justification."
        ),
        "counter_move": (
            "Concede factual occurrence explicitly when your true defense lies "
            "at the definitional or justification stasis."
        ),
        "wire_invariant": (
            "Classify every dispute node into {FACT, DEFINITION, QUALITY, "
            "JURISDICTION} and forbid unannounced stasis shifts."
        ),
        "severity": "critical",
        "tags": ("trial", "cicero", "stasis-theory", "thesis-lock"),
    },
    {
        "rule_id": "TRIAL-004",
        "tradition": TRIAL_ADVOCACY_ADVERSARIAL,
        "arena": "judicial_trial",
        "author": "Marcus Tullius Cicero",
        "source_work": "De Inventione / De Oratore",
        "title": "Dismantle the Opponent's Strongest Premise First",
        "title_uk": "Спростування найсильнішої засновки опонента передусім",
        "principle": (
            "Refuting minor errors while leaving the opponent's load-bearing "
            "pillar intact invites defeat; strike the strongest pillar directly "
            "when the audience's attention peaks."
        ),
        "tactical_move": (
            "Quote the opponent's best argument verbatim and break its necessary "
            "premise before addressing peripheral flaws."
        ),
        "counter_move": (
            "Verify that no independent alternative pillar survives after the "
            "primary ground is attacked."
        ),
        "wire_invariant": (
            "Require rebuttal turns to target the highest-weight supporting "
            "edge in the opponent's argument graph."
        ),
        "severity": "high",
        "tags": ("trial", "cicero", "refutation", "steelman"),
    },
    {
        "rule_id": "TRIAL-005",
        "tradition": TRIAL_ADVOCACY_ADVERSARIAL,
        "arena": "judicial_trial",
        "author": "Francis Wellman",
        "source_work": "The Art of Cross-Examination",
        "title": "Stop When the Contradiction Is Secured",
        "title_uk": "Зупинка після фіксації суперечності («не став зайвого питання»)",
        "principle": (
            "Never ask 'why' or 'one question too many' during cross-examination "
            "after eliciting the decisive admission; save the inference for "
            "summation."
        ),
        "tactical_move": (
            "Lock the factual admission on the record and immediately pivot to "
            "the next chapter or sit down."
        ),
        "counter_move": (
            "During redirect, rehabilitate the witness by letting them supply the "
            "omitted causal context that cross-examination deliberately excluded."
        ),
        "wire_invariant": (
            "Terminate cross-examination sub-loop immediately once target "
            "contradiction_witness is emitted."
        ),
        "severity": "high",
        "tags": ("trial", "wellman", "cross-examination", "restraint"),
    },
    {
        "rule_id": "TRIAL-006",
        "tradition": TRIAL_ADVOCACY_ADVERSARIAL,
        "arena": "judicial_trial",
        "author": "Francis Wellman",
        "source_work": "The Art of Cross-Examination",
        "title": "Three-Step Impeachment (Commit, Credit, Confront)",
        "title_uk": "Трикроковий імпічмент свідка (фіксація, довіра, конфронтація)",
        "principle": (
            "To impeach with a prior inconsistent statement, first commit the "
            "witness to the current testimony, establish the reliability of the "
            "prior record, then confront verbatim."
        ),
        "tactical_move": (
            "Close every escape route before reading the contradicting document "
            "aloud verbatim."
        ),
        "counter_move": (
            "Verify full surrounding context of the prior statement to expose "
            "selective quotation or changed temporal conditions."
        ),
        "wire_invariant": (
            "Require (current_claim_ref, prior_source_ref, verbatim_diff) tuple "
            "for any credibility impeachment claim."
        ),
        "severity": "high",
        "tags": ("trial", "wellman", "impeachment", "consistency"),
    },
    {
        "rule_id": "TRIAL-007",
        "tradition": TRIAL_ADVOCACY_ADVERSARIAL,
        "arena": "judicial_trial",
        "author": "Richard Harris",
        "source_work": "Hints on Advocacy",
        "title": "Cross-Examine Only Toward a Concrete Destination",
        "title_uk": "Перехресний допит лише за наявності чіткої доказової мети",
        "principle": (
            "Aimless repetition of direct testimony merely reinforces the "
            "opponent's witness; if a witness cannot advance your theory or be "
            "impeached, say 'No questions.'"
        ),
        "tactical_move": (
            "Decline cross-examination on harmless witnesses to deny them a "
            "second chance to persuade the tribunal."
        ),
        "counter_move": (
            "Use silence strategically on cross-examination when the witness's "
            "testimony already fails to satisfy an essential legal element."
        ),
        "wire_invariant": (
            "Disallow cross-examination queries that duplicate already-admitted "
            "record facts without a falsification target."
        ),
        "severity": "medium",
        "tags": ("trial", "harris", "cross-examination", "economy"),
    },
    {
        "rule_id": "TRIAL-008",
        "tradition": TRIAL_ADVOCACY_ADVERSARIAL,
        "arena": "judicial_trial",
        "author": "Richard Harris",
        "source_work": "Hints on Advocacy",
        "title": "Proportionate Tone Preserves Tribunal Sympathy",
        "title_uk": "Пропорційний тон як запорука довіри суду",
        "principle": (
            "Bullying a confused or honest witness alienates the fact-finder; "
            "reserve sharp confrontation strictly for proven evasion or "
            "calculated falsehood."
        ),
        "tactical_move": (
            "Use courteous precision to let factual impossibility expose the "
            "error without triggering tribunal sympathy for the witness."
        ),
        "counter_move": (
            "Object to badgering or argumentative framing to protect the witness "
            "and highlight the opponent's lack of substance."
        ),
        "wire_invariant": (
            "Distinguish epistemic error from bad-faith deception unless "
            "corroborated contradiction_count >= 2."
        ),
        "severity": "medium",
        "tags": ("trial", "harris", "tone", "credibility"),
    },
    {
        "rule_id": "TRIAL-009",
        "tradition": TRIAL_ADVOCACY_ADVERSARIAL,
        "arena": "judicial_trial",
        "author": "Thomas A. Mauet",
        "source_work": "Trial Techniques and Trials",
        "title": "Element-to-Proof Matrix Discipline",
        "title_uk": "Матриця доведення: кожен елемент норми забезпечений доказом",
        "principle": (
            "Every legal claim or defense fails if even one required statutory "
            "element lacks admissible proof; map every element to specific "
            "exhibits and testimony before trial."
        ),
        "tactical_move": (
            "Move for judgment as a matter of law by isolating the single "
            "unproven element in the opponent's matrix."
        ),
        "counter_move": (
            "Audit all required elements before closing arguments to ensure zero "
            "missing evidentiary links."
        ),
        "wire_invariant": (
            "Require complete coverage mapping from statutory_elements[] to "
            "admitted_evidence_ids[] before verdict."
        ),
        "severity": "critical",
        "tags": ("trial", "mauet", "proof-matrix", "elements"),
    },
    {
        "rule_id": "TRIAL-010",
        "tradition": TRIAL_ADVOCACY_ADVERSARIAL,
        "arena": "judicial_trial",
        "author": "Thomas A. Mauet",
        "source_work": "Trial Techniques and Trials",
        "title": "Foundation & Authentication Gate Before Inference",
        "title_uk": "Поріг належності й автентифікації доказу перед висновками",
        "principle": (
            "No exhibit, metric, or hearsay assertion may anchor an argument "
            "until chain of custody, personal knowledge, and authenticity "
            "foundation are established."
        ),
        "tactical_move": (
            "Object 'lack of foundation / speculation' to block unverified "
            "numbers or synthetic summaries from entering the record."
        ),
        "counter_move": (
            "Attach provenance metadata, timestamp, and custodian verification "
            "to every exhibit before citing it in argument."
        ),
        "wire_invariant": (
            "Reject citations referencing artifact_ids lacking verified hash or "
            "provenance_record."
        ),
        "severity": "critical",
        "tags": ("trial", "mauet", "foundation", "provenance"),
    },
    {
        "rule_id": "TRIAL-011",
        "tradition": TRIAL_ADVOCACY_ADVERSARIAL,
        "arena": "judicial_trial",
        "author": "Antonin Scalia & Bryan A. Garner",
        "source_work": "Making Your Case: The Art of Persuading Judges",
        "title": "Lead With the Deep Issue & Strongest Independent Ground",
        "title_uk": "Починати з найсильнішої підстави й глибоко сформульованого питання",
        "principle": (
            "Open with a crisp, syllogistic framing of the decisive question "
            "(under 75 words) and lead with your strongest independent legal "
            "ground; weak scattershot points dilute credibility."
        ),
        "tactical_move": (
            "Prune weak fallback arguments that invite skeptical judicial "
            "questioning and frame the opening issue so only one answer fits."
        ),
        "counter_move": (
            "Expose hidden disputed premises smuggled into an opponent's "
            "seemingly neutral 'deep issue' question."
        ),
        "wire_invariant": (
            "Enforce front-loaded BLUF issue statement <= 75 words with explicit "
            "primary_ground ranking."
        ),
        "severity": "high",
        "tags": ("trial", "scalia-garner", "appellate", "deep-issue"),
    },
    {
        "rule_id": "TRIAL-012",
        "tradition": TRIAL_ADVOCACY_ADVERSARIAL,
        "arena": "judicial_trial",
        "author": "Antonin Scalia & Bryan A. Garner",
        "source_work": "Making Your Case: The Art of Persuading Judges",
        "title": "Confront & Distinguish Adverse Authority Candidly",
        "title_uk": "Чесне розмежування несприятливого прецеденту без замовчування",
        "principle": (
            "Ignoring adverse precedent destroys credibility upon first bench "
            "inspection; surface controlling adverse authority yourself and "
            "distinguish its ratio decidendi cleanly."
        ),
        "tactical_move": (
            "Cite the opponent's omission of binding adverse authority as a "
            "fatal candor failure."
        ),
        "counter_move": (
            "Explicitly separate dicta from binding holding and map material "
            "factual distinctions."
        ),
        "wire_invariant": (
            "Require explicit disposition (DISTINGUISH or OVERRULE_REQUEST) for "
            "all retrieved counter-precedents."
        ),
        "severity": "high",
        "tags": ("trial", "scalia-garner", "candor", "precedent"),
    },
    {
        "rule_id": "TRIAL-013",
        "tradition": TRIAL_ADVOCACY_ADVERSARIAL,
        "arena": "judicial_trial",
        "author": "Larry Pozner & Roger Dodd",
        "source_work": "Cross-Examination: Science and Techniques",
        "title": "Chapter Method: One Atomic Fact Per Leading Question",
        "title_uk": "Метод глав: один атомарний факт на одне навідне запитання",
        "principle": (
            "Each cross-examination chapter proves one clear goal via short "
            "leading statements containing a single verifiable fact so the "
            "witness has zero room to spin."
        ),
        "tactical_move": (
            "Break compound assertions into single-fact yes/no propositions "
            "anchored to documents."
        ),
        "counter_move": (
            "Refuse binary yes/no traps on compound or false-premise questions "
            "by stating the compound defect cleanly."
        ),
        "wire_invariant": (
            "Limit atomic verification queries to 1 predicate per step with "
            "zero conjunctive bundling."
        ),
        "severity": "critical",
        "tags": ("trial", "pozner-dodd", "chapter-method", "atomicity"),
    },
    {
        "rule_id": "TRIAL-014",
        "tradition": TRIAL_ADVOCACY_ADVERSARIAL,
        "arena": "judicial_trial",
        "author": "Larry Pozner & Roger Dodd",
        "source_work": "Cross-Examination: Science and Techniques",
        "title": "Looping & Witness Control Without Argumentative Questions",
        "title_uk": "Циклічне закріплення факту без оціночних сперечань",
        "principle": (
            "Embed an established admission directly into the next factual "
            "question (looping) instead of arguing conclusions with the witness."
        ),
        "tactical_move": (
            "Repeat the conceded fact verbatim as the anchor for the next "
            "narrower predicate until contradiction is undeniable."
        ),
        "counter_move": (
            "Challenge looping distortions when the advocate alters a key "
            "qualifier between consecutive turns."
        ),
        "wire_invariant": (
            "Ensure chained queries preserve verbatim conceded predicate text "
            "without silent qualifier drift."
        ),
        "severity": "medium",
        "tags": ("trial", "pozner-dodd", "looping", "witness-control"),
    },
    {
        "rule_id": "TRIAL-015",
        "tradition": TRIAL_ADVOCACY_ADVERSARIAL,
        "arena": "judicial_trial",
        "author": "Iain Morley KC",
        "source_work": "The Devil's Advocate",
        "title": "Good-Faith Concession to Build Tribunal Trust",
        "title_uk": "Добросовісна поступка для зміцнення довіри колегії",
        "principle": (
            "Fighting over undeniable points marks an advocate as dogmatic; "
            "promptly conceding the indisputable makes the tribunal trust your "
            "firmness where it counts."
        ),
        "tactical_move": (
            "Acknowledge undisputed timeline or technical constraints cleanly "
            "and pivot straight to the contested legal threshold."
        ),
        "counter_move": (
            "Reject false 'partial concessions' that quietly retain the very "
            "premise being ostensibly surrendered."
        ),
        "wire_invariant": (
            "Log acknowledged undisputed facts into shared_ground_facts[] "
            "before scoring contested claims."
        ),
        "severity": "medium",
        "tags": ("trial", "morley", "concession", "trust"),
    },
    {
        "rule_id": "TRIAL-016",
        "tradition": TRIAL_ADVOCACY_ADVERSARIAL,
        "arena": "judicial_trial",
        "author": "Iain Morley KC",
        "source_work": "The Devil's Advocate",
        "title": "Pre-Solve the Tribunal's Hardest Question First",
        "title_uk": "Випередження найскладнішого запитання суду до виступу",
        "principle": (
            "Every case contains one killer question the bench will inevitably "
            "ask; prepare and stress-test that answer before drafting the rest "
            "of the advocacy."
        ),
        "tactical_move": (
            "Surface the killer vulnerability proactively in round 1 with a "
            "disciplined two-sentence answer."
        ),
        "counter_move": (
            "Ask the single killer question directly when an opponent builds an "
            "elaborate facade around a silent fatal flaw."
        ),
        "wire_invariant": (
            "Require each proposal to declare and answer max_vulnerability_q "
            "before entering final deliberation."
        ),
        "severity": "high",
        "tags": ("trial", "morley", "premortem", "hard-question"),
    },
    {
        "rule_id": "TRIAL-017",
        "tradition": TRIAL_ADVOCACY_ADVERSARIAL,
        "arena": "judicial_trial",
        "author": "Rick Friedman & Patrick Malone",
        "source_work": (
            "Rules of the Road: A Plaintiff Lawyer's Guide to Proving Liability"
        ),
        "title": "Anchor Liability to Universal Operational Rules",
        "title_uk": "Прив’язка відповідальності до чіткого універсального правила",
        "principle": (
            "Vague accusations of 'unreasonableness' fail; establish simple, "
            "unambiguous operational rules that the defendant itself admits "
            "must never be violated."
        ),
        "tactical_move": (
            "Get the opponent to endorse the safety or integrity rule first, "
            "then prove the violation from their own logs."
        ),
        "counter_move": (
            "Expose retrospective invention of fake absolute rules that were "
            "neither codified nor feasible ex ante."
        ),
        "wire_invariant": (
            "Bind every breach finding to an explicit pre-existing norm_id "
            "with binary pass/fail criteria."
        ),
        "severity": "high",
        "tags": ("trial", "friedman-malone", "rules-of-the-road", "liability"),
    },
    {
        "rule_id": "TRIAL-018",
        "tradition": TRIAL_ADVOCACY_ADVERSARIAL,
        "arena": "judicial_trial",
        "author": "Rick Friedman & Patrick Malone",
        "source_work": (
            "Rules of the Road: A Plaintiff Lawyer's Guide to Proving Liability"
        ),
        "title": "Expose Institutional Confusion & Deflection Defenses",
        "title_uk": "Викриття тактики штучної складності та перекладання провини",
        "principle": (
            "Defending parties often manufacture fog—'it is too complex for "
            "simple rules' or 'everyone shares blame'—to obscure plain breach "
            "of duty."
        ),
        "tactical_move": (
            "Cut through manufactured technical fog by restoring the binary "
            "duty-breach-causation chain."
        ),
        "counter_move": (
            "Provide genuine mechanistic nuance only where it alters causal "
            "attribution rather than merely adding jargon."
        ),
        "wire_invariant": (
            "Require causal_chain[] to trace from specific actor breach to "
            "observed harm without unattributed diffusion."
        ),
        "severity": "high",
        "tags": ("trial", "friedman-malone", "anti-fog", "causation"),
    },
    {
        "rule_id": "TRIAL-019",
        "tradition": TRIAL_ADVOCACY_ADVERSARIAL,
        "arena": "judicial_trial",
        "author": "Анатолій Коні",
        "source_work": "Нравственные начала в уголовном процессе",
        "title": "Prosecutorial Duty & Ban on Converting Doubt Into Guilt",
        "title_uk": "Моральний обов’язок обвинувача й заборона трактувати сумнів як вину",
        "principle": (
            "The advocate for the state seeks truth and justice, never a "
            "conviction at all costs; unresolved ambiguity or silence may never "
            "be rhetorically spun into proof of guilt."
        ),
        "tactical_move": (
            "Withdraw or narrow unsupported counts immediately when trial proof "
            "falls short of moral and legal certainty."
        ),
        "counter_move": (
            "Rebuke accusatory inference built on speculation ('if innocent, "
            "why didn't they...') as a reversal of the burden of proof."
        ),
        "wire_invariant": (
            "Forbid converting ABSENCE_OF_EVIDENCE or SILENCE into affirmative "
            "PROOF_OF_FAULT."
        ),
        "severity": "critical",
        "tags": ("trial", "koni", "ethics", "burden-of-proof"),
    },
    {
        "rule_id": "TRIAL-020",
        "tradition": TRIAL_ADVOCACY_ADVERSARIAL,
        "arena": "judicial_trial",
        "author": "Ярослав Зейкан",
        "source_work": "Захист у кримінальному провадженні",
        "title": "Suppression of Tainted Evidence via Procedural Defect",
        "title_uk": "Виключення недопустимих доказів через процесуальний дефект",
        "principle": (
            "Evidence obtained through substantial violation of procedural "
            "guarantees or unauthorized access is inadmissible and taints "
            "derivative findings (fruit of the poisonous tree)."
        ),
        "tactical_move": (
            "Audit every investigative protocol chronologically for missing "
            "warrants, broken chain of custody, or coerced waivers."
        ),
        "counter_move": (
            "Prove an untainted, genuinely independent evidentiary source if "
            "seeking to sustain an overlapping factual finding."
        ),
        "wire_invariant": (
            "Quarantine any evidence_node marked PROCEDURALLY_TAINTED and "
            "invalidate all downstream inference edges."
        ),
        "severity": "critical",
        "tags": ("trial", "zeykan", "ukrainian-canon", "admissibility"),
    },
    {
        "rule_id": "TRIAL-021",
        "tradition": TRIAL_ADVOCACY_ADVERSARIAL,
        "arena": "judicial_trial",
        "author": "Ярослав Зейкан",
        "source_work": "Адвокат: навички професії",
        "title": "Defense Counter-Theory Anchored in Unresolved Doubt",
        "title_uk": "Контрверсія захисту на ґрунті неусувних сумнівів (in dubio pro reo)",
        "principle": (
            "An effective defense does not merely negate isolated claims; it "
            "offers a coherent alternative hypothesis consistent with all "
            "admitted facts, activating in dubio pro reo."
        ),
        "tactical_move": (
            "Synthesize every unexplained anomaly into a coherent alternative "
            "timeline that defeats exclusivity of the prosecution theory."
        ),
        "counter_move": (
            "Test whether the defense counter-theory contradicts physically "
            "verified timestamps or immutable forensic records."
        ),
        "wire_invariant": (
            "Require adjudicator to verify alternative_hypothesis_ruled_out "
            "before upholding an adverse finding."
        ),
        "severity": "high",
        "tags": ("trial", "zeykan", "ukrainian-canon", "in-dubio-pro-reo"),
    },
    {
        "rule_id": "TRIAL-022",
        "tradition": TRIAL_ADVOCACY_ADVERSARIAL,
        "arena": "judicial_trial",
        "author": "Микола Ясинок",
        "source_work": "Судова риторика та цивільне судочинство",
        "title": "Substantive Evidentiary Sequencing in Judicial Summation",
        "title_uk": "Предметна доказова послідовність у судовій промові",
        "principle": (
            "Closing advocacy persuades the bench when factual circumstances, "
            "relevant statutory norms, and verified evidence are sequenced in "
            "strictly parallel analytical blocks."
        ),
        "tactical_move": (
            "Structure judicial summation by legal norm -> proven facts -> "
            "rejected counter-arguments -> exact requested disposition."
        ),
        "counter_move": (
            "Point out when an opponent's closing speech substitutes emotional "
            "peroration for explicit norm-to-evidence alignment."
        ),
        "wire_invariant": (
            "Validate summation payload blocks follow [NORM, PROVEN_FACTS, "
            "REBUTTAL, RELIEF_REQUESTED] order."
        ),
        "severity": "medium",
        "tags": ("trial", "yasynok", "ukrainian-canon", "summation"),
    },
    # =========================================================================
    # 3. LOGICAL_ERISTIC_DEFENSE (20 rules: ERIS-001 .. ERIS-020)
    # =========================================================================
    {
        "rule_id": "ERIS-001",
        "tradition": LOGICAL_ERISTIC_DEFENSE,
        "arena": "eristic_dialectic",
        "author": "Сергій Поварнін",
        "source_work": "Спор. О теории и практике спора",
        "title": "Thesis Crystallization Before Contestation",
        "title_uk": "Кристалізація тези до початку суперечки",
        "principle": (
            "No rational dispute is possible until the exact thesis, its scope, "
            "and key definitions are stated explicitly and locked; vague theses "
            "enable infinite evasion."
        ),
        "tactical_move": (
            "Pause immediately at turn 1 and force an unambiguous one-sentence "
            "thesis formulation before offering any proof or rebuttal."
        ),
        "counter_move": (
            "Confirm both sides endorse the exact crystallized wording in "
            "writing so later narrowing cannot be called distortion."
        ),
        "wire_invariant": (
            "Freeze thesis_statement and term_glossary hashes in turn 0 before "
            "admitting argument or critique edges."
        ),
        "severity": "critical",
        "tags": ("eristic", "povarnin", "thesis-crystallization", "scope-lock"),
    },
    {
        "rule_id": "ERIS-002",
        "tradition": LOGICAL_ERISTIC_DEFENSE,
        "arena": "eristic_dialectic",
        "author": "Сергій Поварнін",
        "source_work": "Спор. О теории и практике спора",
        "title": "Detect & Halt Thesis Substitution (Ignoratio Elenchi)",
        "title_uk": "Виявлення та припинення підміни тези",
        "principle": (
            "The most pervasive eristic trick is subtly replacing the agreed "
            "thesis T with an easier target T' (stronger, weaker, or adjacent) "
            "and claiming victory over T."
        ),
        "tactical_move": (
            "Place original thesis T and the opponent's attacked claim T' side "
            "by side and demonstrate the unagreed delta."
        ),
        "counter_move": (
            "If you seek to narrow or amend T, declare an explicit thesis "
            "amendment rather than disguising it as refutation of T."
        ),
        "wire_invariant": (
            "Compare every rebuttal target_claim_id against the locked "
            "thesis_statement; reject unacknowledged thesis drift."
        ),
        "severity": "critical",
        "tags": ("eristic", "povarnin", "thesis-substitution", "strawman"),
    },
    {
        "rule_id": "ERIS-003",
        "tradition": LOGICAL_ERISTIC_DEFENSE,
        "arena": "eristic_dialectic",
        "author": "Сергій Поварнін",
        "source_work": "Спор. О теории и практике спора",
        "title": "Strict Ad Rem Discipline Over Ad Hominem / Ad Personam",
        "title_uk": "Суворе утримання спору ad rem замість переходу на особу",
        "principle": (
            "Valid disputation tests truth against objective reality (ad rem), "
            "not against the opponent's character, hypocrisy, or personal "
            "consistencies (ad hominem / tu quoque)."
        ),
        "tactical_move": (
            "Acknowledge or dismiss personal barbs in half a clause and pull "
            "the exchange rigidly back to the truth-value of the thesis."
        ),
        "counter_move": (
            "Use ad concessum (testing internal inconsistency of the opponent's "
            "own stated premises) only explicitly, never as a character smear."
        ),
        "wire_invariant": (
            "Classify attacks on speaker attributes as INVALID_EDGE unless "
            "evaluating sworn witness credibility under trial rules."
        ),
        "severity": "critical",
        "tags": ("eristic", "povarnin", "ad-rem", "ad-hominem"),
    },
    {
        "rule_id": "ERIS-004",
        "tradition": LOGICAL_ERISTIC_DEFENSE,
        "arena": "eristic_dialectic",
        "author": "Сергій Поварнін",
        "source_work": "Спор. О теории и практике спора",
        "title": "Onus Probandi Lock (He Who Asserts Must Prove)",
        "title_uk": "Непорушність тягаря доведення (onus probandi)",
        "principle": (
            "The affirmative claimant bears the burden of proof; demanding that "
            "the skeptic prove a universal negative reverses onus probandi and "
            "invalidates the exchange."
        ),
        "tactical_move": (
            "Refuse inverted challenges ('prove my unsupported claim is false') "
            "and restate the claimant's unmet evidentiary obligation."
        ),
        "counter_move": (
            "Assume the burden affirmatively whenever proposing a change from "
            "baseline or introducing an extraordinary existential claim."
        ),
        "wire_invariant": (
            "Bind onus_probandi_owner to the affirmative claimant of each edge; "
            "unproven assertions default to UNSUPPORTED."
        ),
        "severity": "critical",
        "tags": ("eristic", "povarnin", "onus-probandi", "shifting-burden"),
    },
    {
        "rule_id": "ERIS-005",
        "tradition": LOGICAL_ERISTIC_DEFENSE,
        "arena": "eristic_dialectic",
        "author": "Сергій Поварнін",
        "source_work": "Спор. О теории и практике спора",
        "title": "Distinguish Proof Failure From Thesis Falsity",
        "title_uk": "Розмежування хибності доказу та хибності самої тези",
        "principle": (
            "Refuting one weak argument offered for thesis T proves only that "
            "this argument fails—not that T itself is false; conversely, "
            "defending T requires replacing failed grounds."
        ),
        "tactical_move": (
            "Prevent an opponent from declaring thesis T disproved merely "
            "because one subsidiary illustration was flawed."
        ),
        "counter_move": (
            "Demand that the proponent supply valid independent grounds once a "
            "supporting premise collapses rather than pretending T stands proved."
        ),
        "wire_invariant": (
            "Model argument_status(T) separately from ground_validity(G_i); "
            "falsifying G_i removes support without negating T."
        ),
        "severity": "high",
        "tags": ("eristic", "povarnin", "fallacy-fallacy", "proof-structure"),
    },
    {
        "rule_id": "ERIS-006",
        "tradition": LOGICAL_ERISTIC_DEFENSE,
        "arena": "eristic_dialectic",
        "author": "Сергій Поварнін",
        "source_work": "Спор. О теории и практике спора",
        "title": "Equivocation & Elastic Term Containment",
        "title_uk": "Контейнер проти багатозначності й гумових термінів",
        "principle": (
            "Terms with shifting everyday vs. technical senses allow a debater "
            "to prove a claim under sense A and collect conclusions under "
            "sense B."
        ),
        "tactical_move": (
            "Substitute the explicit operational definition directly into the "
            "opponent's sentence whenever equivocation is suspected."
        ),
        "counter_move": (
            "Pin subscripted meanings (term_1 vs. term_2) in the shared "
            "glossary and ban unsubscripted reuse."
        ),
        "wire_invariant": (
            "Require single canonical sense_id per term token across premise "
            "and conclusion statements."
        ),
        "severity": "high",
        "tags": ("eristic", "povarnin", "equivocation", "definitions"),
    },
    {
        "rule_id": "ERIS-007",
        "tradition": LOGICAL_ERISTIC_DEFENSE,
        "arena": "eristic_dialectic",
        "author": "Arthur Schopenhauer",
        "source_work": "Eristische Dialektik (The Art of Being Right)",
        "title": "Anti-Stratagem 1: Block Hyperbolic Extension (Motte-and-Bailey)",
        "title_uk": "Антистратагема 1: блокування гіперболічного розширення тези",
        "principle": (
            "Opponents inflate your nuanced conditional claim into an absurd "
            "universal absolute to refute it easily, or retreat to a truism "
            "when pressed (Stratagem 1)."
        ),
        "tactical_move": (
            "Immediately restore your exact modal qualifiers and domain bounds "
            "whenever an opponent drops 'under condition C' or 'typically'."
        ),
        "counter_move": (
            "Quote the opponent's exact bounded claim verbatim before testing "
            "for counterexamples within that true domain."
        ),
        "wire_invariant": (
            "Reject counterexamples targeting claim C' if quantifier(C') > "
            "quantifier(C) in original thesis."
        ),
        "severity": "critical",
        "tags": ("eristic", "schopenhauer", "motte-and-bailey", "extension"),
    },
    {
        "rule_id": "ERIS-008",
        "tradition": LOGICAL_ERISTIC_DEFENSE,
        "arena": "eristic_dialectic",
        "author": "Arthur Schopenhauer",
        "source_work": "Eristische Dialektik (The Art of Being Right)",
        "title": "Anti-Stratagem 2: Freeze Homonymy & Mid-Debate Term Drift",
        "title_uk": "Антистратагема 2: фіксація омонімів і зміщення понять",
        "principle": (
            "Sophists exploit identical words covering distinct concepts "
            "(Stratagem 2) to transfer assent from an obvious meaning to a "
            "contested one."
        ),
        "tactical_move": (
            "Split the ambiguous word into distinct numbered definitions and "
            "demand the opponent choose which definition their premise uses."
        ),
        "counter_move": (
            "Check every syllogistic middle term for strict semantic identity "
            "between major and minor premises."
        ),
        "wire_invariant": (
            "Trigger EQUIVOCATION_HALT when a shared lexical token maps to "
            "divergent semantic embeddings across premise and conclusion."
        ),
        "severity": "high",
        "tags": ("eristic", "schopenhauer", "homonymy", "equivocation"),
    },
    {
        "rule_id": "ERIS-009",
        "tradition": LOGICAL_ERISTIC_DEFENSE,
        "arena": "eristic_dialectic",
        "author": "Arthur Schopenhauer",
        "source_work": "Eristische Dialektik (The Art of Being Right)",
        "title": "Anti-Stratagem 11/12: Block Premature Universal Induction",
        "title_uk": "Антистратагема 11–12: заборона неправомірного узагальнення",
        "principle": (
            "Agreeing to isolated examples does not concede a universal rule "
            "(Stratagem 11), nor do euphemistic labels alter causal reality "
            "(Stratagem 12)."
        ),
        "tactical_move": (
            "State explicitly 'conceded for case X only, not as a universal "
            "principle' and strip loaded euphemisms back to neutral metrics."
        ),
        "counter_move": (
            "Present statistical sample size, denominator, and selection "
            "criteria before claiming generalization."
        ),
        "wire_invariant": (
            "Forbid promotion of existential witness (EXISTS x) to universal "
            "rule (FORALL x) without statistical/deductive warrant."
        ),
        "severity": "high",
        "tags": ("eristic", "schopenhauer", "hasty-generalization", "labeling"),
    },
    {
        "rule_id": "ERIS-010",
        "tradition": LOGICAL_ERISTIC_DEFENSE,
        "arena": "eristic_dialectic",
        "author": "Arthur Schopenhauer",
        "source_work": "Eristische Dialektik (The Art of Being Right)",
        "title": "Anti-Stratagem 14/28: Rebut Premature Q.E.D. & Audience Appeals",
        "title_uk": "Антистратагема 14/28: нейтралізація фіктивного «отже, доведено»",
        "principle": (
            "An opponent may triumphantly proclaim 'therefore proved!' after "
            "non-sequitur premises (Stratagem 14) or appeal to lay prejudice "
            "(Stratagem 28) to fake closure."
        ),
        "tactical_move": (
            "Halt premature victory declarations by naming the missing deductive "
            "link between premises and conclusion."
        ),
        "counter_move": (
            "Evaluate every conclusion solely against verified premise "
            "entailment, ignoring rhetorical applause or confidence markers."
        ),
        "wire_invariant": (
            "Ignore self-declared QED/SOLVED confidence tags unless the "
            "entailment checker verifies all premise dependencies."
        ),
        "severity": "high",
        "tags": ("eristic", "schopenhauer", "non-sequitur", "ad-populum"),
    },
    {
        "rule_id": "ERIS-011",
        "tradition": LOGICAL_ERISTIC_DEFENSE,
        "arena": "eristic_dialectic",
        "author": "Arthur Schopenhauer",
        "source_work": "Eristische Dialektik (The Art of Being Right)",
        "title": "Anti-Stratagem 29/38: Block Diversion & Personal Escape",
        "title_uk": "Антистратагема 29/38: повернення з диверсії та образ",
        "principle": (
            "When cornered, an eristic opponent changes the subject (Stratagem "
            "29) or resorts to personal insult (Stratagem 38) to derail the "
            "refutation."
        ),
        "tactical_move": (
            "Name the diversion explicitly ('you have abandoned point X without "
            "answering'), decline the bait, and re-pin the cornered question."
        ),
        "counter_move": (
            "If you cannot answer point X, concede point X honestly instead of "
            "pivoting to an unrelated grievance."
        ),
        "wire_invariant": (
            "Require explicit disposition (CONCEDE or REBUT) of the active "
            "unresolved challenge before opening a new topic."
        ),
        "severity": "critical",
        "tags": ("eristic", "schopenhauer", "diversion", "red-herring"),
    },
    {
        "rule_id": "ERIS-012",
        "tradition": LOGICAL_ERISTIC_DEFENSE,
        "arena": "eristic_dialectic",
        "author": "Arthur Schopenhauer",
        "source_work": "Eristische Dialektik (The Art of Being Right)",
        "title": "Anti-Stratagem 30/32: Dismantle Fake Authority & Poison Labels",
        "title_uk": "Антистратагема 30/32: деконструкція авторитету та ярликів",
        "principle": (
            "Citing irrelevant or misquoted authorities (Stratagem 30) or "
            "tarring a thesis with a hated label ('that is just Xism', "
            "Stratagem 32) evades merits."
        ),
        "tactical_move": (
            "Verify the cited authority's actual domain and exact text, and "
            "demand proof that the feared consequence follows from the thesis."
        ),
        "counter_move": (
            "Cite only domain-qualified authorities with exact page/section "
            "pointers and refute propositions, never ideological labels."
        ),
        "wire_invariant": (
            "Reject citation badges lacking exact source_ref or label-only "
            "dismissals lacking causal refutation."
        ),
        "severity": "high",
        "tags": ("eristic", "schopenhauer", "authority-fallacy", "guilt-by-association"),
    },
    {
        "rule_id": "ERIS-013",
        "tradition": LOGICAL_ERISTIC_DEFENSE,
        "arena": "eristic_dialectic",
        "author": "Stephen Toulmin",
        "source_work": "The Uses of Argument",
        "title": "Toulmin Core Triad: Claim, Grounds, and Explicit Warrant",
        "title_uk": "Ядро Тулміна: теза, дані та явна логічна гарантія (warrant)",
        "principle": (
            "Data alone never proves a claim; an argument is inspectable only "
            "when the inference license (warrant) connecting grounds to claim "
            "is stated explicitly."
        ),
        "tactical_move": (
            "Ask 'granted your data D, what general rule W licenses leaping to "
            "claim C?' to expose silent logical gaps."
        ),
        "counter_move": (
            "Pair every empirical datum with its explicit inference warrant "
            "rather than leaving the bridge implicit."
        ),
        "wire_invariant": (
            "Require every argument object to populate non-empty {claim, "
            "grounds, warrant} fields."
        ),
        "severity": "critical",
        "tags": ("eristic", "toulmin", "warrant", "argument-structure"),
    },
    {
        "rule_id": "ERIS-014",
        "tradition": LOGICAL_ERISTIC_DEFENSE,
        "arena": "eristic_dialectic",
        "author": "Stephen Toulmin",
        "source_work": "The Uses of Argument",
        "title": "Mandatory Backing Behind Contestable Warrants",
        "title_uk": "Обов’язкове підґрунтя (backing) для спірної логічної гарантії",
        "principle": (
            "When an opponent challenges your inference rule (warrant), you must "
            "produce independent backing (statute, empirical law, benchmark, or "
            "axiom) supporting the warrant itself."
        ),
        "tactical_move": (
            "Challenge the warrant's own validity rather than endlessly "
            "quibbling over raw data points."
        ),
        "counter_move": (
            "Attach domain-specific empirical or formal backing whenever a "
            "warrant is contested across disciplines."
        ),
        "wire_invariant": (
            "Require backing_ref whenever warrant_contested == True before "
            "accepting downstream claims."
        ),
        "severity": "high",
        "tags": ("eristic", "toulmin", "backing", "circular-reasoning"),
    },
    {
        "rule_id": "ERIS-015",
        "tradition": LOGICAL_ERISTIC_DEFENSE,
        "arena": "eristic_dialectic",
        "author": "Stephen Toulmin",
        "source_work": "The Uses of Argument",
        "title": "Modal Qualifier Discipline Against Over-Claiming",
        "title_uk": "Дисципліна модального кваліфікатора проти перебільшення",
        "principle": (
            "Every substantive conclusion requires an explicit modal qualifier "
            "('necessarily', 'presumably', 'in 95% of cases') calibrated to "
            "the strength of its warrant."
        ),
        "tactical_move": (
            "Attack uncalibrated absolutes ('always', 'proves beyond doubt') "
            "when the underlying warrant is merely probabilistic."
        ),
        "counter_move": (
            "State exact confidence bounds and scope limits upfront so single "
            "edge anomalies cannot falsify your core claim."
        ),
        "wire_invariant": (
            "Require qualifier in {NECESSARY, PROBABLE, PRESUMPTIVE, BOUNDED} "
            "matching the weakest link in grounds/warrant."
        ),
        "severity": "medium",
        "tags": ("eristic", "toulmin", "qualifier", "calibration"),
    },
    {
        "rule_id": "ERIS-016",
        "tradition": LOGICAL_ERISTIC_DEFENSE,
        "arena": "eristic_dialectic",
        "author": "Stephen Toulmin",
        "source_work": "The Uses of Argument",
        "title": "Explicit Rebuttal Registry ('Unless' Exception Conditions)",
        "title_uk": "Явний реєстр умов спростування (rebuttal) для кожної тези",
        "principle": (
            "A mature argument explicitly enumerates the rebuttal conditions "
            "('unless condition R holds') under which the warrant's authority "
            "is defeated."
        ),
        "tactical_move": (
            "Trigger the proponent's own declared 'unless' condition or expose "
            "their failure to specify any defeaters."
        ),
        "counter_move": (
            "Document known exception regimes upfront and verify empirically "
            "that none of those defeaters are active."
        ),
        "wire_invariant": (
            "Require non-empty rebuttal_conditions[] on every non-tautological "
            "proposal."
        ),
        "severity": "high",
        "tags": ("eristic", "toulmin", "rebuttal", "defeasibility"),
    },
    {
        "rule_id": "ERIS-017",
        "tradition": LOGICAL_ERISTIC_DEFENSE,
        "arena": "eristic_dialectic",
        "author": "Douglas Walton",
        "source_work": "Argumentation Schemes",
        "title": "Critical Questions Gate for Appeal to Expert Opinion",
        "title_uk": "Контрольні питання Волтона для апеляції до експерта",
        "principle": (
            "Argument from expert opinion is presumptively valid only while "
            "satisfying Walton's 6 critical questions: expertise, field match, "
            "exact quote, trustworthiness, peer consensus, and evidence backing."
        ),
        "tactical_move": (
            "Shift the burden back onto an authority-citing opponent by asking "
            "which of the 6 critical questions remains unanswered."
        ),
        "counter_move": (
            "Pre-answer field relevance, primary source quote, and empirical "
            "backing whenever citing an expert."
        ),
        "wire_invariant": (
            "Validate expert_citation passes [FIELD_MATCH, EXACT_SOURCE, "
            "CONFLICT_CHECK, EVIDENCE_LINK] checks."
        ),
        "severity": "high",
        "tags": ("eristic", "walton", "critical-questions", "expert-opinion"),
    },
    {
        "rule_id": "ERIS-018",
        "tradition": LOGICAL_ERISTIC_DEFENSE,
        "arena": "eristic_dialectic",
        "author": "Douglas Walton",
        "source_work": "Argumentation Schemes",
        "title": "Critical Questions for Argument From Analogy",
        "title_uk": "Контрольні питання для аргументу за аналогією",
        "principle": (
            "An analogy succeeds only if the source and target cases share "
            "relevant causal properties and no critical disanalogy defeats the "
            "transferred inference."
        ),
        "tactical_move": (
            "Break a misleading metaphor by naming the decisive structural "
            "disanalogy between the two domains."
        ),
        "counter_move": (
            "Map explicit structural correspondences and prove why remaining "
            "differences do not alter the causal mechanism."
        ),
        "wire_invariant": (
            "Require (shared_mechanism, disanalogy_check) fields whenever an "
            "argument uses ANALOGY scheme."
        ),
        "severity": "medium",
        "tags": ("eristic", "walton", "analogy", "false-analogy"),
    },
    {
        "rule_id": "ERIS-019",
        "tradition": LOGICAL_ERISTIC_DEFENSE,
        "arena": "eristic_dialectic",
        "author": "Douglas Walton",
        "source_work": "Burden of Proof, Presumption and Argumentation",
        "title": "Dialogical Burden Shifting & Critical Question Symmetry",
        "title_uk": "Діалогічний перехід тягаря доведення та критичні питання",
        "principle": (
            "In presumptive argumentation, asking a legitimate critical question "
            "shifts the burden of production back to the proponent until the "
            "defeater is answered."
        ),
        "tactical_move": (
            "Prevent opponents from dismissing critical questions as 'mere "
            "skepticism' when the scheme explicitly requires an answer."
        ),
        "counter_move": (
            "Distinguish scheme-grounded critical questions (which shift burden) "
            "from bare repetition of already-answered doubts."
        ),
        "wire_invariant": (
            "Track active_burden_holder dynamically per scheme critical_question "
            "state."
        ),
        "severity": "high",
        "tags": ("eristic", "walton", "burden-of-proof", "dialogue-games"),
    },
    {
        "rule_id": "ERIS-020",
        "tradition": LOGICAL_ERISTIC_DEFENSE,
        "arena": "eristic_dialectic",
        "author": "Douglas Walton",
        "source_work": "Informal Logic: A Pragmatic Approach",
        "title": "Decompose Complex Questions (Plurium Interrogationum)",
        "title_uk": "Розщеплення маніпулятивного складного питання",
        "principle": (
            "A loaded question smuggles an unproven presupposition inside an "
            "interrogative wrapper so any direct answer concedes the hidden "
            "premise."
        ),
        "tactical_move": (
            "Refuse direct yes/no replies, extract the hidden presupposition "
            "explicitly, and answer each sub-question separately."
        ),
        "counter_move": (
            "Establish the prerequisite factual premise first before asking any "
            "follow-up question dependent on it."
        ),
        "wire_invariant": (
            "Reject questions embedding unproven presuppositions unless broken "
            "into sequential dependency-ordered queries."
        ),
        "severity": "high",
        "tags": ("eristic", "walton", "loaded-question", "presupposition"),
    },
    # =========================================================================
    # 4. CLASSICAL_AND_ANGLO_RHETORIC (17 rules: RHET-001 .. RHET-017)
    # =========================================================================
    {
        "rule_id": "RHET-001",
        "tradition": CLASSICAL_AND_ANGLO_RHETORIC,
        "arena": "rhetoric_persuasion",
        "author": "Aristotle",
        "source_work": "Rhetoric",
        "title": "Logos-Ethos-Pathos Alignment Without Pathos Hijack",
        "title_uk": "Баланс логосу, етосу й пафосу без емоційного захоплення",
        "principle": (
            "Genuine persuasion integrates rational proof (logos), credible "
            "character (ethos), and proportionate emotion (pathos), never "
            "using pathos to override missing evidence."
        ),
        "tactical_move": (
            "Anchor every high-stakes value appeal to concrete factual stakes "
            "and verifiable consequences."
        ),
        "counter_move": (
            "Strip emotional adjectives from an opponent's speech and check "
            "whether any logos syllogism survives."
        ),
        "wire_invariant": (
            "Require logos_evidence_count >= 1 before allowing motivational or "
            "urgency framing."
        ),
        "severity": "high",
        "tags": ("rhetoric", "aristotle", "logos-ethos-pathos", "pathos-hijack"),
    },
    {
        "rule_id": "RHET-002",
        "tradition": CLASSICAL_AND_ANGLO_RHETORIC,
        "arena": "rhetoric_persuasion",
        "author": "Aristotle",
        "source_work": "Rhetoric",
        "title": "Enthymeme Accountability: Surface Hidden Major Premises",
        "title_uk": "Відкриття прихованої більшої засновки в ентимемі",
        "principle": (
            "Rhetorical arguments work via enthymemes—syllogisms with an "
            "unstated major premise assumed shared; exposing that silent "
            "premise reveals whether the argument holds."
        ),
        "tactical_move": (
            "Reconstruct the opponent's enthymeme in full 3-line syllogistic "
            "form and test the hidden premise for counterexamples."
        ),
        "counter_move": (
            "Ensure any implicit premise you rely on would be affirmed by a "
            "skeptical audience if stated aloud."
        ),
        "wire_invariant": (
            "Expand suppressed major premises explicitly when auditing compact "
            "deliberative claims."
        ),
        "severity": "high",
        "tags": ("rhetoric", "aristotle", "enthymeme", "hidden-premise"),
    },
    {
        "rule_id": "RHET-003",
        "tradition": CLASSICAL_AND_ANGLO_RHETORIC,
        "arena": "rhetoric_persuasion",
        "author": "Chaim Perelman & Lucie Olbrechts-Tyteca",
        "source_work": "The New Rhetoric: A Treatise on Argumentation",
        "title": "Universal Audience Test Against Parochial Sophistry",
        "title_uk": "Критерій універсальної аудиторії проти вузькогрупових софізмів",
        "principle": (
            "An argument achieves rational validity when it persuades not "
            "merely a partisan in-group, but a constructed universal audience "
            "of competent, disinterested reasoners."
        ),
        "tactical_move": (
            "Test whether an opponent's justification collapses as soon as it "
            "is restated for an impartial external observer."
        ),
        "counter_move": (
            "Ground public recommendations in principles and evidence valid "
            "across ideological or faction boundaries."
        ),
        "wire_invariant": (
            "Evaluate rationale invariance under role-reversal and impartial "
            "observer framing."
        ),
        "severity": "high",
        "tags": ("rhetoric", "perelman", "universal-audience", "impartiality"),
    },
    {
        "rule_id": "RHET-004",
        "tradition": CLASSICAL_AND_ANGLO_RHETORIC,
        "arena": "rhetoric_persuasion",
        "author": "Chaim Perelman & Lucie Olbrechts-Tyteca",
        "source_work": "The New Rhetoric: A Treatise on Argumentation",
        "title": "Dissociation of Concepts (Appearance vs. Reality)",
        "title_uk": "Дисоціація понять: розмежування удаваного й сутнісного",
        "principle": (
            "Resolve conceptual contradictions by splitting a compromised "
            "notion into Term I (mere appearance/form) and Term II (authentic "
            "substance/norm)."
        ),
        "tactical_move": (
            "Dissociate 'nominal compliance' from 'substantive security' when "
            "an opponent hides behind formal checklists."
        ),
        "counter_move": (
            "Prevent arbitrary dissociation by giving empirical, testable criteria "
            "for Term II rather than 'No True Scotsman' exclusions."
        ),
        "wire_invariant": (
            "Require explicit observable discriminator whenever splitting a "
            "concept via dissociation."
        ),
        "severity": "medium",
        "tags": ("rhetoric", "perelman", "dissociation", "no-true-scotsman"),
    },
    {
        "rule_id": "RHET-005",
        "tradition": CLASSICAL_AND_ANGLO_RHETORIC,
        "arena": "rhetoric_persuasion",
        "author": "Edward P. J. Corbett & Robert J. Connors",
        "source_work": "Classical Rhetoric for the Modern Student",
        "title": "Systematic Topics of Invention Audit",
        "title_uk": "Системна перевірка за топами інвенції",
        "principle": (
            "Complete deliberative invention checks definition, comparison, "
            "cause-effect, antecedent-consequent, and circumstance so critical "
            "angles are never omitted."
        ),
        "tactical_move": (
            "Audit an opponent's proposal across the missing topic—usually "
            "second-order consequences or opportunity cost."
        ),
        "counter_move": (
            "Cover definition, causal mechanism, comparison baseline, and "
            "feasibility constraints in every structured brief."
        ),
        "wire_invariant": (
            "Verify proposals address [DEFINITION, CAUSALITY, COMPARISON, "
            "CIRCUMSTANCE] before synthesis."
        ),
        "severity": "medium",
        "tags": ("rhetoric", "corbett-connors", "invention", "topoi"),
    },
    {
        "rule_id": "RHET-006",
        "tradition": CLASSICAL_AND_ANGLO_RHETORIC,
        "arena": "rhetoric_persuasion",
        "author": "Kenneth Burke",
        "source_work": "A Rhetoric of Motives",
        "title": "Consubstantial Identification Before Contestation",
        "title_uk": "Ідентифікація спільних цілей перед конфронтацією позицій",
        "principle": (
            "Persuasion succeeds only where the speaker establishes genuine "
            "shared ground and common stakes (identification) before arguing "
            "divergent means."
        ),
        "tactical_move": (
            "Open by naming the exact shared objective and constraint both "
            "parties uphold before contesting execution choices."
        ),
        "counter_move": (
            "Reject manipulative pseudo-identification that feigns shared goals "
            "while smuggling opposite outcomes."
        ),
        "wire_invariant": (
            "Record shared_objective_statement before branching into competing "
            "implementation proposals."
        ),
        "severity": "medium",
        "tags": ("rhetoric", "burke", "identification", "common-ground"),
    },
    {
        "rule_id": "RHET-007",
        "tradition": CLASSICAL_AND_ANGLO_RHETORIC,
        "arena": "rhetoric_persuasion",
        "author": "Jay Heinrichs",
        "source_work": "Thank You for Arguing",
        "title": "Future-Tense Deliberative Pivot From Blame to Choice",
        "title_uk": "Переведення спору з минулої провини в майбутній вибір",
        "principle": (
            "Forensic blame locks parties into ego defense; shifting tense to "
            "the future ('what decision leaves us safest tomorrow?') restores "
            "constructive deliberation."
        ),
        "tactical_move": (
            "Acknowledge past variance once for telemetry, then pivot debate "
            "explicitly to forward action options and trade-offs."
        ),
        "counter_move": (
            "Refuse premature future-pivots when unresolved accountability or "
            "broken invariants will immediately repeat."
        ),
        "wire_invariant": (
            "Tag deliberation genus as DELIBERATIVE (future choice) vs FORENSIC "
            "(past liability) to prevent genus mixing."
        ),
        "severity": "medium",
        "tags": ("rhetoric", "heinrichs", "deliberative", "future-tense"),
    },
    {
        "rule_id": "RHET-008",
        "tradition": CLASSICAL_AND_ANGLO_RHETORIC,
        "arena": "rhetoric_persuasion",
        "author": "Chris Anderson",
        "source_work": "TED Talks: The Official TED Guide to Public Speaking",
        "title": "Single Throughline Governing Every Claim & Example",
        "title_uk": "Єдина наскрізна лінія (throughline), що тримає всі приклади",
        "principle": (
            "A persuasive presentation connects every data point and story to "
            "one governing idea (the throughline); disconnected brilliance "
            "fragments attention."
        ),
        "tactical_move": (
            "Prune digressive anecdotes and force every exhibit to declare how "
            "it advances the central throughline."
        ),
        "counter_move": (
            "Expose when an engaging narrative has no logical bridge back to "
            "the speaker's actual policy recommendation."
        ),
        "wire_invariant": (
            "Require every supporting section to reference root throughline_id."
        ),
        "severity": "medium",
        "tags": ("rhetoric", "anderson", "throughline", "coherence"),
    },
    {
        "rule_id": "RHET-009",
        "tradition": CLASSICAL_AND_ANGLO_RHETORIC,
        "arena": "rhetoric_persuasion",
        "author": "Max Atkinson",
        "source_work": "Our Masters' Voices",
        "title": "Contrastive Pairs & Tricolon for Clear Decision Framing",
        "title_uk": "Контрастні пари та триколон для чіткого окреслення вибору",
        "principle": (
            "Contrastive pairs ('not X, but Y') and three-part lists (tricolon) "
            "crystallize binary stakes and alternatives cleanly for listeners."
        ),
        "tactical_move": (
            "Synthesize your final decision boundary as a sharp contrastive "
            "pair plus three concrete proof pillars."
        ),
        "counter_move": (
            "Test every punchy contrastive pair for false-dichotomy exclusion of "
            "a viable third hybrid path."
        ),
        "wire_invariant": (
            "Check contrastive option framing preserves exhaustive coverage of "
            "viable alternatives."
        ),
        "severity": "low",
        "tags": ("rhetoric", "atkinson", "tricolon", "contrastive-pair"),
    },
    {
        "rule_id": "RHET-010",
        "tradition": CLASSICAL_AND_ANGLO_RHETORIC,
        "arena": "rhetoric_persuasion",
        "author": "Mark Forsyth",
        "source_work": "The Elements of Eloquence",
        "title": "Structural Figures as Logical Compression (Chiasmus)",
        "title_uk": "Риторичні фігури як засіб логічної компресії (хіазм та антитеза)",
        "principle": (
            "Classical figures such as chiasmus and antithesis are not mere "
            "ornament; they compress asymmetric reversals and trade-offs into "
            "auditable symmetries."
        ),
        "tactical_move": (
            "Use reversible structural inversion only when the inverted clause "
            "exposes a true causal or normative asymmetry."
        ),
        "counter_move": (
            "Deflate empty chiasmus wordplay by testing whether the reversed "
            "clause actually expresses a coherent empirical proposition."
        ),
        "wire_invariant": (
            "Verify aphoristic summaries retain verifiable propositional content "
            "when paraphrased plainly."
        ),
        "severity": "low",
        "tags": ("rhetoric", "forsyth", "chiasmus", "compression"),
    },
    {
        "rule_id": "RHET-011",
        "tradition": CLASSICAL_AND_ANGLO_RHETORIC,
        "arena": "rhetoric_persuasion",
        "author": "Ward Farnsworth",
        "source_work": "Farnsworth's Classical English Rhetoric",
        "title": "Isocolon Symmetry for Fair Comparative Weighing",
        "title_uk": "Ізоколон і симетрія конструкцій для чесного порівняння",
        "principle": (
            "Parallel grammatical structure (isocolon) forces competing options "
            "to be evaluated on identical dimensions rather than asymmetric "
            "framing bias."
        ),
        "tactical_move": (
            "Present Option A and Option B in identical grammatical slots—cost, "
            "latency, failure mode, reversibility."
        ),
        "counter_move": (
            "Spot asymmetric framing when an opponent lists benefits for Option A "
            "and only failure scenarios for Option B."
        ),
        "wire_invariant": (
            "Enforce identical evaluation criteria schema across all competing "
            "options in comparison tables."
        ),
        "severity": "medium",
        "tags": ("rhetoric", "farnsworth", "isocolon", "symmetry"),
    },
    {
        "rule_id": "RHET-012",
        "tradition": CLASSICAL_AND_ANGLO_RHETORIC,
        "arena": "rhetoric_persuasion",
        "author": "Philip Collins",
        "source_work": "The Art of Speeches and Presentations",
        "title": "Concrete Operational Language Over Bureaucratic Abstraction",
        "title_uk": "Конкретна мова дії замість бюрократичних номіналізацій",
        "principle": (
            "Nominalizations and passive abstractions ('optimization of resource "
            "utilization') obscure agency, cost, and accountability; concrete "
            "verbs and nouns expose real trade-offs."
        ),
        "tactical_move": (
            "Translate vague abstractions into who does what, at what cost, and "
            "under which failure condition."
        ),
        "counter_move": (
            "Reject policy proposals whose key commitments rely on unowned "
            "passive nominalizations."
        ),
        "wire_invariant": (
            "Require explicit actor, action_verb, and measurable_object in "
            "every actionable commitment."
        ),
        "severity": "medium",
        "tags": ("rhetoric", "collins", "clarity", "anti-jargon"),
    },
    {
        "rule_id": "RHET-013",
        "tradition": CLASSICAL_AND_ANGLO_RHETORIC,
        "arena": "rhetoric_persuasion",
        "author": "Simon Lancaster",
        "source_work": "Speechwriting",
        "title": "Tri-Register Alignment (Instinct, Emotion, Logic)",
        "title_uk": "Узгодження трьох регістрів: інстинкту, емоції та логіки",
        "principle": (
            "Decision-makers process stakes first through risk/survival instinct, "
            "then shared values, and finally analytical proof; alignment across "
            "all three prevents rejection."
        ),
        "tactical_move": (
            "Surface existential failure stakes cleanly up front, align on "
            "mission values, then deliver crisp quantitative proof."
        ),
        "counter_move": (
            "Audit fear-based framing to verify that instinctual risk claims "
            "match calibrated probabilities in the logic layer."
        ),
        "wire_invariant": (
            "Verify risk framing aligns quantitatively with documented failure "
            "probabilities."
        ),
        "severity": "low",
        "tags": ("rhetoric", "lancaster", "registers", "framing"),
    },
    {
        "rule_id": "RHET-014",
        "tradition": CLASSICAL_AND_ANGLO_RHETORIC,
        "arena": "rhetoric_persuasion",
        "author": "Peggy Noonan",
        "source_work": "Simply Speaking",
        "title": "Plainspoken Moral Clarity & Spoken-Ear Cadence",
        "title_uk": "Ясна природна мова та перевірка звучання аргументу",
        "principle": (
            "Truthful arguments survive reading aloud without stiff artifice; "
            "tangled syntax often signals an author hiding uncertainty or "
            "compromise."
        ),
        "tactical_move": (
            "Read high-stakes conclusions aloud and replace convoluted clauses "
            "with short, direct declarative sentences."
        ),
        "counter_move": (
            "Verify that plainspoken simplicity does not erase essential "
            "technical boundary conditions."
        ),
        "wire_invariant": (
            "Keep terminal executive summaries concise and free of nested "
            "multi-clause ambiguity."
        ),
        "severity": "low",
        "tags": ("rhetoric", "noonan", "cadence", "plain-english"),
    },
    {
        "rule_id": "RHET-015",
        "tradition": CLASSICAL_AND_ANGLO_RHETORIC,
        "arena": "rhetoric_persuasion",
        "author": "Любов Мацько & Оксана Мацько",
        "source_work": "Риторика",
        "title": "Unity of Linguistic Culture, Ethics, and Evidentiary Accuracy",
        "title_uk": "Єдність мовленнєвої культури, етикету та доказової точності",
        "principle": (
            "Ukrainian rhetorical canon binds normatively clean language, "
            "respectful dialogic etiquette, and strict factual precision as "
            "inseparable conditions of persuasive authority."
        ),
        "tactical_move": (
            "Maintain normative lexical precision and respectful address even "
            "under intense polemical pressure."
        ),
        "counter_move": (
            "Correct terminological calques or manipulative distortions calmly "
            "without turning linguistic pedantry into ad hominem."
        ),
        "wire_invariant": (
            "Enforce terminological consistency and polite register across "
            "bilingual/Ukrainian deliberation artifacts."
        ),
        "severity": "medium",
        "tags": ("rhetoric", "matsko", "ukrainian-canon", "speech-culture"),
    },
    {
        "rule_id": "RHET-016",
        "tradition": CLASSICAL_AND_ANGLO_RHETORIC,
        "arena": "rhetoric_persuasion",
        "author": "Любов Мацько & Оксана Мацько",
        "source_work": "Риторика",
        "title": "Audience-Calibrated Rhetorical Composition",
        "title_uk": "Композиційне пристосування аргументації до аудиторії",
        "principle": (
            "Effective arrangement adapts proof density, terminology, and "
            "illustrative register to the audience's epistemic background "
            "without sacrificing factual rigor."
        ),
        "tactical_move": (
            "Bridge specialist metrics to lay consequences via accurate "
            "operational analogies while keeping exact numbers available."
        ),
        "counter_move": (
            "Reject oversimplifications that distort technical thresholds "
            "while ostensibly translating for non-specialists."
        ),
        "wire_invariant": (
            "Pair accessible executive summaries with lossless links to primary "
            "technical specifications."
        ),
        "severity": "medium",
        "tags": ("rhetoric", "matsko", "ukrainian-canon", "audience-calibration"),
    },
    {
        "rule_id": "RHET-017",
        "tradition": CLASSICAL_AND_ANGLO_RHETORIC,
        "arena": "rhetoric_persuasion",
        "author": "Юрій Єлісовенко",
        "source_work": "Сучасне ораторське мистецтво",
        "title": "Culture of Polemical Dialogism & Intonational Restraint",
        "title_uk": "Культура полемічної діалогічності та виваженість тону",
        "principle": (
            "Constructive polemics treats the opponent as a cognitive partner "
            "in truth-seeking, maintaining measured cadence and responsive "
            "engagement with counter-theses."
        ),
        "tactical_move": (
            "Acknowledge valid elements of the interlocutor's framing before "
            "delineating exact points of principled disagreement."
        ),
        "counter_move": (
            "Detect monologue-style evasion when a speaker delivers prepared "
            "talking points unresponsive to preceding arguments."
        ),
        "wire_invariant": (
            "Verify every rebuttal turn cites and addresses >= 1 claim from the "
            "immediately preceding opponent turn."
        ),
        "severity": "medium",
        "tags": ("rhetoric", "yelisovenko", "ukrainian-canon", "dialogism"),
    },
    # =========================================================================
    # 5. ACADEMIC_AND_SCIENTIFIC_DISPUTE (12 rules: ACAD-001 .. ACAD-012)
    # =========================================================================
    {
        "rule_id": "ACAD-001",
        "tradition": ACADEMIC_AND_SCIENTIFIC_DISPUTE,
        "arena": "scientific_review",
        "author": "Karl Popper",
        "source_work": "The Logic of Scientific Discovery",
        "title": "Mandatory Falsifiability & Risky Prediction Gate",
        "title_uk": "Критерій фальсифікованості та ризикованого передбачення",
        "principle": (
            "An empirical claim earns scientific standing only if it specifies "
            "observable outcomes that would definitively refute it; claims "
            "compatible with every outcome explain nothing."
        ),
        "tactical_move": (
            "Ask 'what conceivable measurement would prove your hypothesis "
            "wrong?' and reject unfalsifiable explanations."
        ),
        "counter_move": (
            "State explicit falsification thresholds and risky predictions "
            "before inspecting test results."
        ),
        "wire_invariant": (
            "Reject empirical claims lacking a non-empty falsification_criterion "
            "predicate."
        ),
        "severity": "critical",
        "tags": ("science", "popper", "falsifiability", "unfalsifiable"),
    },
    {
        "rule_id": "ACAD-002",
        "tradition": ACADEMIC_AND_SCIENTIFIC_DISPUTE,
        "arena": "scientific_review",
        "author": "Karl Popper",
        "source_work": "Conjectures and Refutations",
        "title": "Ban Post-Hoc Immunizing Stratagems",
        "title_uk": "Заборона постфактумних імунізувальних викрутів",
        "principle": (
            "Rescuing a refuted theory by continually reinterpreting definitions "
            "or inventing untestable auxiliary excuses after failure destroys "
            "empirical content."
        ),
        "tactical_move": (
            "Flag post-failure excuse additions ('it failed only because the "
            "test lacked invisible quality Z') as immunizing stratagems."
        ),
        "counter_move": (
            "Any auxiliary hypothesis added after a refutation must generate "
            "new independently testable predictions."
        ),
        "wire_invariant": (
            "Require any post-failure theory revision to introduce >= 1 new "
            "falsifiable prediction absent from prior version."
        ),
        "severity": "high",
        "tags": ("science", "popper", "immunizing-stratagem", "moving-goalposts"),
    },
    {
        "rule_id": "ACAD-003",
        "tradition": ACADEMIC_AND_SCIENTIFIC_DISPUTE,
        "arena": "scientific_review",
        "author": "Imre Lakatos",
        "source_work": "The Methodology of Scientific Research Programmes",
        "title": "Hard Core vs. Protective Belt & Progressive Problemshift",
        "title_uk": "Тверде ядро, захисний пояс і прогресивний проблемний зсув",
        "principle": (
            "A research programme modifies its auxiliary protective belt rather "
            "than its hard core upon anomalies, but stays progressive only if "
            "modifications predict novel corroborated facts."
        ),
        "tactical_move": (
            "Distinguish productive belt refinement from core collapse by "
            "asking whether the revision predicted any novel empirical success."
        ),
        "counter_move": (
            "Separate non-negotiable architectural invariants (hard core) from "
            "tunable heuristics (protective belt) explicitly."
        ),
        "wire_invariant": (
            "Tag theory edits as CORE_CHANGE vs BELT_PATCH and verify novel "
            "corroborated prediction count."
        ),
        "severity": "high",
        "tags": ("science", "lakatos", "research-programme", "problemshift"),
    },
    {
        "rule_id": "ACAD-004",
        "tradition": ACADEMIC_AND_SCIENTIFIC_DISPUTE,
        "arena": "scientific_review",
        "author": "Imre Lakatos",
        "source_work": "The Methodology of Scientific Research Programmes",
        "title": "Retire Degenerating Programmes With Ad-Hoc Epicycles",
        "title_uk": "Відхилення дегенеративних програм із нагромадженням ad-hoc латок",
        "principle": (
            "When a framework lags behind anomalies and accumulates special-case "
            "exceptions solely to explain away past failures without novel "
            "predictions, it is degenerating."
        ),
        "tactical_move": (
            "Count ad-hoc special cases added since launch vs. independent "
            "novel wins to justify migrating to a simpler rival paradigm."
        ),
        "counter_move": (
            "Demonstrate parsimonious unifying power across out-of-sample "
            "benchmarks before defending an incumbent paradigm."
        ),
        "wire_invariant": (
            "Flag models where ad_hoc_exception_count grows faster than "
            "out_of_sample_verified_gains."
        ),
        "severity": "high",
        "tags": ("science", "lakatos", "degenerating-programme", "ad-hoc"),
    },
    {
        "rule_id": "ACAD-005",
        "tradition": ACADEMIC_AND_SCIENTIFIC_DISPUTE,
        "arena": "scientific_review",
        "author": "Anatol Rapoport",
        "source_work": "Fights, Games, and Debates",
        "title": "Rapoport's 4-Step Steelmanning Before Critique",
        "title_uk": "Чотири кроки стілмену Рапопорта перед будь-якою критикою",
        "principle": (
            "Before criticizing: (1) restate the target view vividly and fairly, "
            "(2) list all points of agreement, (3) mention anything learned from "
            "it, and (4) only then offer rebuttal."
        ),
        "tactical_move": (
            "Enforce Rapoport's 4-step preamble on hostile critiques to "
            "eliminate strawmanning and surface real points of collision."
        ),
        "counter_move": (
            "Draft the steelman summary stronger than the proponent stated it, "
            "then pinpoint the exact structural divergence."
        ),
        "wire_invariant": (
            "Require rebuttal payload to include steelman_restatement and "
            "agreed_points[] before critique_points[]."
        ),
        "severity": "critical",
        "tags": ("science", "rapoport", "steelman", "strawman"),
    },
    {
        "rule_id": "ACAD-006",
        "tradition": ACADEMIC_AND_SCIENTIFIC_DISPUTE,
        "arena": "scientific_review",
        "author": "Anatol Rapoport",
        "source_work": "Fights, Games, and Debates",
        "title": "Opponent Confirmation Gate on Restated Thesis",
        "title_uk": "Підтвердження опонентом точності переформульованої позиції",
        "principle": (
            "Your restatement of an opponent's position is only valid once the "
            "opponent affirms 'Yes, thanks, I wish I had put it that well' or "
            "supplies the exact correction."
        ),
        "tactical_move": (
            "Reject a critic's rebuttal immediately if their steelman step "
            "failed your confirmation check."
        ),
        "counter_move": (
            "Iterate on the restatement until opponent_confirmed == True "
            "before advancing to substantive refutation."
        ),
        "wire_invariant": (
            "Gate substantive rebuttal scoring on steelman_acknowledged == True "
            "from the target agent."
        ),
        "severity": "high",
        "tags": ("science", "rapoport", "steelman", "confirmation"),
    },
    {
        "rule_id": "ACAD-007",
        "tradition": ACADEMIC_AND_SCIENTIFIC_DISPUTE,
        "arena": "scientific_review",
        "author": "Daniel Kahneman",
        "source_work": "Adversarial Collaboration Protocol",
        "title": "Jointly Agreed Disconfirming Experiment Design",
        "title_uk": "Спільно узгоджений критичний експеримент",
        "principle": (
            "Disputing scholars replace endless literature wars by co-designing "
            "one empirical test whose outcome both sides agree in advance will "
            "count against one hypothesis."
        ),
        "tactical_move": (
            "Propose a joint adversarial test protocol whenever theoretical "
            "arguments hit an empirical stalemate."
        ),
        "counter_move": (
            "Verify that the proposed experiment actually distinguishes the two "
            "theories rather than measuring an overlapping region."
        ),
        "wire_invariant": (
            "Require both factions to sign off on test_fixture_spec and "
            "decision_matrix prior to execution."
        ),
        "severity": "high",
        "tags": ("science", "kahneman", "adversarial-collaboration", "experiment"),
    },
    {
        "rule_id": "ACAD-008",
        "tradition": ACADEMIC_AND_SCIENTIFIC_DISPUTE,
        "arena": "scientific_review",
        "author": "Daniel Kahneman",
        "source_work": "Adversarial Collaboration Protocol",
        "title": "Neutral Arbiter & Shared Primary Data Custody",
        "title_uk": "Нейтральний арбітр і спільний доступ до первинних даних",
        "principle": (
            "Adversarial collaborators appoint a disinterested third-party "
            "arbiter and share identical raw data pipelines so neither camp can "
            "massage exclusions quietly."
        ),
        "tactical_move": (
            "Insist on blinded raw-data execution by the arbiter when parties "
            "distrust each other's preprocessing."
        ),
        "counter_move": (
            "Publish deterministic data-cleaning scripts and seed hashes before "
            "unblinding experimental arms."
        ),
        "wire_invariant": (
            "Require neutral_arbiter_id and shared immutable dataset_digest "
            "for adversarial validation runs."
        ),
        "severity": "high",
        "tags": ("science", "kahneman", "arbiter", "reproducibility"),
    },
    {
        "rule_id": "ACAD-009",
        "tradition": ACADEMIC_AND_SCIENTIFIC_DISPUTE,
        "arena": "scientific_review",
        "author": "Brian Nosek et al. (Center for Open Science)",
        "source_work": "Preregistration Revolution & Registered Reports",
        "title": "Pre-Registered Primary Metrics & Stopping Rules",
        "title_uk": "Попередня реєстрація первинних метрик і правил зупинки",
        "principle": (
            "Primary success metrics, exclusion criteria, sample sizes, and "
            "stopping rules must be timestamp-locked before observing test "
            "outcomes."
        ),
        "tactical_move": (
            "Demote unregistered post-hoc metrics to exploratory status only; "
            "deny confirmatory claim status."
        ),
        "counter_move": (
            "Commit preregistration_hash prior to running benchmark suites or "
            "A/B experiments."
        ),
        "wire_invariant": (
            "Verify commit_ts(preregistered_metrics) < exec_ts(evaluation_run)."
        ),
        "severity": "critical",
        "tags": ("science", "preregistration", "metrics", "methodology"),
    },
    {
        "rule_id": "ACAD-010",
        "tradition": ACADEMIC_AND_SCIENTIFIC_DISPUTE,
        "arena": "scientific_review",
        "author": "Brian Nosek et al. (Center for Open Science)",
        "source_work": "Preregistration Revolution & Registered Reports",
        "title": "Ban HARKing & Post-Hoc Cherry-Picking",
        "title_uk": "Заборона HARKing і вибіркового добору метрик постфактум",
        "principle": (
            "Hypothesizing After the Results Are Known (HARKing) and "
            "cherry-picking favorable slices turn noise into false certainty."
        ),
        "tactical_move": (
            "Audit whether claimed 'primary findings' match the original "
            "hypothesis and demand multiple-testing corrections."
        ),
        "counter_move": (
            "Label any post-hoc pattern explicitly as EXPLORATORY_HYPOTHESIS "
            "awaiting an independent holdout run."
        ),
        "wire_invariant": (
            "Flag unreported metric switching or slice cherry-picking as "
            "HARKING_VIOLATION."
        ),
        "severity": "critical",
        "tags": ("science", "harking", "cherry-picking", "p-hacking"),
    },
    {
        "rule_id": "ACAD-011",
        "tradition": ACADEMIC_AND_SCIENTIFIC_DISPUTE,
        "arena": "scientific_review",
        "author": "Empirical Systems & ML Evaluation Canon",
        "source_work": "Controlled Ablation & Baseline Evaluation Standards",
        "title": "Mandatory Simple Baseline & Single-Variable Ablation",
        "title_uk": "Обов’язковий простий бейзлайн і однозмінна абляція",
        "principle": (
            "Complex multi-component mechanisms cannot claim superiority until "
            "benchmarked against a strong simple baseline with each component "
            "individually ablated."
        ),
        "tactical_move": (
            "Ask 'what happens if we remove component X and keep only the "
            "simple heuristic?' to expose decorative complexity."
        ),
        "counter_move": (
            "Report full ablation deltas (+/- each module) alongside a tuned "
            "deterministic baseline."
        ),
        "wire_invariant": (
            "Require baseline_score and per_component_ablation_table before "
            "approving architectural complexity."
        ),
        "severity": "critical",
        "tags": ("science", "ablation", "baseline", "parsimony"),
    },
    {
        "rule_id": "ACAD-012",
        "tradition": ACADEMIC_AND_SCIENTIFIC_DISPUTE,
        "arena": "scientific_review",
        "author": "Empirical Systems & ML Evaluation Canon",
        "source_work": "Controlled Ablation & Baseline Evaluation Standards",
        "title": "Compute Parity & Disaggregated Failure Slice Reporting",
        "title_uk": "Паритет ресурсів і дезагрегований звіт за зрізами відмов",
        "principle": (
            "Comparing systems under unequal compute/token budgets or hiding "
            "tail-slice regressions inside aggregate averages invalidates "
            "empirical claims."
        ),
        "tactical_move": (
            "Normalize comparisons by FLOPs, tokens, or wall-clock latency and "
            "inspect worst-case subgroup slices."
        ),
        "counter_move": (
            "Publish fixed-budget curves and disaggregated per-slice error rates "
            "alongside headline averages."
        ),
        "wire_invariant": (
            "Verify compute_budget_parity == True and disaggregated_slices_present "
            "in empirical benchmark claims."
        ),
        "severity": "high",
        "tags": ("science", "ablation", "compute-parity", "disaggregated-eval"),
    },
    # =========================================================================
    # 6. SOCIAL_COMMUNICATIONS_ANTI_GROUPTHINK (12 rules: SOC-001 .. SOC-012)
    # =========================================================================
    {
        "rule_id": "SOC-001",
        "tradition": SOCIAL_COMMUNICATIONS_ANTI_GROUPTHINK,
        "arena": "group_deliberation",
        "author": "H. P. Grice",
        "source_work": "Logic and Conversation",
        "title": "Gricean Maxim of Quantity (Informative Without Padding)",
        "title_uk": "Максима кількості Грайса: достатність без надлишкового шуму",
        "principle": (
            "Make your contribution as informative as required for the current "
            "deliberative step—neither withholding crucial caveats nor flooding "
            "the channel with irrelevant padding."
        ),
        "tactical_move": (
            "Call out selective omission of material downsides or token-flood "
            "padding intended to bury the weak point."
        ),
        "counter_move": (
            "Deliver the minimal sufficient evidence set plus required boundary "
            "conditions in every turn."
        ),
        "wire_invariant": (
            "Flag turns violating min_evidence_completeness or exceeding "
            "information_density floor."
        ),
        "severity": "high",
        "tags": ("social", "grice", "quantity-maxim", "gish-gallop"),
    },
    {
        "rule_id": "SOC-002",
        "tradition": SOCIAL_COMMUNICATIONS_ANTI_GROUPTHINK,
        "arena": "group_deliberation",
        "author": "H. P. Grice",
        "source_work": "Logic and Conversation",
        "title": "Gricean Maxim of Quality (No Unverified Assertion)",
        "title_uk": "Максима якості Грайса: заборона неперевірених тверджень",
        "principle": (
            "Do not assert what you believe to be false, and do not assert "
            "anything for which you lack adequate evidence; speculation must be "
            "explicitly marked as conjecture."
        ),
        "tactical_move": (
            "Demand provenance or downgrade unverified confident assertions to "
            "explicitly labeled hypotheses."
        ),
        "counter_move": (
            "Tag epistemic status ([VERIFIED], [INFERRED], [UNVERIFIED]) on "
            "every factual statement."
        ),
        "wire_invariant": (
            "Block unattributed factual assertions lacking source_pointer or "
            "CONJECTURE marker."
        ),
        "severity": "critical",
        "tags": ("social", "grice", "quality-maxim", "epistemic-hygiene"),
    },
    {
        "rule_id": "SOC-003",
        "tradition": SOCIAL_COMMUNICATIONS_ANTI_GROUPTHINK,
        "arena": "group_deliberation",
        "author": "H. P. Grice",
        "source_work": "Logic and Conversation",
        "title": "Gricean Maxim of Relation (Strict Topical Relevance)",
        "title_uk": "Максима релевантності Грайса: утримання предмету спору",
        "principle": (
            "Every utterance must advance the active deliberative question; "
            "abruptly introducing unrelated merits or grievances acts as a "
            "conversational red herring."
        ),
        "tactical_move": (
            "Ask 'how does that datum bear on the active decision node?' and "
            "park off-topic points into an async backlog."
        ),
        "counter_move": (
            "Explicitly state the bridging relevance link before introducing "
            "cross-domain context."
        ),
        "wire_invariant": (
            "Require every turn payload to link directly to an active "
            "agenda_item_id."
        ),
        "severity": "high",
        "tags": ("social", "grice", "relation-maxim", "red-herring"),
    },
    {
        "rule_id": "SOC-004",
        "tradition": SOCIAL_COMMUNICATIONS_ANTI_GROUPTHINK,
        "arena": "group_deliberation",
        "author": "H. P. Grice",
        "source_work": "Logic and Conversation",
        "title": "Gricean Maxim of Manner (Orderly & Unambiguous Expression)",
        "title_uk": "Максима способу Грайса: ясність, порядок і однозначність",
        "principle": (
            "Avoid obscurity of expression, avoid ambiguity, be brief, and be "
            "orderly so misunderstandings cannot be weaponized."
        ),
        "tactical_move": (
            "Demand a numbered step-by-step restatement whenever a speaker hides "
            "weak logic behind dense, ambiguous prose."
        ),
        "counter_move": (
            "Use numbered claims, explicit quantifiers, and consistent labels "
            "throughout deliberation."
        ),
        "wire_invariant": (
            "Check structural ordering and reject unresolved pronoun/scope "
            "ambiguities in binding commitments."
        ),
        "severity": "medium",
        "tags": ("social", "grice", "manner-maxim", "clarity"),
    },
    {
        "rule_id": "SOC-005",
        "tradition": SOCIAL_COMMUNICATIONS_ANTI_GROUPTHINK,
        "arena": "group_deliberation",
        "author": "Jürgen Habermas",
        "source_work": "The Theory of Communicative Action",
        "title": "Ideal Speech Situation: Symmetric & Coercion-Free Floor",
        "title_uk": "Ідеальна мовленнєва ситуація: симетричний голос без примусу",
        "principle": (
            "Rational consensus is legitimate only under conditions of equal "
            "opportunity to initiate claims, question assertions, and dissent "
            "without status coercion—only the 'unforced force of the better "
            "argument' governs."
        ),
        "tactical_move": (
            "Strike authority-backed intimidation ('rank overrides merit') and "
            "restore symmetric critique rights."
        ),
        "counter_move": (
            "Anonymize or status-flatten competing proposals during evaluation "
            "so hierarchy does not skew scoring."
        ),
        "wire_invariant": (
            "Weight argument validity purely by evidence_graph score, never by "
            "sender seniority/rank metadata."
        ),
        "severity": "critical",
        "tags": ("social", "habermas", "ideal-speech", "anti-coercion"),
    },
    {
        "rule_id": "SOC-006",
        "tradition": SOCIAL_COMMUNICATIONS_ANTI_GROUPTHINK,
        "arena": "group_deliberation",
        "author": "Jürgen Habermas",
        "source_work": "The Theory of Communicative Action",
        "title": "Communicative vs. Strategic Action Audit",
        "title_uk": "Розмежування комунікативної та прихованої стратегічної дії",
        "principle": (
            "Communicative action aims at mutual understanding across truth, "
            "normative rightness, and sincerity; concealed strategic action "
            "manipulates framing to force a predetermined end."
        ),
        "tactical_move": (
            "Test validity claims across all three axes (factual truth, "
            "normative legitimacy, speaker sincerity/disclosure)."
        ),
        "counter_move": (
            "Disclose incentives, constraints, and preferred exit criteria "
            "transparently upfront."
        ),
        "wire_invariant": (
            "Require explicit disclosure of goal_constraints and "
            "conflict_of_interest flags in proposal headers."
        ),
        "severity": "high",
        "tags": ("social", "habermas", "validity-claims", "transparency"),
    },
    {
        "rule_id": "SOC-007",
        "tradition": SOCIAL_COMMUNICATIONS_ANTI_GROUPTHINK,
        "arena": "group_deliberation",
        "author": "Charlan Nemeth & Serge Moscovici",
        "source_work": "Minority Influence Theory / In Defense of Troublemakers",
        "title": "Minority Dissent Shield Against Premature Convergence",
        "title_uk": "Захист послідовної меншості від передчасного консенсусу",
        "principle": (
            "Consistent, reasoned minority dissent stimulates divergent "
            "cognitive search and uncovers hidden solutions even when the "
            "minority view itself is ultimately wrong."
        ),
        "tactical_move": (
            "Protect lone dissenting voices from procedural truncation and "
            "require written answers to their best objections."
        ),
        "counter_move": (
            "Keep minority critique consistent, evidence-backed, and non-dogmatic "
            "to maximize epistemic conversion."
        ),
        "wire_invariant": (
            "Prohibit early termination while an unaddressed minority objection "
            "retains non-refuted evidence edges."
        ),
        "severity": "critical",
        "tags": ("social", "nemeth-moscovici", "minority-dissent", "groupthink"),
    },
    {
        "rule_id": "SOC-008",
        "tradition": SOCIAL_COMMUNICATIONS_ANTI_GROUPTHINK,
        "arena": "group_deliberation",
        "author": "Charlan Nemeth",
        "source_work": "In Defense of Troublemakers",
        "title": "Authentic Dissent Superior to Role-Played Contrarianism",
        "title_uk": "Автентична незгода глибша за формально призначене заперечення",
        "principle": (
            "Authentic dissenters widen perspective search far more effectively "
            "than assigned token critics; organizations must recruit genuine "
            "competing viewpoints."
        ),
        "tactical_move": (
            "Pair genuine domain skeptics or adversarial models with distinct "
            "priors rather than relying on one agent role-playing doubt."
        ),
        "counter_move": (
            "When acting as critic, ground objections in real failure scenarios "
            "rather than theatrical contrarian checklists."
        ),
        "wire_invariant": (
            "Ensure adversarial critique shards use distinct priors/prompts "
            "or independent model evaluations."
        ),
        "severity": "medium",
        "tags": ("social", "nemeth", "authentic-dissent", "anti-sycophancy"),
    },
    {
        "rule_id": "SOC-009",
        "tradition": SOCIAL_COMMUNICATIONS_ANTI_GROUPTHINK,
        "arena": "group_deliberation",
        "author": "Cass Sunstein",
        "source_work": "Wiser: Getting Beyond Groupthink to Make Groups Smarter",
        "title": "Blind Pre-Commit Before Open Deliberation",
        "title_uk": "Сліпа попередня фіксація позицій до початку обговорення",
        "principle": (
            "Having participants record independent estimates and votes before "
            "seeing peers' opinions prevents informational cascades and "
            "anchoring toward the loudest first speaker."
        ),
        "tactical_move": (
            "Mandate sealed independent position briefs before revealing "
            "anyone's draft or leader preference."
        ),
        "counter_move": (
            "Publish all pre-commit hashes before Round 1 synthesis so position "
            "shifts can be audited for genuine evidence vs. conformity."
        ),
        "wire_invariant": (
            "Seal Round-0 agent positions (blind_precommit) prior to cross-agent "
            "broadcast."
        ),
        "severity": "critical",
        "tags": ("social", "sunstein", "blind-precommit", "anti-cascade"),
    },
    {
        "rule_id": "SOC-010",
        "tradition": SOCIAL_COMMUNICATIONS_ANTI_GROUPTHINK,
        "arena": "group_deliberation",
        "author": "Cass Sunstein",
        "source_work": "Wiser: Getting Beyond Groupthink to Make Groups Smarter",
        "title": "Surface Unshared Private Knowledge Before Consensus",
        "title_uk": "Розкриття унікальних неспільних знань перед консенсусом",
        "principle": (
            "Groups suffer hidden-profile bias by over-discussing facts "
            "everyone already knows while ignoring unique critical data held by "
            "only one member."
        ),
        "tactical_move": (
            "Ask each participant specifically what unique risk or datum they "
            "hold that has not yet been mentioned by the room."
        ),
        "counter_move": (
            "Suppress redundant restatement of consensus facts and prioritize "
            "novel, unshared evidence nodes."
        ),
        "wire_invariant": (
            "Prompt and log unique_unshared_facts[] per participant before "
            "aggregating final consensus."
        ),
        "severity": "high",
        "tags": ("social", "sunstein", "hidden-profile", "information-pooling"),
    },
    {
        "rule_id": "SOC-011",
        "tradition": SOCIAL_COMMUNICATIONS_ANTI_GROUPTHINK,
        "arena": "group_deliberation",
        "author": "Irving Janis",
        "source_work": "Victims of Groupthink",
        "title": "Leader Silence & Institutional Devil's Advocate",
        "title_uk": "Мовчання лідера на старті й інституційний адвокат диявола",
        "principle": (
            "High-cohesion teams fall into self-censorship and illusion of "
            "unanimity when leaders state preferences early; leaders must "
            "withhold judgment while structured devil's advocacy runs."
        ),
        "tactical_move": (
            "Require the decision owner to speak last and assign explicit "
            "structural red-team accountability."
        ),
        "counter_move": (
            "Document a formal second-chance review before locking irreversible "
            "high-consensus commitments."
        ),
        "wire_invariant": (
            "Withhold orchestrator/chair preference signal until all worker "
            "critiques are committed."
        ),
        "severity": "critical",
        "tags": ("social", "janis", "groupthink", "devils-advocate"),
    },
    {
        "rule_id": "SOC-012",
        "tradition": SOCIAL_COMMUNICATIONS_ANTI_GROUPTHINK,
        "arena": "group_deliberation",
        "author": "Amy Edmondson",
        "source_work": "The Fearless Organization",
        "title": "Psychological Safety With High Epistemic Standards",
        "title_uk": "Психологічна безпека незгоди за високих епістемічних стандартів",
        "principle": (
            "True psychological safety is not cozy niceness—it pairs high "
            "permission to raise half-formed alarms and dissenting doubts with "
            "uncompromising rigor in testing claims."
        ),
        "tactical_move": (
            "Reward early escalation of anomalies and near-misses while keeping "
            "technical review thresholds strict."
        ),
        "counter_move": (
            "Reject weaponizing 'safety' to shield weak evidence from rigorous "
            "verification, and never punish honest falsified warnings."
        ),
        "wire_invariant": (
            "Zero-penalize raised_anomaly_flags even if later resolved benign, "
            "while enforcing strict proof gates on merge."
        ),
        "severity": "high",
        "tags": ("social", "edmondson", "psychological-safety", "candor"),
    },
    # =========================================================================
    # 7. MODERN_SUBAGENT_PROTOCOLS (13 rules: PROTO-001 .. PROTO-013)
    # =========================================================================
    {
        "rule_id": "PROTO-001",
        "tradition": MODERN_SUBAGENT_PROTOCOLS,
        "arena": "subagent_protocol",
        "author": "A2A / ACP Inter-Agent Protocol Spec",
        "source_work": "Agent-to-Agent (A2A) & Agent Communication Protocol (ACP)",
        "title": "Agent Cards & Role-Scoped Authority Verification",
        "title_uk": "Картка агента A2A/ACP і перевірка рольових повноважень",
        "principle": (
            "Every participating subagent declares a typed Agent Card with "
            "capabilities, disjoint write scope, and verifier/writer boundary "
            "before entering a deliberation wave."
        ),
        "tactical_move": (
            "Verify sender Agent Card scope before accepting claims or diffs "
            "so read-only verifiers never mutate artifacts."
        ),
        "counter_move": (
            "Reject cross-scope assertions or unadvertised tool invocations as "
            "protocol boundary violations."
        ),
        "wire_invariant": (
            "Validate sender_card.scope_intersection(target_paths) == "
            "DISJOINT_OR_AUTHORIZED on every turn."
        ),
        "severity": "critical",
        "tags": ("protocol", "a2a", "acp", "agent-card"),
    },
    {
        "rule_id": "PROTO-002",
        "tradition": MODERN_SUBAGENT_PROTOCOLS,
        "arena": "subagent_protocol",
        "author": "A2A / ACP Inter-Agent Protocol Spec",
        "source_work": "Agent-to-Agent (A2A) & Agent Communication Protocol (ACP)",
        "title": "Artifact-Pointer Passing Over Raw Payload Echoing",
        "title_uk": "Передача вказівників на артефакти замість дублювання тексту",
        "principle": (
            "Deliberation messages pass immutable artifact URIs, line ranges, "
            "and digests rather than copying raw logs or full files across "
            "agent context windows."
        ),
        "tactical_move": (
            "Cite exact (uri, sha256_prefix, line_range) pointers so critics "
            "inspect primary sources directly."
        ),
        "counter_move": (
            "Reject bloated inline file dumps and require compact verifiable "
            "pointers instead."
        ),
        "wire_invariant": (
            "Enforce payload_bytes <= wire_cap and require artifact_pointer "
            "objects for evidence > 512 bytes."
        ),
        "severity": "high",
        "tags": ("protocol", "a2a", "artifact-pointers", "context-budget"),
    },
    {
        "rule_id": "PROTO-003",
        "tradition": MODERN_SUBAGENT_PROTOCOLS,
        "arena": "subagent_protocol",
        "author": "Sparse Multi-Agent Debate (MAD) Protocol",
        "source_work": "Sparse Communication Topologies for Multi-Agent Debate",
        "title": "Sparse-MAD Directed Critique Topology",
        "title_uk": "Розріджений орієнтований граф дебатів Sparse-MAD",
        "principle": (
            "Routing critiques along a sparse directed graph (k-regular or "
            "expander topology) preserves diversity and prevents quadratic "
            "token explosion and premature herding."
        ),
        "tactical_move": (
            "Assign each agent 1-2 explicit upstream peers to critique rather "
            "than broadcasting every draft to all N agents."
        ),
        "counter_move": (
            "Rotate directed critique edges across rounds so isolated blind "
            "spots still receive adversarial inspection."
        ),
        "wire_invariant": (
            "Maintain out_degree(agent) <= max_fanout (typically 2) across "
            "sparse directed critique graph."
        ),
        "severity": "high",
        "tags": ("protocol", "sparse-mad", "graph-topology", "token-efficiency"),
    },
    {
        "rule_id": "PROTO-004",
        "tradition": MODERN_SUBAGENT_PROTOCOLS,
        "arena": "subagent_protocol",
        "author": "Sparse Multi-Agent Debate (MAD) Protocol",
        "source_work": "Sparse Communication Topologies for Multi-Agent Debate",
        "title": "Anti-Sycophancy Independence Across Parallel Shards",
        "title_uk": "Антипідлаштування та незалежність паралельних гілок",
        "principle": (
            "Subagents must never flip positions merely because another agent "
            "sounded confident; position updates require citing a specific "
            "newly introduced falsifier or proof."
        ),
        "tactical_move": (
            "Audit every position flip for a concrete delta_evidence_id; reject "
            "cosmetic consensus convergence."
        ),
        "counter_move": (
            "When persuaded, explicitly quote the decisive counter-evidence "
            "that overturned your prior belief."
        ),
        "wire_invariant": (
            "Reject position_delta != 0 unless accompanied by non-empty "
            "persuasive_evidence_ref."
        ),
        "severity": "critical",
        "tags": ("protocol", "sparse-mad", "anti-sycophancy", "independence"),
    },
    {
        "rule_id": "PROTO-005",
        "tradition": MODERN_SUBAGENT_PROTOCOLS,
        "arena": "subagent_protocol",
        "author": "Phan Minh Dung",
        "source_work": (
            "On the Acceptability of Arguments and Its Fundamental Role in "
            "Nonmonotonic Reasoning"
        ),
        "title": "Dung AAF Grounded Extension Computation",
        "title_uk": "Обґрунтована семантика абстрактного графа Дунга (AAF)",
        "principle": (
            "Under Dung's Abstract Argumentation Framework, only unattacked "
            "arguments—and those recursively defended against every attacker by "
            "accepted arguments—enter the unique minimal grounded extension."
        ),
        "tactical_move": (
            "Attack the sole defender of an opponent's claim to eject both "
            "nodes from the grounded extension."
        ),
        "counter_move": (
            "Construct an unattacked counter-attack against every valid "
            "attacker targeting your core claim."
        ),
        "wire_invariant": (
            "Compute least fixed point F^k(empty) of characteristic function "
            "for deterministic grounded_extension."
        ),
        "severity": "critical",
        "tags": ("protocol", "dung-aaf", "grounded-semantics", "formal-logic"),
    },
    {
        "rule_id": "PROTO-006",
        "tradition": MODERN_SUBAGENT_PROTOCOLS,
        "arena": "subagent_protocol",
        "author": "Phan Minh Dung",
        "source_work": (
            "On the Acceptability of Arguments and Its Fundamental Role in "
            "Nonmonotonic Reasoning"
        ),
        "title": "Preferred Semantics & Odd-Cycle Deadlock Resolution",
        "title_uk": "Переважна семантика та розв’язання циклів нападу в AAF",
        "principle": (
            "Mutual attack pairs (A <-> B) yield multiple maximal admissible "
            "(preferred) extensions, while ungrounded odd cycles leave nodes "
            "undecided unless broken by external evidence."
        ),
        "tactical_move": (
            "Detect symmetric attack cycles early and inject an unattacked "
            "empirical witness to collapse the cycle."
        ),
        "counter_move": (
            "Do not treat an undefeated mutual-attack stalemate as grounded "
            "victory for either side."
        ),
        "wire_invariant": (
            "Label mutual-attack components UNDECIDED under grounded semantics "
            "and route to empirical tie-breaker."
        ),
        "severity": "high",
        "tags": ("protocol", "dung-aaf", "preferred-semantics", "cycle-stalemate"),
    },
    {
        "rule_id": "PROTO-007",
        "tradition": MODERN_SUBAGENT_PROTOCOLS,
        "arena": "subagent_protocol",
        "author": "Geoffrey Irving, Paul Christiano & Dario Amodei",
        "source_work": "AI Safety via Debate",
        "title": "Binary-Search Claim Bisection & O(log N) Leaf-Pinning",
        "title_uk": "Двійковий пошук розбіжності та фіксація листа за O(log N)",
        "principle": (
            "Instead of adjudicating an N-step trajectory all at once, debaters "
            "bisect the execution trace recursively to pinpoint the first "
            "divergent atomic step in O(log N) turns."
        ),
        "tactical_move": (
            "Force an opponent claiming 'overall failure' to bisect the trace "
            "to the earliest failing state transition."
        ),
        "counter_move": (
            "Supply intermediate checkpoints with deterministic hashes so "
            "bisection terminates cleanly on a single step."
        ),
        "wire_invariant": (
            "Locate disputed_step_idx via binary search over checkpoint_hashes "
            "in <= ceil(log2(N)) + 1 turns."
        ),
        "severity": "critical",
        "tags": ("protocol", "irving-debate", "leaf-pinning", "bisection"),
    },
    {
        "rule_id": "PROTO-008",
        "tradition": MODERN_SUBAGENT_PROTOCOLS,
        "arena": "subagent_protocol",
        "author": "Geoffrey Irving, Paul Christiano & Dario Amodei",
        "source_work": "AI Safety via Debate",
        "title": "Bounded Arbiter Verification at Single Disputed Leaf",
        "title_uk": "Обмеження верифікації арбітра єдиним спірним листом",
        "principle": (
            "A weak or token-bounded judge verifies only the pinned atomic "
            "leaf transition rather than re-deriving the entire reasoning "
            "chain, preventing Gish-Gallop exhaustion."
        ),
        "tactical_move": (
            "Refuse to adjudicate sweeping holistic summaries until debaters "
            "pin one concrete leaf claim."
        ),
        "counter_move": (
            "Keep leaf proofs self-contained inside a single bounded context "
            "window for cheap direct verification."
        ),
        "wire_invariant": (
            "Restrict final adjudicator inspection cost to O(1) pinned leaf "
            "evidence payload."
        ),
        "severity": "high",
        "tags": ("protocol", "irving-debate", "bounded-judge", "gish-gallop"),
    },
    {
        "rule_id": "PROTO-009",
        "tradition": MODERN_SUBAGENT_PROTOCOLS,
        "arena": "subagent_protocol",
        "author": "ASD-STE100 Simplified Technical English",
        "source_work": "ASD-STE100 International Specification",
        "title": "ASD-STE100 One-Word-One-Meaning Wire Clarity",
        "title_uk": "Однозначність «одне слово — одне значення» на міжінтерфейсній шині",
        "principle": (
            "Inter-agent wire specifications prohibit synonyms for identical "
            "concepts and overloaded terms across distinct concepts, preventing "
            "cross-agent semantic drift."
        ),
        "tactical_move": (
            "Normalize synonym drift ('abort'/'cancel'/'halt') into one "
            "canonical dictionary token per protocol state."
        ),
        "counter_move": (
            "Audit shared schema enums and field descriptions against a "
            "controlled glossary before dispatching swarm waves."
        ),
        "wire_invariant": (
            "Validate wire_terms against controlled_vocabulary_map with 1:1 "
            "term-to-concept bijection."
        ),
        "severity": "high",
        "tags": ("protocol", "ste100", "wire-clarity", "equivocation"),
    },
    {
        "rule_id": "PROTO-010",
        "tradition": MODERN_SUBAGENT_PROTOCOLS,
        "arena": "subagent_protocol",
        "author": "ASD-STE100 Simplified Technical English",
        "source_work": "ASD-STE100 International Specification",
        "title": "Active-Voice Imperative & Sentence-Length Ceiling on Wire",
        "title_uk": "Активний стан і ліміт довжини речення в протоколі шини",
        "principle": (
            "Procedural instructions and rulings on the agent wire use active "
            "voice, explicit actor-action syntax, and <= 20 words per sentence "
            "to minimize parsing ambiguity."
        ),
        "tactical_move": (
            "Rewrite multi-clause passive rulings into atomic active directives "
            "with explicit agent responsibility."
        ),
        "counter_move": (
            "Flag ambiguous passive agent rulings ('must be verified') that "
            "omit which agent role executes the check."
        ),
        "wire_invariant": (
            "Check directive sentences obey active_voice == True and "
            "word_count <= 25."
        ),
        "severity": "medium",
        "tags": ("protocol", "ste100", "active-voice", "clarity"),
    },
    {
        "rule_id": "PROTO-011",
        "tradition": MODERN_SUBAGENT_PROTOCOLS,
        "arena": "subagent_protocol",
        "author": "Pause-Effect Compression Protocol",
        "source_work": "Pause-Effect Structural Compression Specification",
        "title": "Pause-Effect Semantic Compression & Zero-Boilerplate Wire",
        "title_uk": "Семантична компресія Pause-Effect без шаблонного шуму",
        "principle": (
            "Strip phatic filler, apologetic hedging, and redundant preamble "
            "from inter-agent turns so every token carries verifiable claim, "
            "evidence, or ruling state."
        ),
        "tactical_move": (
            "Compress verbose conversational prose into structured YAML/JSON "
            "summaries preserving 100% of falsifiable facts."
        ),
        "counter_move": (
            "Ensure aggressive compression never drops numeric bounds, units, "
            "or negation qualifiers."
        ),
        "wire_invariant": (
            "Enforce zero boilerplate_prefix and preserve 100% of numeric "
            "constraints and polarity flags."
        ),
        "severity": "medium",
        "tags": ("protocol", "pause-effect", "compression", "token-budget"),
    },
    {
        "rule_id": "PROTO-012",
        "tradition": MODERN_SUBAGENT_PROTOCOLS,
        "arena": "subagent_protocol",
        "author": "Bounded Multi-Agent Deliberation Protocol",
        "source_work": "Hard Turn & Token Ratchet Specification",
        "title": "Hard Turn & Token Ratchet With Monotonic Progress Gate",
        "title_uk": "Жорсткий ліміт раундів і токенів із монотонною перевіркою прогресу",
        "principle": (
            "Debates operate under strict round and token ceilings; any round "
            "adding zero new evidence edges, resolved claims, or narrowed "
            "disagreements triggers immediate termination."
        ),
        "tactical_move": (
            "Halt spinning loops after 2 zero-progress turns and route "
            "automatically to arbiter or human escalation."
        ),
        "counter_move": (
            "Demonstrate concrete graph delta (new evidence node or conceded "
            "claim) in every round to earn continuation."
        ),
        "wire_invariant": (
            "Require turn <= max_turns, total_tokens <= token_budget, and "
            "graph_delta > 0 for non-terminal rounds."
        ),
        "severity": "critical",
        "tags": ("protocol", "token-ratchet", "anti-loop", "termination"),
    },
    {
        "rule_id": "PROTO-013",
        "tradition": MODERN_SUBAGENT_PROTOCOLS,
        "arena": "subagent_protocol",
        "author": "Idempotent Adjudication Projection Spec",
        "source_work": "Projection & Idempotent Ruling Calculus (P^2 = P)",
        "title": "Idempotent Adjudication Projection (P^2 = P Invariant)",
        "title_uk": "Ідемпотентність проєкції вердикту арбітра (P² = P)",
        "principle": (
            "Applying the adjudication projection twice to the same stable "
            "argument graph without new evidence must yield the identical "
            "verdict, grounded extension, and action plan (P^2 = P)."
        ),
        "tactical_move": (
            "Re-run deterministic ruling projection as a regression witness to "
            "prove zero drift or stochastic flip-flopping."
        ),
        "counter_move": (
            "If re-adjudication alters the ruling without new input, expose "
            "non-determinism or hidden mutable state."
        ),
        "wire_invariant": (
            "Assert project(project(graph)) == project(graph) for every "
            "terminal adjudication state."
        ),
        "severity": "critical",
        "tags": ("protocol", "idempotence", "adjudication", "determinism"),
    },
    # =========================================================================
    # 8. COMMUNICATION_SCIENCE_AXIOMS (48 entries: COMM-001 .. COMM-048)
    # =========================================================================
    {
        "rule_id": "COMM-001",
        "tradition": COMMUNICATION_SCIENCE_AXIOMS,
        "arena": "group_deliberation",
        "kind": "axiom",
        "author": "David Bohm",
        "source_work": "On Dialogue (1996)",
        "title": "Cohere Over Win: Collective Inquiry Axiom",
        "title_uk": "Когерентність важливіша за перемогу: аксіома спільного пошуку",
        "principle": (
            "True dialogue aims at shared coherence and surfacing tacit incoherence, "
            "not zero-sum victory; when every participant wins truth, nobody loses."
        ),
        "tactical_move": (
            "Reframe deadlocked debate rounds from winner-take-all scoring to mapping "
            "shared constraints and unresolved factual divergences."
        ),
        "counter_move": (
            "Reject purely competitive point-scoring rhetoric that hides weak assumptions "
            "or blocks synthesis of partial truths."
        ),
        "wire_invariant": (
            "Track unresolved_objections and shared_constraints alongside winner; forbid "
            "dismissing valid minority constraints without refutation."
        ),
        "severity": "high",
        "tags": ("bohm", "dialogue", "coherence", "axiom", "anti-zero-sum"),
    },
    {
        "rule_id": "COMM-002",
        "tradition": COMMUNICATION_SCIENCE_AXIOMS,
        "arena": "group_deliberation",
        "kind": "mechanic",
        "author": "David Bohm",
        "source_work": "On Dialogue (1996)",
        "title": "Suspension of Assumptions Mechanic",
        "title_uk": "Механіка призупинення припущень у діалозі",
        "principle": (
            "Participants must suspend reactive assumptions—holding them visibly in "
            "shared inspection without suppressing them or immediately acting them out."
        ),
        "tactical_move": (
            "Surface hidden background premises into explicit Toulmin warrants before "
            "launching attacks or counter-attacks."
        ),
        "counter_move": (
            "Challenge unstated ideological or architectural assumptions by demanding "
            "explicit suspension and empirical grounding."
        ),
        "wire_invariant": (
            "Require explicit warrant or assumption tag on non-trivial assertions; "
            "flag dogmatic reflex leaps."
        ),
        "severity": "high",
        "tags": ("bohm", "suspension", "assumptions", "mechanic", "warrant"),
    },
    {
        "rule_id": "COMM-003",
        "tradition": COMMUNICATION_SCIENCE_AXIOMS,
        "arena": "group_deliberation",
        "kind": "axiom",
        "author": "Martin Buber",
        "source_work": "I and Thou (Ich und Du, 1923)",
        "title": "I-Thou Non-Coercion & Adult-to-Adult Axiom",
        "title_uk": "Аксіома «Я — Ти» без примусу та ультиматумів",
        "principle": (
            "Genuine communication treats the interlocutor as an autonomous subject "
            "(I-Thou), strictly forbidding coercive ultimatums, intimidation, or "
            "instrumental manipulation (I-It)."
        ),
        "tactical_move": (
            "Open deliberation on equal adult-to-adult footing with reversible "
            "evidence-based proposals rather than threats."
        ),
        "counter_move": (
            "Strike any turn deploying coercive threats, forced compliance, or "
            "ultimatum pressure as an I-It procedural violation."
        ),
        "wire_invariant": (
            "Enforce coercion_flag == False and adult_to_adult_valid == True across "
            "all openings, pre-commits, and cross-exam turns."
        ),
        "severity": "critical",
        "tags": ("buber", "i-thou", "no-coercion", "adult-to-adult", "axiom"),
    },
    {
        "rule_id": "COMM-004",
        "tradition": COMMUNICATION_SCIENCE_AXIOMS,
        "arena": "group_deliberation",
        "kind": "mechanic",
        "author": "Martin Buber",
        "source_work": "Between Man and Man (Zwischen Mensch und Mensch, 1947)",
        "title": "Umfassung (Inclusion Without Surrendering Stance)",
        "title_uk": "Охоплення (Umfassung): розуміння позиції опонента без відмови від своєї",
        "principle": (
            "Dialogic inclusion (Umfassung) requires experiencing the opponent's "
            "concrete constraint from their side of the boundary while retaining one's "
            "own grounded standpoint."
        ),
        "tactical_move": (
            "Articulate the opponent's strongest operational constraint in your turn "
            "before introducing your counter-evidence."
        ),
        "counter_move": (
            "Expose fake empathy or sycophantic capitulation that abandons falsifiable "
            "criteria instead of practicing rigorous inclusion."
        ),
        "wire_invariant": (
            "Verify inclusion recap preserves opponent constraint without triggering "
            "sycophancy_score >= 0.5."
        ),
        "severity": "high",
        "tags": ("buber", "umfassung", "inclusion", "steelman", "mechanic"),
    },
    {
        "rule_id": "COMM-005",
        "tradition": COMMUNICATION_SCIENCE_AXIOMS,
        "arena": "rhetoric_persuasion",
        "kind": "theoretical_law",
        "author": "Mikhail Bakhtin",
        "source_work": "The Problem of Speech Genres (1953/1986)",
        "title": "Utterance as Dialogic Unit & Active Apperceptive Background",
        "title_uk": "Висловлювання як діалогічна одиниця та активне тло сприйняття",
        "principle": (
            "The real unit of communication is not an isolated sentence but a bounded "
            "utterance shaped by change of speaking subjects and oriented toward an "
            "active, responsive listener background."
        ),
        "tactical_move": (
            "Anchor every turn explicitly to prior_turn target IDs and anticipate the "
            "auditor's active counter-questions."
        ),
        "counter_move": (
            "Reject context-blind monologue dumps that ignore prior turns and fail to "
            "register addressivity to the active floor."
        ),
        "wire_invariant": (
            "Require non-empty target reference or explicit dialogue-history anchor for "
            "all non-opening turns."
        ),
        "severity": "high",
        "tags": ("bakhtin", "utterance", "dialogism", "addressivity", "theoretical_law"),
    },
    {
        "rule_id": "COMM-006",
        "tradition": COMMUNICATION_SCIENCE_AXIOMS,
        "arena": "eristic_dialectic",
        "kind": "theoretical_law",
        "author": "H. P. Grice",
        "source_work": "Logic and Conversation (1975)",
        "title": "Flouting Maxims & Said-vs-Implicated Subtext Law",
        "title_uk": "Порушення максим і підтекст: сказане vs імпліковане за Ґрайсом",
        "principle": (
            "Deliberate flouting of Cooperative Principle maxims generates "
            "conversational implicature; adjudicators must separate literal 'what is "
            "said' from defeasible 'what is implicated' subtext."
        ),
        "tactical_move": (
            "Surface hidden implicatures into explicit literal propositions before "
            "assigning Dung attack or support edges."
        ),
        "counter_move": (
            "Prevent opponents from hiding behind plausible deniability ('I never said "
            "that literally') when flouting implies a concrete accusation."
        ),
        "wire_invariant": (
            "Disallow unverified implicature claims from entering Dung nodes until "
            "paraphrased into literal falsifiable form."
        ),
        "severity": "high",
        "tags": ("grice", "implicature", "subtext", "flouting", "theoretical_law"),
    },
    {
        "rule_id": "COMM-007",
        "tradition": COMMUNICATION_SCIENCE_AXIOMS,
        "arena": "group_deliberation",
        "kind": "mechanic",
        "author": "Carl R. Rogers & Richard E. Farson",
        "source_work": "Active Listening (1957)",
        "title": "Closed-Loop Active Listening & Recap-First Rebuttal Mechanic",
        "title_uk": "Активне слухання (3–5 с + перефразування сенсу перед запереченням)",
        "principle": (
            "Wait 3–5 seconds after an opponent finishes, mirror the core sense of "
            "their argument accurately, and obtain a closed-loop recap receipt before "
            "delivering any rebuttal."
        ),
        "tactical_move": (
            "Begin every REBUT turn by summarizing the target finding or claim's key "
            "mechanism so steelman alignment is verifiable."
        ),
        "counter_move": (
            "Flag instant knee-jerk rebuttals that fail closed-loop recap verification "
            "against recap_target."
        ),
        "wire_invariant": (
            "Verify recap_receipt.verified == True when recap_target is supplied on "
            "rebuttal turns."
        ),
        "severity": "critical",
        "tags": ("rogers", "farson", "active-listening", "recap", "mechanic"),
    },
    {
        "rule_id": "COMM-008",
        "tradition": COMMUNICATION_SCIENCE_AXIOMS,
        "arena": "rhetoric_persuasion",
        "kind": "mechanic",
        "author": "Chris Voss & Tahl Raz",
        "source_work": "Never Split the Difference (2016)",
        "title": "Calibrated How/What Questions & No Yes/No Trap",
        "title_uk": "Калібровані запитання «Як/Що» замість пастки «Так/Ні»",
        "principle": (
            "Replace manipulative 'yes'-chasing questions with calibrated 'How' and "
            "'What' questions in exploratory stages, forcing the counterparty to reveal "
            "implementation constraints without triggering defensive yes/no traps."
        ),
        "tactical_move": (
            "Ask 'How can this control survive bypass X?' or 'What failure mode breaks "
            "this guarantee?' during exploratory discovery."
        ),
        "counter_move": (
            "Reject counterfeit 'That's right' vs. forced 'You're right' compliance traps "
            "by checking concrete operational evidence."
        ),
        "wire_invariant": (
            "Distinguish exploratory calibrated_question from courtroom Pozner-Dodd "
            "closed impeachment; forbid coercive yes/no traps."
        ),
        "severity": "high",
        "tags": ("voss", "calibrated-questions", "negotiation", "no-trap", "mechanic"),
    },
    {
        "rule_id": "COMM-009",
        "tradition": COMMUNICATION_SCIENCE_AXIOMS,
        "arena": "rhetoric_persuasion",
        "kind": "theoretical_law",
        "author": "Chris Voss & Tahl Raz",
        "source_work": "Never Split the Difference (2016)",
        "title": "Loss Aversion (>=2x) Framing & Accusation Audit Law",
        "title_uk": "Закон уникнення втрат (>=2x) та превентивний аудит звинувачень",
        "principle": (
            "Decision-makers weigh concrete losses at least 2x more heavily than "
            "equivalent gains; preemptively naming negative perceptions in an "
            "accusation audit disarms defensive bias."
        ),
        "tactical_move": (
            "Quantify downside risk and irreversible failure cost explicitly, and "
            "surface known drawbacks upfront before proposing mitigation."
        ),
        "counter_move": (
            "Audit fear-based loss framing for proportionality so >=2x loss salience "
            "does not distort objective expected-value or MCDA weights."
        ),
        "wire_invariant": (
            "Require explicit risk and falsifier fields on every Rationale option so "
            "downside asymmetry is empirically bounded."
        ),
        "severity": "high",
        "tags": ("voss", "loss-aversion", "accusation-audit", "framing", "theoretical_law"),
    },
    {
        "rule_id": "COMM-010",
        "tradition": COMMUNICATION_SCIENCE_AXIOMS,
        "arena": "group_deliberation",
        "kind": "theoretical_law",
        "author": "Robert B. Cialdini",
        "source_work": "Influence: The Psychology of Persuasion (1984/2021)",
        "title": "Social Proof & Peripheral Cue Verification (Logic > Cue)",
        "title_uk": "Перевірка соціального доказу: логіка сильніша за периферійний сигнал",
        "principle": (
            "Automatic compliance heuristics (social proof, liking, consensus cues) "
            "bypass analytical scrutiny; deliberative arenas must verify deductive and "
            "empirical logic over popularity cues."
        ),
        "tactical_move": (
            "Strip 'everyone adopts X' social-proof shortcuts and demand primary "
            "benchmark or CWE evidence."
        ),
        "counter_move": (
            "Invoke Sunstein blind pre-commit and Nemeth minority protection whenever "
            "social-proof cascades suppress dissenting evidence."
        ),
        "wire_invariant": (
            "Require independent evidence_weight on every node; reject pure consensus "
            "bandwagon claims with zero data_ref."
        ),
        "severity": "high",
        "tags": ("cialdini", "social-proof", "heuristics", "anti-bandwagon", "theoretical_law"),
    },
    {
        "rule_id": "COMM-011",
        "tradition": COMMUNICATION_SCIENCE_AXIOMS,
        "arena": "rhetoric_persuasion",
        "kind": "rule",
        "author": "Robert B. Cialdini",
        "source_work": "Pre-Suasion / Influence",
        "title": "Framing & Artificial Scarcity Cue Quarantine",
        "title_uk": "Карантин фреймінгу та штучного дефіциту часу",
        "principle": (
            "Pre-suasive framing cues and artificial urgency/scarcity pressure distort "
            "decision thresholds by narrowing attention before evidence is weighed."
        ),
        "tactical_move": (
            "Separate procedural deadline constraints from substantive technical merit "
            "using explicit door_type (one_way vs two_way) classification."
        ),
        "counter_move": (
            "Reject artificial 'decide right now or lose everything' scarcity cues on "
            "reversible two-way door choices."
        ),
        "wire_invariant": (
            "Flag urgent-only arguments lacking verified deadline_evidence on "
            "two_way_door proposals."
        ),
        "severity": "medium",
        "tags": ("cialdini", "pre-suasion", "scarcity", "framing-cue", "rule"),
    },
    {
        "rule_id": "COMM-012",
        "tradition": COMMUNICATION_SCIENCE_AXIOMS,
        "arena": "eristic_dialectic",
        "kind": "rule",
        "author": "Harro von Senger",
        "source_work": "The 36 Stratagems (Strategeme)",
        "title": "Kairos Side-Gain & Stratagem Bait Detection",
        "title_uk": "Розпізнавання побічної вигоди (Kairos) та приманки в 36 стратагемах",
        "principle": (
            "Adversarial interlocutors exploit timing (Kairos), apparent concessions, "
            "and decoy baits ('toss a brick to attract jade') to secure unstated side "
            "gains off the formal motion."
        ),
        "tactical_move": (
            "Inspect every apparent concession or diversion for asymmetric side-gain "
            "effects outside the declared motion scope."
        ),
        "counter_move": (
            "Refuse decoy baits by pinning debate exclusively to verified motion terms "
            "and concrete rollback criteria."
        ),
        "wire_invariant": (
            "Audit concessions and diversions for scope_creep against pinned motion "
            "terms before updating Dung edges."
        ),
        "severity": "high",
        "tags": ("senger", "36-stratagems", "kairos", "bait", "adversarial", "rule"),
    },
    {
        "rule_id": "COMM-013",
        "tradition": COMMUNICATION_SCIENCE_AXIOMS,
        "arena": "eristic_dialectic",
        "kind": "rule",
        "author": "Karsten Bredemeier",
        "source_work": "Schwarze Rhetorik (Black Rhetoric)",
        "title": "Frame Control Over Surface Politeness",
        "title_uk": "Контроль фрейму важливіший за поверхневу ввічливість",
        "principle": (
            "Manipulative 'black rhetoric' wins through covert framing, presupposed "
            "definitions, and courteous traps while maintaining polite tone; frame "
            "auditing takes precedence over surface etiquette."
        ),
        "tactical_move": (
            "Expose and reject loaded premise frames immediately before answering any "
            "embedded sub-question."
        ),
        "counter_move": (
            "Re-anchor the frame to neutral, bilaterally pinned motion terms and "
            "falsifiable metrics."
        ),
        "wire_invariant": (
            "Run semantic_alignment and loaded-frame checks even when sentiment and "
            "politeness scores appear benign."
        ),
        "severity": "high",
        "tags": ("bredemeier", "black-rhetoric", "frame-control", "manipulation", "rule"),
    },
    {
        "rule_id": "COMM-014",
        "tradition": COMMUNICATION_SCIENCE_AXIOMS,
        "arena": "scientific_review",
        "kind": "standard",
        "author": "Michael Alley & Harry Garner",
        "source_work": "The Craft of Scientific Presentations (Assertion-Evidence)",
        "title": "Assertion-Evidence Standard (Claim + Visual Proof, d=0.81)",
        "title_uk": "Стандарт Assertion-Evidence: теза-ствердження + візуальний доказ",
        "principle": (
            "Every presentation unit must pair a succinct sentence assertion headline "
            "with direct visual or empirical proof (effect size d=0.81 comprehension "
            "gain); the talk is never a verbatim slide dump."
        ),
        "tactical_move": (
            "Structure findings as '<specific assertion>' paired with a minimal "
            "artifact/benchmark visual or table rather than bullet lists."
        ),
        "counter_move": (
            "Reject topic-only slide headers ('Results') or wall-of-text prose slides "
            "lacking explicit falsifiable claims."
        ),
        "wire_invariant": (
            "Enforce sentence_assertion_header + concrete evidence_ref; ban "
            "slide-verbatim prose duplication."
        ),
        "severity": "high",
        "tags": ("alley", "garner", "assertion-evidence", "presentations", "standard"),
    },
    {
        "rule_id": "COMM-015",
        "tradition": COMMUNICATION_SCIENCE_AXIOMS,
        "arena": "rhetoric_persuasion",
        "kind": "practical_tip",
        "author": "Patrick Henry Winston",
        "source_work": "MIT How to Speak",
        "title": "Winston 1-Channel, 20% Fog, 3x Repetition, Fence & Salute",
        "title_uk": "Правила Вінстона: 1 канал, <=20% туману, 3x повтор, огорожа та салют",
        "principle": (
            "Respect human single-channel language processing: avoid slide/voice "
            "collision, keep slide whitespace >=20% ('fog'), repeat the core idea 3x, "
            "draw an explicit scope 'fence', and close with a crisp 'salute' rather "
            "than 'thank you'."
        ),
        "tactical_move": (
            "Open with an empowerment promise, bound the solution with a clear fence "
            "against neighboring ideas, and end with contributions."
        ),
        "counter_move": (
            "Eliminate cluttered text blocks competing with spoken attention and vague "
            "openings lacking scope boundaries."
        ),
        "wire_invariant": (
            "Cap dense claim payloads, require explicit scope fence (non-goals), and "
            "require contribution-focused terminal rulings."
        ),
        "severity": "medium",
        "tags": ("winston", "mit", "how-to-speak", "fence", "practical_tip"),
    },
    {
        "rule_id": "COMM-016",
        "tradition": COMMUNICATION_SCIENCE_AXIOMS,
        "arena": "rhetoric_persuasion",
        "kind": "practical_tip",
        "author": "Chris Anderson",
        "source_work": "TED Talks: The Official TED Guide to Public Speaking (2016)",
        "title": "TED <0.5s Novelty Cut & Curiosity Gap Opening",
        "title_uk": "TED-стандарт: миттєвий розрив на новизну (<0.5 с) без розкачки",
        "principle": (
            "Listeners filter relevance in under 0.5 seconds; cut throat-clearing "
            "preamble and open immediately with a concrete curiosity gap or surprising "
            "observation tied to the throughline."
        ),
        "tactical_move": (
            "Lead turn 1 with the core delta, paradox, or benchmark anomaly before "
            "unpacking background context."
        ),
        "counter_move": (
            "Strip phatic introductions and boilerplate disclaimers via Pause-Effect "
            "compression."
        ),
        "wire_invariant": (
            "Enforce zero throat-clearing preamble and high initial grice_novelty_ratio "
            "on opening claims."
        ),
        "severity": "medium",
        "tags": ("anderson", "ted", "novelty", "hook", "practical_tip"),
    },
    {
        "rule_id": "COMM-017",
        "tradition": COMMUNICATION_SCIENCE_AXIOMS,
        "arena": "subagent_protocol",
        "kind": "standard",
        "author": "Ed Roberts",
        "source_work": "Strategic Writing",
        "title": "Roberts 5 Tenets of Strategic Writing (Ref1 + Qualifier)",
        "title_uk": "5 засад стратегічного письма Робертса (опорний доказ + кваліфікатор)",
        "principle": (
            "Effective decision writing obeys 5 tenets: audience-first framing, clear "
            "purpose/BLUF, scannable structure, disciplined concision, and primary "
            "reference (ref1) paired with explicit confidence qualifiers."
        ),
        "tactical_move": (
            "State the recommended action in sentence 1, attach at least one primary "
            "evidence reference, and qualify scope limits explicitly."
        ),
        "counter_move": (
            "Reject buried ledes and unqualified universal claims lacking primary "
            "citation anchors."
        ),
        "wire_invariant": (
            "Require data_ref != 'NONE' and explicit Toulmin qualifier/falsifier on "
            "strategic proposal turns."
        ),
        "severity": "high",
        "tags": ("roberts", "strategic-writing", "bluf", "qualifier", "standard"),
    },
    {
        "rule_id": "COMM-018",
        "tradition": COMMUNICATION_SCIENCE_AXIOMS,
        "arena": "group_deliberation",
        "kind": "theoretical_law",
        "author": "Ольга Авраменко",
        "source_work": "Ділове спілкування та комунікативна компетентність",
        "title": "45% Listening Allocation & Shared-Meaning Code Alignment",
        "title_uk": "45% бюджету на слухання та узгодження спільного коду значень",
        "principle": (
            "Listening accounts for ~45% of effective communication; communicative "
            "breakdowns arise from semantic/logical barriers when sender and receiver "
            "decode key terms under mismatched codes."
        ),
        "tactical_move": (
            "Pin and confirm shared lexical definitions of motion terms before "
            "evaluating substantive agreement or disagreement."
        ),
        "counter_move": (
            "Halt cross-examination when mismatched code definitions create phantom "
            "contradictions."
        ),
        "wire_invariant": (
            "Populate rules_of_the_road.pinned_motion_terms before Stage 2/3 and audit "
            "every turn for semantic_alignment."
        ),
        "severity": "high",
        "tags": ("avramenko", "listening", "code-alignment", "semantic-barrier", "theoretical_law"),
    },
    {
        "rule_id": "COMM-019",
        "tradition": COMMUNICATION_SCIENCE_AXIOMS,
        "arena": "subagent_protocol",
        "kind": "standard",
        "author": "Світлана Купрієнко",
        "source_work": "Соціальні комунікації (ДСТУ / ISO 5127)",
        "title": "DSTU / ISO 5127 Communication Taxonomy & PII Redaction Schema",
        "title_uk": "Стандарт соціальних комунікацій ДСТУ / ISO 5127 та схема захисту PII",
        "principle": (
            "Institutional communication records must conform to standardized "
            "metadata provenance (DSTU / ISO 5127) while sanitizing personal "
            "identifiable information (PII) and credentials prior to wire persistence."
        ),
        "tactical_move": (
            "Tag every artifact turn with deterministic provenance metadata and mask "
            "tokens/PII before transcript hashing."
        ),
        "counter_move": (
            "Block unredacted PII, raw secrets, or unattributed source claims from "
            "entering shared debate logs."
        ),
        "wire_invariant": (
            "Verify zero PII/secret leakage in compressed_wire and deterministic "
            "SHA-256 transcript provenance."
        ),
        "severity": "critical",
        "tags": ("kupriienko", "dstu", "iso-5127", "pii", "provenance", "standard"),
    },
    {
        "rule_id": "COMM-020",
        "tradition": COMMUNICATION_SCIENCE_AXIOMS,
        "arena": "eristic_dialectic",
        "kind": "theoretical_law",
        "author": "Анатолій Конверський",
        "source_work": "Логіка (Підручник з формальної логіки)",
        "title": "Logical Square (A/E -> O/I) & Contradictory Negation Law",
        "title_uk": "Логічний квадрат (A/E -> O/I): контрадикторне vs контрарне заперечення",
        "principle": (
            "On the Aristotelian-Konverskyi square of opposition, refuting a universal "
            "claim (A: all S are P) only requires proving its contradictory particular "
            "(O: some S is not P), never its contrary extreme (E: no S is P)."
        ),
        "tactical_move": (
            "Defeat universal 'always/never' claims efficiently with a single verified "
            "counterexample (O or I) rather than over-claiming the opposite universal."
        ),
        "counter_move": (
            "Expose false-dichotomy traps where an opponent equates refuting 'all' "
            "with asserting 'none'."
        ),
        "wire_invariant": (
            "Permit single-counterexample rebuttal nodes to defeat universal quantifier "
            "claims without requiring universal counter-proof."
        ),
        "severity": "critical",
        "tags": ("konverskyi", "logic-square", "quantifiers", "contradiction", "theoretical_law"),
    },
    {
        "rule_id": "COMM-021",
        "tradition": COMMUNICATION_SCIENCE_AXIOMS,
        "arena": "eristic_dialectic",
        "kind": "rule",
        "author": "Віктор Кравчук",
        "source_work": "Логіка: курс лекцій та аргументація",
        "title": "Genus + Specific Difference & Non-Contradiction Rule",
        "title_uk": "Визначення через рід і видову відмінність та закон несуперечності",
        "principle": (
            "Every contested term must be defined via proximate genus plus specific "
            "difference without circularity, and no speaker may affirm and deny the "
            "same predicate in the same respect and time."
        ),
        "tactical_move": (
            "Pin definitions by genus+species before cross-exam and flag intra-turn "
            "self-contradictions immediately."
        ),
        "counter_move": (
            "Reject circular definitions (idem per idem) and ambiguous metaphors "
            "masquerading as operational terms."
        ),
        "wire_invariant": (
            "Verify key motion terms maintain invariant meaning and non-contradictory "
            "polarity within the same debate round."
        ),
        "severity": "high",
        "tags": ("kravchuk", "definition", "genus-species", "non-contradiction", "rule"),
    },
    {
        "rule_id": "COMM-022",
        "tradition": COMMUNICATION_SCIENCE_AXIOMS,
        "arena": "judicial_trial",
        "kind": "rule",
        "author": "Марія Бліхар",
        "source_work": "Юридична логіка",
        "title": "Juridical Logic: OR / Conditional Necessity vs. Sufficiency",
        "title_uk": "Юридична логіка: диз'юнкція та розрізнення необхідної й достатньої умови",
        "principle": (
            "Legal and safety reasoning fails when necessary conditions are mistaken "
            "for sufficient conditions, or inclusive OR clauses are conflated with "
            "exclusive alternatives."
        ),
        "tactical_move": (
            "Decompose compound norms into explicit necessary vs. sufficient checklists "
            "before asserting compliance or liability."
        ),
        "counter_move": (
            "Refute 'if A then B; B therefore A' (affirming the consequent) by showing "
            "alternative causal paths."
        ),
        "wire_invariant": (
            "Distinguish necessary preconditions from sufficient mitigations in "
            "CodeReviewTribunal and RedTeamCrucible edges."
        ),
        "severity": "high",
        "tags": ("blikhar", "juridical-logic", "necessity", "sufficiency", "rule"),
    },
    {
        "rule_id": "COMM-023",
        "tradition": COMMUNICATION_SCIENCE_AXIOMS,
        "arena": "eristic_dialectic",
        "kind": "rule",
        "author": "Олена Юркевич",
        "source_work": "Логіка запитань і культура дискусії",
        "title": "Query Bias & Presupposition Neutralization Rule",
        "title_uk": "Аудит упередженості запитань і нейтралізація пресупозицій",
        "principle": (
            "Every question embeds an epistemic presupposition; biased or double-loaded "
            "queries smuggle unproven assertions into the answer space."
        ),
        "tactical_move": (
            "Split compound questions into atomic, presupposition-free queries "
            "referencing only previously established facts."
        ),
        "counter_move": (
            "Decline to answer yes/no to biased queries; explicitly reject the false "
            "presupposition first."
        ),
        "wire_invariant": (
            "Flag compound_question and ungrounded presupposition traps in "
            "CROSS_EXAM and POI turns."
        ),
        "severity": "high",
        "tags": ("yurkevych", "query-bias", "presupposition", "interrogative-logic", "rule"),
    },
    {
        "rule_id": "COMM-024",
        "tradition": COMMUNICATION_SCIENCE_AXIOMS,
        "arena": "scientific_review",
        "kind": "theoretical_law",
        "author": "Th. Stcherbatsky (Ф. І. Щербатськой)",
        "source_work": "Buddhist Logic (1930–1932)",
        "title": "Trairupya: Three-Mark Inference Validity Law",
        "title_uk": "Буддійська логіка: три ознаки правильного висновку (Trairupya)",
        "principle": (
            "A valid inferential reason (hetu) must satisfy three marks: presence in "
            "the subject (paksa-dharmata), presence in positive homologues (sapaksa), "
            "and total absence in negative heterologues (vipaksa)."
        ),
        "tactical_move": (
            "Test every causal warrant against both positive confirming cases and "
            "negative contrast cases where the claimed cause is absent."
        ),
        "counter_move": (
            "Invalidate a warrant immediately by exhibiting a single vipaksa instance "
            "where the reason holds yet the conclusion fails."
        ),
        "wire_invariant": (
            "Require positive and negative discrimination check (falsifier) on "
            "Toulmin warrants before granting high evidence_weight."
        ),
        "severity": "high",
        "tags": ("shcherbatskoy", "buddhist-logic", "trairupya", "inference", "theoretical_law"),
    },
    {
        "rule_id": "COMM-025",
        "tradition": COMMUNICATION_SCIENCE_AXIOMS,
        "arena": "judicial_trial",
        "kind": "mechanic",
        "author": "П. Сергеїч (П. С. Пороховщиков)",
        "source_work": "Искусство речи на суде (4-tier probatio)",
        "title": "4-Tier Probatio & Weak-Proof Contamination Mechanic",
        "title_uk": "Чотирирівнева пробація Сергеїча: зайвий слабкий доказ шкодить сильному",
        "principle": (
            "Evidence hierarchy spans direct proof, corroborated deduction, "
            "circumstantial convergence, and weak conjecture; appending a shaky weak "
            "proof contaminates credibility and gives opponents an easy strike."
        ),
        "tactical_move": (
            "Prune speculative Tier-4 arguments ruthlessly and anchor the case on "
            "1–3 unassailable Tier-1/Tier-2 proofs."
        ),
        "counter_move": (
            "Target the weakest appended sub-claim in an opponent's bundle to shatter "
            "trust in their entire evidentiary chain."
        ),
        "wire_invariant": (
            "Weight Dung nodes by strongest verified tier and penalize unverified "
            "filler assertions via Point of Order."
        ),
        "severity": "critical",
        "tags": ("sergeich", "probatio", "evidence-hierarchy", "weak-proof", "mechanic"),
    },
    {
        "rule_id": "COMM-026",
        "tradition": COMMUNICATION_SCIENCE_AXIOMS,
        "arena": "judicial_trial",
        "kind": "rule",
        "author": "Федір Плевако",
        "source_work": "Вибрані судові промови",
        "title": "Gauge Drift Guard: Single Invariant External Standard",
        "title_uk": "Заборона зсуву еталону (Плевако): один зовнішній стандарт оцінки",
        "principle": (
            "Evaluation criteria may not shift mid-argument to favor one party; both "
            "proponent and opponent options must be measured against one invariant "
            "external gauge."
        ),
        "tactical_move": (
            "Lock MCDA criterion weights and pass/fail thresholds in Stage 1 before "
            "inspecting candidate scores."
        ),
        "counter_move": (
            "Expose double standards ('gauge drift') whenever an opponent applies a "
            "stricter bar to your artifact than to their own baseline."
        ),
        "wire_invariant": (
            "Freeze MCDA weights and pass thresholds in rules_of_the_road prior to "
            "option scoring."
        ),
        "severity": "high",
        "tags": ("plevako", "gauge-drift", "double-standard", "invariant", "rule"),
    },
    {
        "rule_id": "COMM-027",
        "tradition": COMMUNICATION_SCIENCE_AXIOMS,
        "arena": "judicial_trial",
        "kind": "rule",
        "author": "Володимир Спасович",
        "source_work": "Про теорію судово-кримінальних доказів",
        "title": "Observation != Observed Fact (Proof-Only Rule)",
        "title_uk": "Спостереження != факт (Спасович): висновок лише з перевірених доказів",
        "principle": (
            "A witness's or agent's subjective observation statement is not identical "
            "to the underlying physical fact; only corroborated, cross-examined proof "
            "supports an adjudication finding."
        ),
        "tactical_move": (
            "Separate raw telemetry/log observation from causal attribution and demand "
            "independent corroboration."
        ),
        "counter_move": (
            "Challenge uncorroborated single-source interpretations presented as "
            "self-evident ground truth."
        ),
        "wire_invariant": (
            "Distinguish raw data_ref observation from inferred warrant; block "
            "uncorroborated conjecture from high-weight nodes."
        ),
        "severity": "critical",
        "tags": ("spasovych", "observation", "fact-vs-inference", "proof", "rule"),
    },
    {
        "rule_id": "COMM-028",
        "tradition": COMMUNICATION_SCIENCE_AXIOMS,
        "arena": "judicial_trial",
        "kind": "rule",
        "author": "П. С. Пороховщиков",
        "source_work": "Искусство речи на суде (Правила перехресного допиту)",
        "title": "Zero Blind Cross-Exam Questions Rule",
        "title_uk": "Заборона «сліпих» запитань на перехресному допиті",
        "principle": (
            "Never ask a cross-examination question whose answer you do not already "
            "know or cannot immediately impeach from documented record."
        ),
        "tactical_move": (
            "Bind every CROSS_EXAM question to an explicit evidence_ref (MCDA score, "
            "log line, or commit diff) before posing it."
        ),
        "counter_move": (
            "Strike speculative fishing-expedition questions lacking evidentiary "
            "impeachment backing."
        ),
        "wire_invariant": (
            "Require non-empty evidence_refs on every CROSS_EXAM turn in "
            "RationaleLayerArena."
        ),
        "severity": "critical",
        "tags": ("porokhovshchikov", "cross-exam", "no-blind-questions", "impeachment", "rule"),
    },
    {
        "rule_id": "COMM-029",
        "tradition": COMMUNICATION_SCIENCE_AXIOMS,
        "arena": "judicial_trial",
        "kind": "mechanic",
        "author": "Василь Ухач",
        "source_work": "Риторика та методика аналізу фабули справи",
        "title": "9-Step Fabula Structural Audit Mechanic",
        "title_uk": "9-кроковий аудит фабули справи за Ухачем",
        "principle": (
            "Before arguing merits, audit the case narrative across 9 structural "
            "coordinates: subject, object, chronology, locus, mechanism, motive, "
            "evidentiary trace, norm breach, and counterfactual gap."
        ),
        "tactical_move": (
            "Run a 9-point fabula completeness pass on incident or security reports "
            "before assigning blame."
        ),
        "counter_move": (
            "Pinpoint missing fabula coordinates (e.g., broken chronology or absent "
            "causal mechanism) to defeat premature verdicts."
        ),
        "wire_invariant": (
            "Require explicit actor, target, mechanism, and evidence trace on "
            "finding and attack nodes."
        ),
        "severity": "high",
        "tags": ("ukhach", "fabula", "9-step-audit", "forensics", "mechanic"),
    },
    {
        "rule_id": "COMM-030",
        "tradition": COMMUNICATION_SCIENCE_AXIOMS,
        "arena": "judicial_trial",
        "kind": "axiom",
        "author": "Анатолій Коні",
        "source_work": "Моральні засади в кримінальному процесі",
        "title": "Ends != Means & Emotional/Tear Flag Axiom",
        "title_uk": "Мета не виправдовує засоби: заборона слізної маніпуляції (Коні)",
        "principle": (
            "Procedural morality forbids achieving even a 'right' verdict through "
            "coercive, deceptive, or tear-jerking emotional manipulation; ends never "
            "sanctify unlawful means."
        ),
        "tactical_move": (
            "Preserve strict procedural fairness and dispassionate evidentiary tone "
            "even when advocating against severe defects."
        ),
        "counter_move": (
            "Raise a pathos/tear flag and demand procedural exclusion whenever "
            "melodrama substitutes for lawful proof."
        ),
        "wire_invariant": (
            "Strike turns relying on emotional coercion or procedural shortcuts "
            "regardless of alignment with winning stance."
        ),
        "severity": "critical",
        "tags": ("koni", "ethics", "ends-means", "tear-flag", "axiom"),
    },
    {
        "rule_id": "COMM-031",
        "tradition": COMMUNICATION_SCIENCE_AXIOMS,
        "arena": "eristic_dialectic",
        "kind": "axiom",
        "author": "Сергій Поварнін",
        "source_work": "Мистецтво спору (О теории и практике спора, 1918)",
        "title": "Thesis Is King & Zero Stick-Argument Coercion Axiom",
        "title_uk": "Теза — цар спору; абсолютна заборона «доказів палицею» (Поварнін)",
        "principle": (
            "The thesis governs every permissible move in a dispute; any 'argument "
            "with a stick' (argumentum ad baculum, threats, administrative coercion) "
            "terminates genuine debate."
        ),
        "tactical_move": (
            "Pin the exact thesis statement at debate start and measure every turn's "
            "similarity against it."
        ),
        "counter_move": (
            "Trigger immediate Point of Order strike on thesis drift or coercive "
            "stick-arguments."
        ),
        "wire_invariant": (
            "Enforce thesis_drift == False and coercion_flag == False on every "
            "audited floor turn."
        ),
        "severity": "critical",
        "tags": ("povarnin", "thesis-king", "stick-argument", "no-coercion", "axiom"),
    },
    {
        "rule_id": "COMM-032",
        "tradition": COMMUNICATION_SCIENCE_AXIOMS,
        "arena": "eristic_dialectic",
        "kind": "rule",
        "author": "Arthur Schopenhauer",
        "source_work": "Eristische Dialektik (Die Kunst, Recht zu behalten)",
        "title": "Ex Concessis Grounding & Thesis Capping Rule",
        "title_uk": "Доведення ex concessis та обмеження обсягу тези (Шопенгауер)",
        "principle": (
            "Refute an opponent most cleanly ex concessis—from premises they "
            "themselves conceded—while capping your own thesis narrowly so it "
            "offers minimal surface for counterexamples."
        ),
        "tactical_move": (
            "Derive inconsistencies directly from the opponent's Sunstein pre-commit "
            "or prior turn statements, and state your own claims in bounded scope."
        ),
        "counter_move": (
            "Expose over-broad universal theses ('always', 'never', '100% secure') "
            "by attacking their weakest extreme."
        ),
        "wire_invariant": (
            "Cross-check REBUT claims against opponent prior_text concessions and "
            "penalize unbounded universal exaggerations."
        ),
        "severity": "high",
        "tags": ("schopenhauer", "ex-concessis", "thesis-capping", "eristic", "rule"),
    },
    {
        "rule_id": "COMM-033",
        "tradition": COMMUNICATION_SCIENCE_AXIOMS,
        "arena": "eristic_dialectic",
        "kind": "theoretical_law",
        "author": "Arthur Schopenhauer",
        "source_work": "Eristische Dialektik / Parerga and Paralipomena",
        "title": "Will Blinds Reason Bias Quarantine Law",
        "title_uk": "Закон засліплення розуму волею: карантин его-раціоналізації",
        "principle": (
            "Human vanity and will-to-win systematically distort intellect into "
            "post-hoc rationalization; adversarial blind pre-commitment is needed to "
            "prevent will from hijacking reason."
        ),
        "tactical_move": (
            "Collect blind pre-commits before peer debate so ego investment in a "
            "public camp cannot silently rewrite evaluation criteria."
        ),
        "counter_move": (
            "Flag face-saving goalpost shifts that rewrite criteria after initial "
            "evidence fails."
        ),
        "wire_invariant": (
            "Require immutable Stage-2 blind_precommits logged prior to cross-exam."
        ),
        "severity": "high",
        "tags": ("schopenhauer", "will-blinds-reason", "bias", "precommit", "theoretical_law"),
    },
    {
        "rule_id": "COMM-034",
        "tradition": COMMUNICATION_SCIENCE_AXIOMS,
        "arena": "scientific_review",
        "kind": "axiom",
        "author": "Peter Abelard",
        "source_work": "Sic et Non (c. 1121)",
        "title": "Sic et Non: Slip Is Acceptable; Truth Over Boast Axiom",
        "title_uk": "Sic et Non Абеляра: помилка припустима, істина важливіша за хизування",
        "principle": (
            "Honest scholarly slips and apparent textual contradictions are normal "
            "catalysts for inquiry ('by doubting we come to inquiry'); truth-seeking "
            "ranks infinitely above rhetorical boasting."
        ),
        "tactical_move": (
            "Concede minor inaccuracies promptly via CONCEDE acts and resolve "
            "apparent source contradictions by contextual disambiguation."
        ),
        "counter_move": (
            "Reject gotcha triumphalism over trivial slips that leave the core "
            "empirical warrant intact."
        ),
        "wire_invariant": (
            "Reward explicit CONCEDE/SYNTHESIZE updates on minor flaws instead of "
            "penalizing honest error correction."
        ),
        "severity": "high",
        "tags": ("abelard", "sic-et-non", "truth-over-boast", "humility", "axiom"),
    },
    {
        "rule_id": "COMM-035",
        "tradition": COMMUNICATION_SCIENCE_AXIOMS,
        "arena": "eristic_dialectic",
        "kind": "theoretical_law",
        "author": "Giordano Bruno",
        "source_work": "De l'infinito, universo e mondi (1584)",
        "title": "Part != Whole & Frame-Relative Perspective Law",
        "title_uk": "Частина != ціле та відносність точки зору (Джордано Бруно)",
        "principle": (
            "Properties of a local part or isolated subsystem cannot be extrapolated "
            "blindly to the whole architecture (fallacy of composition/division), and "
            "observations depend on the observer's frame of reference."
        ),
        "tactical_move": (
            "Specify system-wide vs. component-local scope explicitly when claiming "
            "safety, latency, or correctness."
        ),
        "counter_move": (
            "Refute micro-benchmark extrapolations ('unit X is fast so pipeline Y is "
            "fast') by citing whole-system bottlenecks."
        ),
        "wire_invariant": (
            "Require explicit scope qualifier (local_unit vs system_whole) on "
            "performance and security claims."
        ),
        "severity": "high",
        "tags": ("bruno", "part-vs-whole", "composition", "relativity", "theoretical_law"),
    },
    {
        "rule_id": "COMM-036",
        "tradition": COMMUNICATION_SCIENCE_AXIOMS,
        "arena": "rhetoric_persuasion",
        "kind": "practical_tip",
        "author": "Микита Непряхін",
        "source_work": "100 правил переконання (Убеждай и побеждай)",
        "title": "Fix the Thesis Upfront & Limit to 1–2 Crisp Examples",
        "title_uk": "Фіксуй тезу на старті та підкріплюй 1–2 влучними прикладами",
        "principle": (
            "Persuasion collapses when speakers ramble without fixing a clear thesis "
            "or drown listeners in ten weak illustrations instead of 1–2 vivid, "
            "verifiable examples."
        ),
        "tactical_move": (
            "State a one-sentence thesis first and back it with at most two concrete "
            "data-backed examples."
        ),
        "counter_move": (
            "Trim redundant example lists during STE-100 compression so only the "
            "strongest proof survives."
        ),
        "wire_invariant": (
            "Cap compressed_wire claim length <= 20 words and prioritize top "
            "evidence-weighted illustration."
        ),
        "severity": "high",
        "tags": ("nepriakhin", "100-rules", "thesis", "examples", "practical_tip"),
    },
    {
        "rule_id": "COMM-037",
        "tradition": COMMUNICATION_SCIENCE_AXIOMS,
        "arena": "rhetoric_persuasion",
        "kind": "practical_tip",
        "author": "Олена Токмакова",
        "source_work": "Логіка та культура переконливого мовлення",
        "title": "Logic Over Rhetorical Cliche",
        "title_uk": "Логіка аргументу важливіша за мовні кліше (Токмакова)",
        "principle": (
            "Stock bureaucratic idioms, empty superlatives, and rhetorical cliches "
            "mask missing warrants and erode trust under scrutiny."
        ),
        "tactical_move": (
            "Replace vague cliches ('best-in-class', 'obviously seamless') with "
            "explicit premise-warrant-metric links."
        ),
        "counter_move": (
            "Strip filler cliches and require a concrete measurable delta for every "
            "evaluative adjective."
        ),
        "wire_invariant": (
            "Flag unsupported superlatives and hedge-cliches lacking numeric or "
            "verifiable data_ref."
        ),
        "severity": "medium",
        "tags": ("tokmakova", "logic-over-cliche", "clarity", "anti-fluff", "practical_tip"),
    },
    {
        "rule_id": "COMM-038",
        "tradition": COMMUNICATION_SCIENCE_AXIOMS,
        "arena": "rhetoric_persuasion",
        "kind": "theoretical_law",
        "author": "Nick Kolenda",
        "source_work": "Methods of Persuasion (Cognitive Fluency)",
        "title": "Processing Fluency Zone (65–71%) vs. Ease Illusion Law",
        "title_uk": "Зона когнітивної плавності (65–71%) та пастка ілюзії простоти",
        "principle": (
            "Moderate processing fluency (65–71% familiar structure paired with "
            "focused novelty) maximizes comprehension, whereas effortless smoothness "
            "alone induces an illusion of truth without verification."
        ),
        "tactical_move": (
            "Present unfamiliar technical trade-offs inside familiar schemas (Toulmin "
            "or MCDA tables) to preserve high comprehension."
        ),
        "counter_move": (
            "Audit overly slick prose for 'cognitive ease bias' where rhythmic style "
            "substitutes for empirical rigor."
        ),
        "wire_invariant": (
            "Keep wire framing uniform while requiring independent evidence_weight "
            "regardless of prose fluency."
        ),
        "severity": "medium",
        "tags": ("kolenda", "processing-fluency", "cognitive-ease", "persuasion", "theoretical_law"),
    },
    {
        "rule_id": "COMM-039",
        "tradition": COMMUNICATION_SCIENCE_AXIOMS,
        "arena": "group_deliberation",
        "kind": "practical_tip",
        "author": "Олена Кайдалова",
        "source_work": "Психологія конструктивних переговорів",
        "title": "Align Shared Wants Before Contesting Allocations",
        "title_uk": "Узгодження спільних інтересів перед суперечкою за позиції",
        "principle": (
            "Mapping mutually desired outcomes first reduces zero-sum defensiveness "
            "and reveals integrative options hidden behind rigid positional demands."
        ),
        "tactical_move": (
            "Identify shared safety, reliability, or cost constraints in Stage 1 "
            "before debating rival implementation options."
        ),
        "counter_move": (
            "Redirect positional deadlocks back to the shared underlying criteria "
            "agreed in Rules of the Road."
        ),
        "wire_invariant": (
            "Establish shared MCDA criteria weights before ranking competing options."
        ),
        "severity": "medium",
        "tags": ("kaydalova", "shared-wants", "integrative-negotiation", "practical_tip"),
    },
    {
        "rule_id": "COMM-040",
        "tradition": COMMUNICATION_SCIENCE_AXIOMS,
        "arena": "rhetoric_persuasion",
        "kind": "practical_tip",
        "author": "Heinz Lemmermann",
        "source_work": "Lehrbuch der Rhetorik / Schule der Debatte",
        "title": "Tempo Pace Control & Calm Terminal Close",
        "title_uk": "Контроль темпу й спокійне завершення дебатів (Леммерманн)",
        "principle": (
            "Deliberate tempo modulation prevents Gish-gallop escalation, and a calm, "
            "measured closing synthesis anchors audience retention far better than "
            "rushed polemic."
        ),
        "tactical_move": (
            "Deliver final rulings and minority reports in measured, non-combative "
            "declarative sentences summarizing open triggers."
        ),
        "counter_move": (
            "Refuse accelerated rapid-fire topic switching by slowing down to one "
            "claim per turn."
        ),
        "wire_invariant": (
            "Enforce bounded claim count per turn and calm declarative final_ruling "
            "formatting."
        ),
        "severity": "medium",
        "tags": ("lemmermann", "pace", "calm-close", "de-escalation", "practical_tip"),
    },
    {
        "rule_id": "COMM-041",
        "tradition": COMMUNICATION_SCIENCE_AXIOMS,
        "arena": "eristic_dialectic",
        "kind": "theoretical_law",
        "author": "Інститут філософії РАН (ІФ РАН)",
        "source_work": "Теорія аргументації та логіка наукового спору",
        "title": "Self-Refutation Rule (T Voids T = Fail)",
        "title_uk": "Правило самоспростування (якщо теза T скасовує T = провал)",
        "principle": (
            "A thesis T that logically or performatively invalidates its own "
            "conditions of truth or utterance ('no statement can be verified', 'all "
            "rules are meaningless') fails automatically by self-refutation."
        ),
        "tactical_move": (
            "Apply thesis T reflexively to T itself; if T voids T, enter an immediate "
            "self-refutation strike."
        ),
        "counter_move": (
            "Restrict universal negative claims to explicitly stratified meta-levels "
            "or bounded domains to avoid paradox."
        ),
        "wire_invariant": (
            "Reject performatively self-refuting theses at admission before Dung AF "
            "scoring."
        ),
        "severity": "critical",
        "tags": ("if-ran", "self-refutation", "performative-contradiction", "theoretical_law"),
    },
    {
        "rule_id": "COMM-042",
        "tradition": COMMUNICATION_SCIENCE_AXIOMS,
        "arena": "scientific_review",
        "kind": "standard",
        "author": "Велика українська енциклопедія (ВУЕ)",
        "source_work": "Методологічні стандарти ВУЕ: Пертинентність vs Релевантність",
        "title": "Pertinence != Relevance Standard (Contextual Need Fit)",
        "title_uk": "Пертинентність != релевантність: відповідність контекстуальній потребі",
        "principle": (
            "Lexical or formal relevance to keywords does not guarantee pertinence "
            "(actual pragmatic fit to the user's epistemic task, domain level, and "
            "canonical truth criteria)."
        ),
        "tactical_move": (
            "Evaluate cited evidence not merely for keyword overlap with the motion "
            "but for direct pertinence to the decision gate."
        ),
        "counter_move": (
            "Down-rank citation-stuffing turns that are keyword-relevant yet "
            "epistemically non-pertinent to the falsifier."
        ),
        "wire_invariant": (
            "Combine lexical thesis_similarity with task-pertinent evidence_ref and "
            "semantic_alignment checks."
        ),
        "severity": "high",
        "tags": ("vue", "pertinence", "relevance", "information-science", "standard"),
    },
    {
        "rule_id": "COMM-043",
        "tradition": COMMUNICATION_SCIENCE_AXIOMS,
        "arena": "scientific_review",
        "kind": "standard",
        "author": "Велика українська енциклопедія (ВУЕ)",
        "source_work": "Методологічні стандарти ВУЕ: 8-ознаковий стандарт і тріада",
        "title": "VUE 8-Trait Encyclopedic Standard & Verification Triad",
        "title_uk": "8-ознаковий стандарт ВУЕ та тріада верифікації (онтологія, хронологія, джерело)",
        "principle": (
            "Authoritative knowledge claims must satisfy 8 encyclopedic traits "
            "(accuracy, objectivity, concision, systemicity, neutrality, currency, "
            "terminological rigor, verifiability) and the triad: ontology, chronology, "
            "and primary source."
        ),
        "tactical_move": (
            "Verify every factual claim against ontological category, exact timeline, "
            "and authoritative primary citation."
        ),
        "counter_move": (
            "Quarantine unverified anachronisms, category errors, or secondary-blog "
            "hearsay from terminal rulings."
        ),
        "wire_invariant": (
            "Enforce primary source_ref, consistent timeline, and canonical domain "
            "terminology on scholarly assertions."
        ),
        "severity": "critical",
        "tags": ("vue", "8-traits", "triad", "encyclopedic-standard", "standard"),
    },
    {
        "rule_id": "COMM-044",
        "tradition": COMMUNICATION_SCIENCE_AXIOMS,
        "arena": "rhetoric_persuasion",
        "kind": "practical_tip",
        "author": "Костянтин Станіславський",
        "source_work": "Робота актора над собою (Психологічна пауза)",
        "title": "Psychological Pause & Subtext Weight Calibration",
        "title_uk": "Психологічна пауза та вага підтексту (Станіславський)",
        "principle": (
            "Strategic silence before or after a pivotal claim allows listeners to "
            "process its subtext and prevents reactive interruption loops."
        ),
        "tactical_move": (
            "Pause deliberately between concession/recap and core counter-claim so "
            "the contrast registers cleanly."
        ),
        "counter_move": (
            "Do not mistake rapid uninterrupted speaking volume for evidentiary "
            "strength."
        ),
        "wire_invariant": (
            "Separate recap acknowledgment from counter-claim boundary cleanly in "
            "multi-turn transcripts."
        ),
        "severity": "medium",
        "tags": ("stanislavsky", "pause", "subtext", "delivery", "practical_tip"),
    },
    {
        "rule_id": "COMM-045",
        "tradition": COMMUNICATION_SCIENCE_AXIOMS,
        "arena": "rhetoric_persuasion",
        "kind": "practical_tip",
        "author": "University of Minnesota (UMN)",
        "source_work": "Communication in the Real World (Ch. 5 & 11)",
        "title": "Low-Tone Vocal Authority & Measured Cadence",
        "title_uk": "Низький спокійний тон і виважений темп (UMN)",
        "principle": (
            "Lower vocal pitch, steady cadence, and non-defensive posture signal "
            "grounded authority and prevent emotional contagion during tense disputes."
        ),
        "tactical_move": (
            "Keep turn register calm, concise, and free of exclamation-driven "
            "escalation."
        ),
        "counter_move": (
            "Flag shrill, all-caps, or hyper-aroused rhetoric as emotional noise "
            "without factual weight."
        ),
        "wire_invariant": (
            "Normalize high-arousal rhetorical formatting before evaluating Dung "
            "evidence_weight."
        ),
        "severity": "medium",
        "tags": ("umn", "low-tone", "cadence", "vocal-authority", "practical_tip"),
    },
    {
        "rule_id": "COMM-046",
        "tradition": COMMUNICATION_SCIENCE_AXIOMS,
        "arena": "group_deliberation",
        "kind": "theoretical_law",
        "author": "Syn-yun (Mirror-Bias Calibration Model)",
        "source_work": "Синхронізація та дзеркальні когнітивні упередження",
        "title": "Mirror-Bias Calibration: Rapport != Epistemic Agreement",
        "title_uk": "Калібрування дзеркального упередження: рапорт != згода по суті",
        "principle": (
            "Mirroring an interlocutor's tone or phrasing builds affective rapport, "
            "but uncalibrated mirroring creates sycophantic bias that masks real "
            "analytical disagreement."
        ),
        "tactical_move": (
            "Pair empathetic rapport mirroring strictly with an explicit pivot marker "
            "('however', 'yet', 'data shows') when disagreement remains."
        ),
        "counter_move": (
            "Detect unpivoted mirroring via sycophancy_score and require explicit "
            "dissent registration."
        ),
        "wire_invariant": (
            "Enforce explicit pivot or falsifier when mirroring opponent phrasing so "
            "sycophancy_flag remains False."
        ),
        "severity": "high",
        "tags": ("syn-yun", "mirror-bias", "rapport", "anti-sycophancy", "theoretical_law"),
    },
    {
        "rule_id": "COMM-047",
        "tradition": COMMUNICATION_SCIENCE_AXIOMS,
        "arena": "group_deliberation",
        "kind": "mechanic",
        "author": "Rostra Communication-Science Engine",
        "source_work": "Code-Alignment & Semantic Barrier Check (Avramenko / Kravchuk)",
        "title": "Code-Alignment & Semantic Barrier Pinning Mechanic",
        "title_uk": "Механіка узгодження коду та блокування семантичного бар'єра",
        "principle": (
            "Pinning canonical domain terms from the motion prior to cross-examination "
            "prevents phantom disputes caused by lexical drift or undefined jargon."
        ),
        "tactical_move": (
            "Lock pinned_motion_terms in Rules of the Road and verify term coverage "
            "across subsequent cross-exam and rebuttal turns."
        ),
        "counter_move": (
            "Flag unaligned off-motion jargon or covert term redefinition as a "
            "semantic barrier defect."
        ),
        "wire_invariant": (
            "Populate rules_of_the_road.pinned_motion_terms and attach "
            "audit.semantic_alignment to arena turns."
        ),
        "severity": "high",
        "tags": ("code-alignment", "semantic-barrier", "pinning", "mechanic"),
    },
    {
        "rule_id": "COMM-048",
        "tradition": COMMUNICATION_SCIENCE_AXIOMS,
        "arena": "group_deliberation",
        "kind": "mechanic",
        "author": "Rostra Communication-Science Engine",
        "source_work": "No-Coercion / Adult-to-Adult Filter (Buber / Povarnin)",
        "title": "No-Coercion / Adult-to-Adult Ultimatum Filter Mechanic",
        "title_uk": "Фільтр відсутності примусу (Adult-to-Adult) проти ультиматумів",
        "principle": (
            "Automated floor guard scanning openings, pre-commits, and turns for "
            "coercive ultimatums, intimidation, or stick-arguments (ad baculum)."
        ),
        "tactical_move": (
            "Require every proposal and challenge to rely on falsifiable evidence and "
            "reversibility rather than forced-compliance threats."
        ),
        "counter_move": (
            "Reject coercive turns immediately with Point of Order citing COMM-003 "
            "and COMM-031."
        ),
        "wire_invariant": (
            "Set coercion_flag=True, adult_to_adult_valid=False, passed=False whenever "
            "stick-argument markers match."
        ),
        "severity": "critical",
        "tags": ("no-coercion", "adult-to-adult", "stick-argument", "filter", "mechanic"),
    },
)
