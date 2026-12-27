# M6 Grouping Test Summary (prompt v1.0, first round)

Status: **v1.0 first-round conclusion usable as a grouping for human review; v1.1 VALIDATED (2026-12-19) after a tester-run fresh blind test on FB22–FB29**. The v1.0 semantic review was AI-drafted; the v1.1 blind verdicts are recorded in `v1.1_blind_run_verdicts_v1.0.md` (error-log C22). See section 12. **2026-12-27 update:** M5 merged its integrated backend to `main` and ran live Gemini regressions on FB01–FB15 / FB22–FB29; M6's review (`M6_gemini_live_review_v1.0.md`) confirms interface/structural parity but flags one blocking FB15 privacy/faithfulness regression, so cross-model semantic equivalence is not claimed.

## 1. Test record

| Item | Tuning test | Blind test |
|---|---|---|
| Dataset | `feedback_tuning_FB01_FB15.json` (15 items) | `feedback_blind_test_FB16_FB21.json` (6 items) |
| Prompt | `prompt_grouping_v1.0.txt` (unmodified) | Same version (unmodified) |
| Raw output | `tuning_output_raw.json` | `blind_output_raw.json` |
| Themes produced | 7 | 5 |
| Validator | run, no warning (`validation_report_tuning_v1.0.txt`) | run, no warning (`validation_report_blind_v1.0.txt`) |
| Test date | 2026-12-17 (back-filled by tester) | 2026-12-17 (back-filled by tester) |
| Model / version | ChatGPT default model (free version) (corrected by tester 2026-12-18) | ChatGPT default model (free version) (corrected by tester 2026-12-18) |
| Fresh conversation | confirmed by tester (C11/C18) | confirmed by tester via the conversation-start screenshot (scrolled to top, blind input as first message); see section 10 |
| Raw-output file | `tuning_output_raw.json` | `blind_output_raw.json` (saved separately, not merged with tuning output) |

## 2. Tuning findings (FB01–FB15)

- **Met requirements:** all 15 IDs grouped exactly once; all statuses `pending`; FB09/FB11 kept separate; FB13/FB14 listed together unadjudicated; FB07/FB08/FB12 state missing details; FB15's name, email, date and "only person on duty" were not restated.
- **Minor issues to judge (all low severity, see error log C03–C07):**
  - FB08 summary added "Missing" (C03).
  - FB15 tag and the "associated with" wording are debatable (C04).
  - Identical records were merged in presentation without noting multiple independent reports (C05).
  - T02 title too narrow, and mixes test with staging (C06).
- **Fix applied in v1.0:** none. Prompt, guide and validator were unchanged, so there was no retest. The v1.1 draft and its non-blind control run are recorded in section 6.

## 3. Blind findings (FB16–FB21)

- Structural check passed: 6 IDs each once, all statuses `pending`, 3-word titles.
- FB16/FB17 grouped into one theme with separate sub-points; FB18–FB21 each independent, not forcibly merged.
- Minor wording issues: FB20 summary used "lacked", FB16's timing wording, FB19's "coordinated" (C08–C10).
- No change was made to the blind round. It remains an independent record; if the prompt is changed based on it, a new blind set must be prepared for retesting. All three issues were later addressed in the v1.1 non-blind control run (section 6).

## 4. Conclusions and limits

- **Conclusion:** within this data range, v1.0 broadly handles similar feedback, differing accounts, insufficient information and identity cues in line with the annotation guide; the grouping can be passed to human review; the validator reports no errors but checks structure only.
- **Requires human judgement:** the FB15 tag; whether listing FB13/FB14 together is sufficient; whether FB16/FB17 should be merged; how identical records are presented; confirmation of all `pending` statuses.
- **Limits:**
  - Small sample: 15 tuning items, 6 blind items, all synthetic, no gold labels.
  - The blind set contains only ordinary grouping, not conflicts, duplicates or identity information, so the hardest cases were not tested.
  - One run per group, one model; output stability not tested.
  - The v1.0 semantic review was AI-drafted. The v1.1 fixes (C03–C10, C21, C22) were subsequently checked item by item against the full raw JSON/control output and confirmed by the tester; the per-case evidence is in `human_confirmation_basis_v1.0.md`.
  - Run date (2026-12-17) was back-filled by the tester; model = ChatGPT default model (free version), corrected by the tester 2026-12-18 (previously mis-recorded). Neither was captured at run time; latency unrecorded.
  - The FB16–FB21 blind run in a fresh conversation was confirmed by the tester via screenshot (C11/C18 closed); the formal FB22–FB29 blind run was likewise fresh-conversation (C22). Screenshots still cannot prove the model selector or an absolute date.

## 5. Review update, 2026-12-17

