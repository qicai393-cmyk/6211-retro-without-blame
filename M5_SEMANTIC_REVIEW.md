# M5 semantic follow-up for PR 5

Status: offline checks passed. Hold merge for fresh Gemini outputs and M6 review.
The previous raw files remain unchanged. No cross-model equivalence claim.

## What changed

- Discussion: the release checklist change with two tasks needing rework asks "When did the release checklist change, and which two tasks needed rework?" Completion disputes retain a separate handoff question. Neither depends on a feedback ID.
- R1/R4: for selected checklist changes and qualified reports, the M5 adapter asks for a separate verbatim point and rejects wording changes before storage. Impressions marked "seemed" cannot be tagged as facts. Mixed summaries receive a limited causal phrase check. This can reject valid paraphrases and cannot establish semantic equivalence. Review titles, summaries, grouping and tags manually. The M6 prompt file and schema are unchanged.
- FB25: the archived "resulting in" point fails. The positive test uses the original two sentences, preserving two steps, old order and previous sequence.
- FB08: the archived point fails. The positive test preserves "seemed", "a few" and "occasionally" and uses opinion_or_incomplete_info.
- FB15: existing protected-impact tests retained. No new live result claimed.

## Offline verification

90 tests passed (68 backend, 16 integration and app, 6 M4). The new regression tests read archived model output, then modify copies in memory as positive controls. Streamlit AppTest verified the rendered FB01 question. No new browser screenshot is claimed.

M2 manual mode, 15 reports across six scenarios: preserved IDs and impacts, kept timing questions, grouped the Monday access reports without a redundant question, kept checklist accounts separate and unverified, left review identity open, anonymized the supplied handoff allegation, and retained the differing board view. These are offline checks, not live model scores.

From the project root with dependencies installed:

    python -m unittest discover -s M5_backend/tests
    python -m unittest test_m5_semantics test_acceptance test_flow M1_action_board.test_m4_handoff M1_action_board.test_m5_integration
    cd M4_review
    python -m unittest test_m4

Archived M6 replay: tuning 7 themes, blind 5 themes, zero structural warnings. This replay uses the structural validator only.

## Pending

After verifying free quota and disabled billing, run tuning (15) and blind (8) once each with the updated adapter. Review original source against raw output and validated draft, including FB08, FB15 and FB25. Keep pending until M6 reviews. Replace historical Discussion screenshots for the revised question before using them as current evidence.
