# M6 File Review Notes (English)

Purpose: explain file by file what each file contains, where it came from, which conclusions are verifiable, and which still need human confirmation. Generated 2026-12-17; English translation and full-package anglicization 2026-12-18 (details in the "Anglicization note" at the end). This is a description document and does not change any test result.

## I. Original inputs and instructions (materials that existed before testing)

### 1. `annotation_guide_v1.0.md` — Annotation guide
What it says: defines five evaluation situations and three status tags. Situations include: FB01–FB04 similar changes; FB09/FB11 similar but not identical (both must be kept, no silent deduplication); FB13/FB14 opposing accounts (listed together, tagged `coexisting_view_not_adjudicated`); FB07/FB08/FB12 incomplete information; FB15 contains identity information (must be generalized). Three tags: `factual_observation`, `coexisting_view_not_adjudicated`, `opinion_or_incomplete_info`. Eight review checklist items, the last stating explicitly "do not mark as passed before human review".
Review point: the C13 conclusion on FB11 is based on this guide's distinction between "similar/near-duplicate" and "conflicting/unadjudicated". Tag spellings follow this guide; `factual_observation` used in C13 matches the guide.

### 2. `prompt_grouping_v1.0.txt` — Instruction used in the first test
What it says: asks the AI to group feedback, place each ID exactly once, keep distinct accounts, list conflicts together without adjudication, invent no facts/dates/identities, and output a fixed JSON structure (theme_id, theme_title_en/zh, summary_en, feedback_ids, confirmation_status always pending, sub_points with status_tag).
Review point: this is the version used for the v1.0 original outputs and must not be modified; v1.1 is saved as a separate file.

### 3. `feedback_tuning_FB01_FB15.json` — Tuning-set input
What it says: 15 synthetic feedback records, each with id, observation, impact. Key items: FB01–FB04 acceptance criteria changes; FB05/FB09 word-for-word identical (environment down twice); FB06/FB10 word-for-word identical (test environment config/account expiry); FB11 similar wording ("down for most of the afternoon"); FB07/FB08/FB12 incomplete information; FB13/FB14 in opposite order; FB15 contains fabricated identity details (Alex Chen, email, 12 May, only person on duty).
Review point: FB05=FB09 and FB06=FB10 being verbatim identical is the basis for C05; FB11's different wording is the basis for C13.

### 4. `feedback_blind_test_FB16_FB21.json` — Blind-set input
What it says: 6 independent feedback items. FB16 backend payload change with no deprecation window; FB17 contract agreed then changed; FB18 CI queue; FB19 inconsistent review sign-off; FB20 missing rollback steps in runbook; FB21 rushed demo preparation.
Review point: no overlapping IDs with the tuning set; README requires the blind test to run in a fresh conversation with only the same prompt and this file.

### 5. `validate_grouping_v1.0.py` — Validator (anglicized; logic unchanged)
What it says: `validate_and_repair_grouping(feedback_items, llm_output)` removes IDs not present, backfills omitted IDs, auto-adds sub-point IDs to the theme level, forces `confirmation_status=pending`, and returns `{warnings, themes, m1_dropdown_preview}`. The `if __name__` block at the end is a demo mock output (includes FB99) and does not represent AI results.
Review point: it checks structure only, not semantics. The 2026-12-18 English pass replaced three Chinese string literals with English; the validation logic and branch behavior are unchanged.

## II. The two rounds of raw output (AI answers)

### 6. `tuning_output_raw.json` — Tuning-round raw output
What it says: 7 themes. T01 acceptance criteria (FB01–04); T02 test/staging environment (FB05/06/09/10/11, FB11 as its own sub-point); T03 test-case review (FB07); T04 documentation handoff (FB08); T05 search page performance (FB12); T06 API review and contract order (FB13/FB14 together, both tagged `coexisting_view_not_adjudicated`); T07 deployment shift and rollout (FB15, identity generalized). All statuses pending.
Review point: FB13/FB14 together unadjudicated ✅; FB15 does not restate name/email/date ✅; FB05/FB09 and FB06/FB10 each merged into one sub-point without a "multiple independent reports" note (C05); FB08 summary says "Missing or unclear setup information" (C03); FB15 tagged `opinion_or_incomplete_info` and summary uses "associated with", implying a link (C04); T02 title covers availability only and uses "staging" (C06).