- Validator re-run unchanged: both rounds warnings NONE, all structural checks passed. Actual values in error-log C02 and `test_run_metadata_v1.0.md`; report files were regenerated.
- The FB11 tag issue linked to C03 was reviewed and closed (C13): FB09/FB11 are a "similar/near-duplicate" case, not opposing accounts; keep `factual_observation`, do not change to `coexisting_view_not_adjudicated`. The original output was not modified at review time; a later anglicization pass changed title values only (C15).
- Test metadata archived in `test_run_metadata_v1.0.md`: prompt version, datasets, raw-output filenames and SHA-256, blind-output independence/contamination checks. Test date (2026-12-17) was back-filled and model (ChatGPT default model, free version) corrected 2026-12-18; fresh conversation confirmed by tester 2026-12-18 (C11 closed).
- The blind raw output is confirmed as a separate file containing only FB16–FB21, with no tuning IDs or tuning-specific content; the tester confirmed 2026-12-18 that the blind run was in a fresh conversation (C11/C18 closed).

## 6. v1.1 control run, 2026-12-18 (non-blind)

- The tester re-ran the already-used blind set FB16–FB21 with the v1.1 prompt, saving the output as `blind_output_v1.1_control.json`; the v1.0 `blind_output_raw.json` was preserved.
- Structural check: warnings NONE, 5 themes, 6 IDs each once. Semantically, C08 (FB20 amplified summary), C09 (FB16/17 timing/causality) and C10 (FB19 wording) are all judged **fixed**, with per-item evidence in `v1.1_control_review_v1.0.md`.
- **Important limit:** this control run is **not a blind test** and is not evidence of v1.1 generalisation. Use of the v1.1 prompt is confirmed by screenshot (section 10). C03–C07 on the tuning set were later checked against the full v1.1 tuning JSON (section 11) — that is also a regression check on an already-used set, not a blind test. At the time of that control run v1.1 remained DRAFT; the tester-run fresh blind set it required was validated on 2026-12-19 (section 12), so v1.1 is now VALIDATED.

## 7. Anglicization, 2026-12-18

At the tester's request, all remaining Chinese text in the M6 package was translated to English: raw-output `theme_title_zh` values, validator string literals and demo data, all documentation and records. The validator's logic is unchanged, all three validation reports were regenerated with identical structural results (warnings NONE), and the previous Chinese version is preserved in GitHub history. No test conclusion was reinterpreted. See error-log C15 and `test_run_metadata_v1.0.md`.

## 8. Correction note, 2026-12-18

At the tester's clarification, the model value was corrected from "GPT-6 Luna" to **ChatGPT default model (free version)** across the package, and the tester confirmed that the screenshots' relative "yesterday" timestamp refers to 2026-12-17. Both remain tester post-hoc statements, not run-time captures or screenshot-proven facts; no test conclusion was reinterpreted. See error-log C17 and `test_run_metadata_v1.0.md` "Correction note".

## 9. Handoff to-dos

1. ~~Fill the remaining [to be filled] field: fresh conversation~~: closed — tester confirmed via the conversation-start screenshot (C11/C18); date and model were back-filled 2026-12-18. No [to be filled] fields remain in this summary.
2. `retest_status` state as of 2026-12-27: C03–C07, C08–C10 and C21 are `confirmed_by_human`; C01 remains `pending_human_review` (no item-by-item human re-review of the v1.0 raw output) and C02/C12 are non-`confirmed_by_human` status records per `human_confirmation_basis_v1.0.md`; C11 is closed by tester confirmation (C18); C13 is closed; C14 records the v1.1 control run; C15 records the full anglicization; C17 records the 2026-12-18 model/date correction.
3. ~~Formal v1.1 validation~~: closed 2026-12-19. The v1.1 tuning reply was saved as `tuning_output_v1.1.json` (C03–C07 finalised) and the tester ran v1.1 on a fresh blind set FB22–FB29 in a new chat (section 12, C22). **v1.1 is VALIDATED.**
4. Seven screenshots were archived by 2026-12-19 (section 10/12), including a blind conversation-start frame (C11 closed), two v1.1 tuning-run frames, and the formal v1.1 blind-run frame; run date recorded as 2026-12-17 by tester note (C20); a legible model-selector frame and an absolute-date frame are still missing (optional).
5. ~~C03–C07 verdicts from the clipped screenshot~~: superseded by the full `tuning_output_v1.1.json` supplied 2026-12-19. Validator warnings NONE; C03/C04/C05/C06 fixed, C07 not fixed (note-level, no fix required), all guardrails hold (`v1.1_tuning_verdicts_v1.0.md`, section 11). Confirmed by the human review on 2026-12-19 (`confirmed_by_human`).
6. ~~Assistant-run fresh blind set FB22–FB29~~: superseded by the tester's own fresh-conversation blind run on the same dataset (section 12, C22); the assistant run remains supporting evidence only.

