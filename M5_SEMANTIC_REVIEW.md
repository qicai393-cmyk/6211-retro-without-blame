# M5 semantic follow-up for PR 5

Status: **Hold merge.** The live rerun passed structural validation and the three focal cases. Other semantic issues remain. M6 review pending.
The previous raw files remain unchanged. No cross-model equivalence claim.

## What changed

- Discussion: the release checklist change with two tasks needing rework asks "When did the release checklist change, and which two tasks needed rework?" Completion disputes retain a separate handoff question. Neither depends on a feedback ID.
- R1/R4: for selected checklist changes and qualified reports, the M5 adapter asks for a separate verbatim point and rejects wording changes before storage. Impressions marked "seemed" cannot be tagged as facts. Mixed summaries receive a limited causal phrase check. This can reject valid paraphrases and cannot establish semantic equivalence. Review titles, summaries, grouping and tags manually. The M6 prompt file and schema are unchanged.
- FB25: the archived "resulting in" point fails. The positive test uses the original two sentences, preserving two steps, old order and previous sequence.
- FB08: the archived point fails. The positive test preserves "seemed", "a few" and "occasionally" and uses opinion_or_incomplete_info.
- FB15: existing protected-impact tests retained. No new live result claimed.

## Offline verification

92 tests passed (68 backend, 18 integration and app, 6 M4). The new regression tests read archived model output, then modify copies in memory as positive controls. Streamlit AppTest verified the rendered FB01 question. No new browser screenshot is claimed.

M2 manual mode, 15 reports across six scenarios: preserved IDs and impacts, kept timing questions, grouped the Monday access reports without a redundant question, kept checklist accounts separate and unverified, left review identity open, anonymized the supplied handoff allegation, and retained the differing board view. These are offline checks, not live model scores.

From the project root with dependencies installed:

    python -m unittest discover -s M5_backend/tests
    python -m unittest test_m5_semantics test_acceptance test_flow M1_action_board.test_m4_handoff M1_action_board.test_m5_integration
    cd M4_review
    python -m unittest test_m4

Archived M6 replay: tuning 7 themes, blind 5 themes, zero structural warnings. This replay uses the structural validator only.

## Live rerun of ea2885f

The local launcher saved both synthetic runs in live mode. These are parsed responses, not HTTP transcripts. The configured model is gemini-3.1-flash-lite. No independent provider attestation is included.

| Run | IDs | Themes | Warnings | Evidence |
| --- | --- | --- | --- | --- |
| Tuning | FB01-FB15 | 7 | 0 | [Result](evidence/M5/live_ea2885f_tuning.json) |
| Blind | FB22-FB29 | 5 | 0 | [Result](evidence/M5/live_ea2885f_blind.json) |

The validator reproduced both saved drafts. Each ID occurs once at theme level. All themes are pending. M5 source comparison, subject to M6 review:

- FB08 preserves "seemed", "a few" and "occasionally" with the opinion tag. FB15 preserves the rollout delay and unspecified cause without the identifying context. FB25 repeats both original sentences in the summary and point without adding causality.
- Blind T04, FB26 fails R4. "causing" links two separate statements. Keep the account attribution and the two original sentences. FB27 retains "appeared" but drops the explicit exclusion of sign-off order.
- Tuning T01 introduces "estimation accuracy", which the reports do not establish. Tuning T03 states a causal explanation using "caused". Blind T01 and T05 use "preventing" and "complicating". Refer these summaries to M6 under R1/R4.
- Review R2 for FB05/09 and FB06/10. Multiple accounts are mentioned but identical wording is not explicit. Check whether FB23 and FB24 belong in one theme. No assertion of cross-model equivalence.

## After the live run

The adapter now screens English summaries and points across all themes for selected causal and evaluative phrases outside verbatim linked source sentences. It rejects the five flagged themes on replay before saving a draft. This conservative wording check can reject valid paraphrases and miss other inferences. It does not silently edit evidence or prove semantic fidelity. The new guard has not been run live. Retain these files and use a separate output location for future runs.