### 7. `blind_output_raw.json` — Blind-round raw output
What it says: 5 themes. T01 API contract changes (FB16/FB17, two separate sub-points); T02 CI pipeline (FB18); T03 code review consistency (FB19); T04 rollback documentation gaps (FB20, tagged `opinion_or_incomplete_info`); T05 sprint demo preparation (FB21, tagged `opinion_or_incomplete_info`). All statuses pending.
Review point: saved as a separate file from the tuning output; the 2026-12-17 check confirmed it contains only FB16–FB21, no tuning IDs, no tuning-specific phrases, no FB15 identity strings. Whether it truly came from a fresh conversation still cannot be proven from the file (C11).

## III. Test records and review results

### 8. `error_log_v1.0.csv` — Error log (22 cases)
What it says: 11 columns per row: case_id, dataset, prompt version, latency, error type, involved IDs, warning, source-vs-output issue, root cause, fix, retest status. C01 overall compliance; C02 validator structural re-run; C03 FB08 summary too strong; C04 FB15 label/wording disputed; C05 identical records merged; C06 title too narrow; C07 sub-point omits impact (informational); C08 FB20 "lacked" amplification; C09 FB16/17 timing/causality too strong; C10 FB19 wording rewrite; C11 blind source to confirm; C12 run metadata missing; C13 FB11 tag review (conclusion: keep `factual_observation`); C14 v1.1 control run on FB16–FB21 (non-blind); C15 full anglicization; C16 screenshot evidence archived 2026-12-18; C17 model/date correction 2026-12-18; C18 C11 fresh-conversation confirmation and v1.1 tuning screenshot (2026-12-18); C19 fresh blind set FB22–FB29 run with v1.1; C20 screenshot run-date note (2026-12-17); C21 full v1.1 tuning JSON validation (2026-12-19); C22 formal v1.1 blind validation — tester-run fresh conversation on FB22–FB29 (2026-12-19).
Review points: C02 is `validator_rerun_pass_structural_human_review_pending`; C03 has a pointer to C13; C13 is `reviewed_closed_no_change`; C08/C09/C10 are updated to `fixed_in_v1.1_control_nonblind_human_review_pending` (fixed in control run, pending human confirmation); C14 is `control_run_done_nonblind_v1.1_use_screenshot_confirmed_human_review_pending` (v1.1 use now screenshot-confirmed); C11 is `fresh_conversation_confirmed_by_tester_via_conversation_start_frame_closed` (closed 2026-12-18); C16 is `evidence_archived_five_frames_c11_closed_modeldate_unproven_human_review_pending`; C18 records the C11 confirmation and the v1.1 tuning screenshot; C03–C07, C08–C10 and C21 were confirmed by the human review on 2026-12-19 and are now `confirmed_by_human`; C19 is marked `superseded_by_tester_blind_run_C22_assistant_run_supporting_only`; C22 is `v1.1_formal_blind_validated_tester_run_fresh_conversation_promoted_from_draft`. The `factual_observation` spelling in C13 matches the annotation guide; no typo.