## 10. Screenshot evidence, 2026-12-18

Six AI-conversation screenshots are archived in `evidence/M6/` (hashes and full limits in that directory's README and in `test_run_metadata_v1.0.md`):

- Tuning round: `M6_tuning_run_v1.0_FB01_FB15.png` — prompt v1.0 + FB01–FB15, model answer visible.
- Blind round: `M6_blind_run_v1.0_FB16_FB21.png` — v1.0 prompt + only FB16–FB21, answer visible; input shows no tuning material.
- v1.1 control run: `M6_v1.1_control_run_FB16_FB21.png` — directly confirms `prompt_grouping_v1.1.txt` was used with FB16–FB21 (C14).
- Blind conversation start (added 2026-12-18): `M6_blind_run_v1.0_conversation_start_FB16_FB21.png` — scrolled to the conversation top, showing the blind input as the first message with no tuning context above; tester confirmed this is the FB16–FB21 blind run at the conversation top, closing C11.
- v1.1 tuning run (added 2026-12-18): `M6_v1.1_tuning_run_FB01_FB15.png` — `prompt_grouping_v1.1.txt` + FB01–FB15 + JSON answer; evidences v1.1 was applied to the tuning set.
- Second v1.1 tuning run (added 2026-12-18): `M6_v1.1_tuning_run_FB01_FB15_second.png` — content differs from the first; tester identified this as the `tuning_output_v1.1.json` run. The full JSON supplied 2026-12-19 matches this frame; C03–C07 verdicts finalised from that JSON in section 11.

These confirm which prompt, dataset and answer belong to each round; the conversation-start frame plus the tester's 2026-12-18 confirmation closes C11 (fresh conversation). They **do not confirm** the model name (no selector in frame). The tester confirmed 2026-12-18 that "yesterday" means 2026-12-17, but no frame shows an absolute date. The two blind frames carry different relative times (13:38 vs 15:56); the tester confirmed both are the same FB16–FB21 run. Screenshots are preserved unedited; Chinese titles visible in the v1.0 and v1.1 tuning frames are pre-anglicization originals.

## 11. Full v1.1 tuning output, 2026-12-19

- The tester supplied the complete v1.1 tuning reply as `tuning_output_v1.1.json` (FB01–FB15), matching the archived second v1.1 tuning screenshot. Screenshots remain the AI-use evidence; this JSON is the machine-checkable content evidence — neither replaces the other.
- `validation_report_tuning_v1.1.txt`: validator warnings NONE; 15 IDs each once, all `pending`, 7 themes, title word counts `[3,3,3,2,3,3,3]`, no FB15 identity strings, all four v1.1 rules verified.
- Verdicts (`v1.1_tuning_verdicts_v1.0.md`, now final): **C03, C04, C05, C06 fixed**; **C07 not fixed** (note-level, no fix required); guards FB11 / FB13–FB14 / FB07–FB08–FB12 / FB15 identity all hold. Error-log C03–C07 updated, C21 added.
- This is a regression check on the already-used tuning set, **not a blind test**. Final confirmation is human; the blind validation it required is now complete (section 12).

## 12. Formal v1.1 blind validation, 2026-12-19 — v1.1 VALIDATED

- The tester ran `prompt_grouping_v1.1.txt` on the fresh unseen blind set FB22–FB29 in a **brand-new ChatGPT conversation**, and supplied the screenshot (`evidence/M6/M6_v1.1_blind_run_FB22_FB29_tester.png`, scrolled to the top of a "New chat" with dataset + v1.1 prompt as the only first inputs, no tuning material) and the verbatim output (`blind_output_v1.1_FB22_FB29_tester.json`, original Chinese titles retained, saved untouched).
- Structural check `validation_report_v1.1_FB22_FB29_tester.txt`: warnings NONE, 8 IDs each once, all `pending`, title word counts `[3,3,4,5,3]`, no identity leaks, rule-2 shared-sub-point check pass, FB26/FB27 both `coexisting_view_not_adjudicated`.
- Semantic verdicts (`v1.1_blind_run_verdicts_v1.0.md`): all four v1.1 rules pass; guardrails hold (FB24/FB25 kept separate, FB26/FB27 unadjudicated conflict, FB28/FB29 identical wording shared and labelled, FB23 incomplete-info tag).
- **Outcome: v1.1 is promoted from DRAFT to VALIDATED.** This is a genuine blind test (new data, new conversation, tester-run), not the earlier assistant-run supporting evidence (C19, now superseded) nor the non-blind control (C14). Error-log C19 marked superseded, C22 added.
- Seven screenshots now archived in `evidence/M6/`; the seventh is this blind run. Remaining limits: no legible model selector or absolute date (model/date are tester statements, C16/C17/C20); 8 synthetic items, single run, so stability is not tested. These do not block the promotion but are stated for transparency.