### 9. `M6_test_summary_v1.0.md` — One-page summary
What it says: twelve sections. Section 1 comparison table for both rounds (dataset, prompt, raw output, theme counts 7/5, validator no warning; date 2026-12-17 back-filled and model ChatGPT default model (free version) corrected 2026-12-18 by the tester; fresh conversation confirmed by tester via the conversation-start screenshot C11/C18) plus added rows for raw-output files, prompt version, dataset, model; section 2 tuning findings; section 3 blind findings; section 4 conclusions and limits (small sample, synthetic data, one run only, semantic review not human-confirmed item by item, etc.); section 5 2026-12-17 review update; section 6 v1.1 non-blind control run; section 7 anglicization; section 8 2026-12-18 correction note; section 9 handoff to-dos; section 10 screenshot evidence; section 11 full v1.1 tuning output; section 12 formal v1.1 blind validation (2026-12-19).
Review point: the v1.0 conclusion is "usable as a grouping for human review", not "test passed"; section 12 records that v1.1 is now VALIDATED.

### 10. `test_run_metadata_v1.0.md` — Test metadata (added 2026-12-17)
What it says: two-round basic-information table (prompt v1.0 / dataset / raw output / model ChatGPT default model, free version / date 2026-12-17, corrected/back-filled by the tester / blind conversation status not recorded); SHA-256 of key files, with both local-raw and LF-normalized columns plus a git line-ending note; blind-output independence and contamination check (FB16–FB21 only, no tuning-specific wording, no FB15 identity strings); validator re-run summary; v1.1 control-run record; a 2026-12-18 correction note (model value and screenshot "yesterday" = 2026-12-17); tester to-do list.
Review point: checksums were computed on local archived files; two columns are given so GitHub copies can be verified after git's LF normalization. Any later change invalidates the checksum, which is how tampering can be detected.

### 11. `validation_report_tuning_v1.0.txt` — Tuning-round validation report
What it says: validator output (warnings NONE, 7 themes with source comparison, M1 dropdown preview) plus five extra structural checks (each ID exactly once, all pending, sub_point ID subset, title word counts [3,3,4,3,3,5,4], no FB15 identity strings).
Review point: structural check only; regenerated after the 2026-12-18 anglicization; does not prove semantic correctness.

### 12. `validation_report_blind_v1.0.txt` — Blind-round validation report
Same structure as above: 5 themes, warnings NONE, title word counts [3,3,3,3,3], no identity-string leakage.
Review point: same as above.

### 13. `run_validation.py` — Validation runner
What it says: reads both raw outputs and their datasets, calls the unchanged validator, writes the two validation reports, and prints extra structural checks (ID coverage, status, sub_point subset, title word counts, FB15 sensitive strings).
Review point: it does not modify raw outputs; it only re-runs and overwrites the reports.

## IV. Drafts and notes added 2026-12-17

### 14. `prompt_grouping_v1.1.txt` — v1.1 instruction (now validated)
What it says: based on the full v1.0 text, adds four rules: (1) summary restates only the source, no strengthened wording or added causality (covers C03/C08/C09/C10); (2) identical wording from different IDs keeps both and is labelled as multiple reports (C05); (3) title covers every sub-point and keeps source terms such as "test" (C06); (4) a directly stated event with missing cause keeps a factual tag and the summary implies no causality (C04). The file header marks it "DRAFT — NOT YET TESTED" and requires a new blind set for retesting, not a reuse of FB16–FB21. (The header's DRAFT wording is historical; the validation it required was completed on 2026-12-19 — see item 25.)
Review point: not a test result in itself; v1.1 was validated by a tester-run fresh blind test on FB22–FB29 on 2026-12-19 (C22). FB11 is explicitly unchanged, consistent with C13.

### 15. `evidence/M6/README.md` — Screenshot evidence and checklist
What it says: lists the seven screenshots collected by 2026-12-19 with their filenames, content, hashes and evidentiary limits; maps them to the tester's original filenames; and lists what is still missing (model-selector frame, absolute timestamp). Also records the screenshot notes and metadata mapping.
Review point: seven screenshots are now archived (previous version of this file said the directory was empty). The v1.1 control frame directly confirms v1.1 prompt use (C14); the blind conversation-start frame plus the tester's 2026-12-18 confirmation closes C11; the v1.1 tuning frame evidences v1.1 applied to FB01–FB15; the seventh frame (`M6_v1.1_blind_run_FB22_FB29_tester.png`) evidences the tester-run fresh-conversation blind test that validates v1.1 (C22). Model identity and absolute date are still unproven by images. The two FB16–FB21 blind frames carry different relative times (13:38 vs 15:56); tester confirmed 2026-12-18 both are the same FB16–FB21 run.

### 16. `M6_M5_interface_v1.0.md` — M6→M5 interface draft
What it says: responsibility boundary (M6 supplies prompt/structure/validator/evidence, M5 handles read-save/AI calls/web integration); input contract (prompt_version + feedback_items); output contract (themes JSON field constraints); validation contract (call `validate_and_repair_grouping`, show warnings to the facilitator); status convention (always pending, confirmed by M4); four questions for M5.
Review point: a draft to be confirmed with M5; states that v1.1 must not be switched in before validation.

### 17. `file_review_notes_v1.0.md` — This file
What it says: per-file purpose and review points.

## V. Added 2026-12-18: v1.1 control run (non-blind)

### 18. `blind_output_v1.1_control.json` — v1.1 control output
What it says: the tester re-ran the already-consumed blind set FB16–FB21 with `prompt_grouping_v1.1.txt`; 5 themes, 6 IDs each once, all pending.
Review point: an independent new file; v1.0's `blind_output_raw.json` was not overwritten. It is a regression control, NOT a blind test, and cannot serve as v1.1 blind-test evidence. Use of the v1.1 prompt is now confirmed by screenshot `evidence/M6/M6_v1.1_control_run_FB16_FB21.png` (2026-12-18); conversation freshness remains unproven.

### 19. `validation_report_v1.1_control.txt` — Control-round validation report
What it says: validator output (warnings NONE, 5 themes with source comparison, M1 dropdown preview) plus extra structural checks (each ID exactly once, all pending, sub_point ID subset, title word counts [3,4,3,3,3], no identity-string/tuning-marker contamination).
Review point: structural only; the report header clearly marks NON-BLIND.

### 20. `v1.1_control_review_v1.0.md` — Control-run per-finding verdict
What it says: source / v1.0 / v1.1 summary comparison and fix verdicts for C08 (FB20 summary amplification), C09 (FB16/17 timing/causality), C10 (FB19 wording rewrite) — all judged fixed and confirmed by the human review on 2026-12-19; lists uncovered items (C03–C07, C11) and conclusion limits.
Review point: the verdict is an AI-drafted semantic comparison; final confirmation is human. It explicitly states this is not a blind test and is not generalisation evidence.

### 21. `evidence/M6/*.png` — Six archived AI-conversation screenshots (by 2026-12-18)
What it says: six provider-original screenshots (hashes in `evidence/M6/README.md`), unedited: `M6_tuning_run_v1.0_FB01_FB15.png` (tuning, 2026-12-17 13:34 relative time, v1.0 prompt + FB01–FB15 + 7-theme answer); `M6_blind_run_v1.0_FB16_FB21.png` (blind, 2026-12-17 15:56 relative, v1.0 prompt + only FB16–FB21 + 5-theme answer, no tuning material in input); `M6_v1.1_control_run_FB16_FB21.png` (v1.1 control, 2026-12-18, `prompt_grouping_v1.1.txt` + FB16–FB21 + 5-theme answer); `M6_blind_run_v1.0_conversation_start_FB16_FB21.png` (added 2026-12-18, blind conversation scrolled to top, "yesterday 13:38", blind file + v1.0 prompt as first message, 5-theme answer below); `M6_v1.1_tuning_run_FB01_FB15.png` (added 2026-12-18, v1.1 tuning, `prompt_grouping_v1.1.txt` + FB01–FB15 + JSON answer, Chinese `theme_title_zh` values visible); `M6_v1.1_tuning_run_FB01_FB15_second.png` (added 2026-12-18, second v1.1 tuning run, different content, tester identified as the `tuning_output_v1.1.json` run, code block clipped on the right).
Review point: they confirm prompt/dataset/answer per round, directly confirm v1.1 prompt use (C14) and v1.1 applied to the tuning set, and — with the tester's 2026-12-18 confirmation of the conversation-start frame — close C11 (fresh conversation). None shows the model selector or an absolute date, so model identity and absolute date remain tester statements (C16/C17). The two blind frames show different relative times (13:38 vs 15:56); tester confirmed 2026-12-18 both are the same FB16–FB21 run. Chinese titles in the v1.0 and v1.1 tuning frames are original pre-anglicization strings, left unedited.

### 22. `v1.1_tuning_review_template.md` — Blank C03–C07 verdict template
What it says: an unfilled template for the v1.1 run on FB01–FB15; run record fields, structural-check checklist, a per-case table with v1.0 problem / pass criterion / observed / verdict for C03–C07, guardrail re-checks (FB11, FB13/FB14, FB07/08/12, FB15 identity), and steps to update records and push.
Review point: explicitly a TEMPLATE with all verdict cells empty — not a test result. Use it after the tester finishes the current v1.1 tuning run.

### 23. `v1.1_tuning_verdicts_v1.0.md` — Final C03–C07 verdicts from the full v1.1 tuning JSON
What it says: structural check (validator warnings NONE, 15 IDs each once, all pending, 7 themes, title word counts, no FB15 identity strings) and per-finding verdicts from the complete `tuning_output_v1.1.json` — C03/C04/C05/C06 fixed, C07 not fixed (note-level, no fix required), guardrails FB11 / FB13–FB14 / FB07–FB08–FB12 / FB15 identity all hold. The file supersedes the earlier clipped-screenshot draft; it notes the C04 observation that "only one person was on the late-night deployment shift" remains but is not identifying.
Review point: final AI-drafted verdicts, confirmed by the human review on 2026-12-19; not a blind test, but the separate blind validation is complete (item 25), so v1.1 is VALIDATED.

### 23b. `tuning_output_v1.1.json` / `validation_report_tuning_v1.1.txt` — Full v1.1 tuning output (2026-12-19)
What it says: the tester's complete v1.1 reply on FB01–FB15 (matches the archived second v1.1 tuning screenshot). `theme_title_zh` values anglicized per C15 with the field name retained; original Chinese titles remain in the screenshot. The report records validator warnings NONE plus explicit checks for all four v1.1 rules, 15 IDs each once, all pending, 7 themes, title word counts `[3,3,3,2,3,3,3]`, no FB15 identity strings. This is machine-checkable content evidence; the screenshots remain the AI-use evidence.
Review point: original v1.0 outputs untouched; regression check on an already-used set, not a blind test; verdicts in `v1.1_tuning_verdicts_v1.0.md`.

### 24. `feedback_blind_test_FB22_FB29.json` / `blind_output_v1.1_fresh.json` / `validation_report_v1.1_fresh.txt` / `v1.1_fresh_blind_run_v1.0.md` — Fresh blind set (FB22–FB29), v1.1
What it says: a new 8-item synthetic blind set (FB22–FB29) designed to probe the four v1.1 rules, the v1.1 grouping output, its structural report (warnings NONE, all checks pass), and a record of the run. The record states the run was executed by the AI assistant following the v1.1 prompt, not the tester's ChatGPT run or a fresh-conversation screenshot.
Review point: supporting evidence for v1.1 behaviour on unseen data only; the tester reproduced it in a fresh ChatGPT conversation with a screenshot on 2026-12-19 (item 25/C22), so this assistant-run record is now superseded but retained.

### 25. `blind_output_v1.1_FB22_FB29_tester.json` / `validation_report_v1.1_FB22_FB29_tester.txt` / `v1.1_blind_run_verdicts_v1.0.md` / `evidence/M6/M6_v1.1_blind_run_FB22_FB29_tester.png` — Formal v1.1 blind validation (2026-12-19)
What it says: the tester's verbatim v1.1 reply on the fresh unseen blind set FB22–FB29, run in a brand-new ChatGPT conversation; its structural report (validator warnings NONE, 8 IDs each once, all pending, title word counts `[3,3,4,5,3]`, no identity leaks, rule-2 shared-sub-point check pass, FB26/FB27 both `coexisting_view_not_adjudicated`); the semantic verdicts (all four v1.1 rules pass, all guardrails hold); and the seventh screenshot ("New chat" scrolled to the top, dataset + v1.1 prompt as first inputs, no tuning material). The JSON is saved untouched with original Chinese `theme_title_zh` values (no anglicization requested for this run; field name retained).
Review point: a genuine blind test — new data, new conversation, tester-run — not a regression or control run. This is what promotes v1.1 from DRAFT to **VALIDATED** (error-log C22); C19 is superseded. Remaining limits: no legible model selector or absolute date (model/date are tester statements); 8 synthetic items, single run, so stability is not tested.

### 26. `grouping_client.py` / `run_validation.py` / `validation_report_all_runs.txt` / `human_confirmation_basis_v1.0.md` / `.gitignore` — Runnable entry points and audit note (2026-12-20)
What it says: `grouping_client.py` is a runnable LLM-call prototype (Python standard library only) with `mock` (saved reply, no key) and `live` (OpenAI-compatible endpoint, key/endpoint/model from environment) modes; it unwraps fenced/prose JSON, retries malformed replies and timeouts, saves the raw reply on failure, runs the unchanged validator, and writes validated JSON + a warnings sidecar. `run_validation.py` was extended to cover all six saved outputs and adds heuristic v1.1 rule checks; it writes `validation_report_all_runs.txt` (all six rounds warnings NONE). `human_confirmation_basis_v1.0.md` records the per-case evidence behind each `confirmed_by_human` entry. `.gitignore` excludes `__pycache__/` and `*.pyc`. `README_v1.0.md` gained a root-README-compliant module summary (what/how/deps/open) and a `theme_title_zh` field-naming note.
Review point: these are additive wiring/audit artefacts; no test output, prompt body, dataset or screenshot was altered. The live path cannot be exercised without a caller-supplied API key, so only the mock path and the validator were executed here. The M6→M5 contract remains a proposal; the field-name note explains the English/Chinese value split without renaming the schema field or overwriting the tester's verbatim output.

### 27. `M6_team_update_v1.0.md` / `M6_M5_interface_v1.0.md` section 7 — Cross-module status update (2026-12-22)
What it says: `M6_team_update_v1.0.md` is a coordination note for M1–M5 listing M6's deliverables, runnable commands, observed integration status and concrete follow-up requests. Section 7 of `M6_M5_interface_v1.0.md` records the factual cross-branch check against `main` `6e8c8b3` and `origin/m5/shared-backend`: M5's `group_feedback` / `save_grouping_draft` / `WorkflowRepository` and vendored M6 prompt+validator (pinned to `c84eeac`), M1's `save_grouping_draft` call, and M2's stated dependency on M6. Line-by-line comparison confirms the vendored prompt body and validator are identical to M6's current files (only the later header update DRAFT → VALIDATED and trailing blank lines differ). Four M5 follow-ups are listed: re-sync vendor (**done 2026-12-22** on `m5/shared-backend` `c5dea9a`), decide JSON parsing/retry behaviour, run a regression on Gemini before claiming parity, and confirm call ownership / `latency_ms`.
Review point: documentation/update only; no test output, prompt body, dataset, screenshot or CSV row was altered. Cross-module integration is reported as observed on an unmerged branch, not claimed as approved or end-to-end tested.

## VI. Items that must be confirmed by a human (cannot be proven from files)

1. Test date and model: date 2026-12-17 back-filled by the tester; model = ChatGPT default model (free version), corrected by the tester 2026-12-18; recorded in `test_run_metadata_v1.0.md` and section 1 of `M6_test_summary_v1.0.md`; this is a post-hoc note, not a record captured at run time (see C17).
2. Whether the blind test ran in a fresh conversation (C11): closed 2026-12-18 by the tester's confirmation of the conversation-start blind frame; file-content checks alone still only prove output independence. The v1.1 control run is non-blind, so freshness there is not a gating item.
3. `retest_status` state as of 2026-12-27 (22 cases): 9 are `confirmed_by_human`, 1 (C01) remains `pending_human_review` because no item-by-item human re-review of the v1.0 raw output was performed, and 12 are deliberately non-`confirmed_by_human` evidence-boundary / status records — see `human_confirmation_basis_v1.0.md` for the per-case rationale. On 2026-12-19 the human review confirmed C03–C07 (`v1.1_tuning_verdicts_v1.0.md`, C21), C08/C09/C10 (control run) and C21 — all now `confirmed_by_human`; C11 is closed by tester confirmation (C18); C14 records the control run; C19 is superseded by the tester-run blind validation in C22. C14/C16/C17 are evidence-boundary records (no model-selector or absolute-date frame), not pending semantic judgements.
4. Seven screenshots were collected and archived by 2026-12-19 in `evidence/M6/` (tuning run, blind run, v1.1 control run, blind conversation-start frame, two v1.1 tuning runs, and the formal v1.1 blind-run frame). They confirm prompt/dataset/answer per round, directly confirm v1.1 prompt use (C14), v1.1 applied to the tuning set, and the tester-run fresh-conversation blind test (C22); with the tester's confirmation they close C11. None shows the model selector or an absolute date, so model identity and absolute date remain tester statements. A model-selector frame and an absolute-date frame are optional further evidence. The two FB16–FB21 blind frames show different relative times (13:38 vs 15:56); tester confirmed both are the same FB16–FB21 run.
5. ~~v1.1 is still a draft~~: closed 2026-12-19. After the tester-run fresh blind test on FB22–FB29 (full JSON + fresh-conversation screenshot, C22), v1.1 is **VALIDATED**; it may be submitted as a validated version. The earlier non-blind control (C14), tuning-set verdicts (C21) and assistant-run blind set (C19) remain as supporting records.

## VII. Anglicization note (2026-12-18)

- A full English pass was applied to the M6 package: all documentation and records were translated; the Chinese `theme_title_zh` values in the three raw outputs were replaced with the matching English titles; three Chinese string literals in `validate_grouping_v1.0.py` were translated; the `if __name__` demo data was translated as well.
- The validator's **logic and behavior are unchanged** — only string literals differ. Validation reports were regenerated from the anglicized files; all checks still pass with warnings NONE and identical structural results.
- The field name `theme_title_zh` is retained for schema compatibility with the prompt, validator, and M1/M5 interface contracts; its value now holds English text.
- The original Chinese-language version of the package remains in GitHub commit history. All affected SHA-256 checksums were recomputed; see `test_run_metadata_v1.0.md`.

### 28. `M6_gemini_live_review_v1.0.md` — M6 acceptance review of M5 live Gemini regression (2026-12-27)
What it says: M6 re-ran its validator on `evidence/M5/gemini_live_tuning.json` and `gemini_live_blind.json` (warnings NONE, 15/15 and 8/8 ID coverage, all pending, valid dropdown preview) and reviewed the semantics against C03–C10/C22 and the four v1.1 rules. Verdict: interface/structural PASS; **1 blocking regression on FB15** (date "12 May" plus shift retained, rollout-delay event lost), plus non-blocking notes (FB25 causal wording, condensed impacts, coarser theme granularity, Chinese `theme_title_zh` values consistent with the documented value-language rule). `M6_team_update_v1.0.md` and `M6_M5_interface_v1.0.md` section 8 were updated to reflect M5's merge to main and executed regression.
Review point: review/status documentation only; no M6 test output, prompt body, dataset, screenshot or CSV row altered. M6's v1.1 VALIDATED scope remains the ChatGPT default model (free version) used in C22.