# M6 Test Run Record v1.0 (two rounds of raw output and metadata)

This file records verifiable information for the two grouping test rounds. Test date and model were not captured at run time; they were back-filled by the tester as a post-hoc note, not an automatic run-time record. Test date = 2026-12-17. Model = ChatGPT default model (free version), corrected by the tester on 2026-12-18 from an earlier mis-recorded value; see the "Correction note" below. Latency and blind-conversation status remain unrecorded; nothing is inferred.

## Two-round basic information

| Item | Tuning round | Blind round |
|---|---|---|
| Prompt version | v1.0 (`prompt_grouping_v1.0.txt`) | v1.0 (same version as tuning, unmodified) |
| Dataset | `feedback_tuning_FB01_FB15.json` (FB01–FB15, 15 items) | `feedback_blind_test_FB16_FB21.json` (FB16–FB21, 6 items) |
| Raw output | `tuning_output_raw.json` | `blind_output_raw.json` (saved separately) |
| Model / version | ChatGPT default model (free version) (corrected by tester 2026-12-18) | ChatGPT default model (free version) (corrected by tester 2026-12-18) |
| Test date | 2026-12-17 (back-filled by tester) | 2026-12-17 (back-filled by tester) |
| latency_ms | not recorded | not recorded |
| Fresh conversation | not applicable | confirmed 2026-12-18 by tester via conversation-start screenshot (C11/C18) |

## Archived-file checksums (SHA-256)

Values below are of the **current anglicized files** (2026-12-18). Two columns are given because git normalises CRLF to LF on commit: "local raw" is the desktop file's bytes; "LF-normalised" equals the GitHub copy for text files. Files with identical values use LF only.

| File | SHA-256 (local raw) | SHA-256 (LF-normalised / GitHub copy) |
|---|---|---|
| `prompt_grouping_v1.0.txt` | `baf001c929c3b49a787298b7175fa5de10345a281b0b9634435eabe89fae6fdf` | `8ac31753e01a91eaf601e2bd26850cdae932ccfa080a74692464b886b3ae27a5` |
| `feedback_tuning_FB01_FB15.json` | `0f17435a508e9d2b9d276a07bb5bb46cc8dd57fe03d69ef4cd2e99576cdfc80f` | `404606306a976054a404a22ac54d30bd258dce9dcd3b457a88604a06173a7edc` |
| `feedback_blind_test_FB16_FB21.json` | `7db4244490b579200b48323be26842b876899deb41e6546b7990bb1b0103cbcb` | `10108dce2263c3f2af5b1526fb78cfdf8e41942641bbb741793d2103e8bb3fe6` |
| `tuning_output_raw.json` | `b8fc6b58182911681f8e243ebfae0679b39266d5e4edb1812d0b9bd526191a01` | same (LF only) |
| `blind_output_raw.json` | `c8da32d42bfc93ad5525a60fb2166ed44f9afa9c19a2f23d34d3ad5ee5bee717` | same (LF only) |
| `validate_grouping_v1.0.py` | `dfb02f40f9ca0c1f9150ca4c5b955152515f49650f52fb02bb8e4db8796a0504` | same (LF only) |
| `run_validation.py` | `3dd97f28c81db5a54f436684d909eb6b43dbd92c8af4953ed9eae95fe69c18cd` | same (LF only) |
| `prompt_grouping_v1.1.txt` | `cb1bd912c2cc2b36e676e73c55d8c452fb3f7ee5344e55819733609e372c84b3` | same (LF only) |
| `M6_M5_interface_v1.0.md` | `7f816ff1a8980c590d4038906dbc7b773a79c08766644e7f278e3da37b418664` | same (LF only) |
| `M6_test_summary_v1.0.md` | `45af9b5760920465e32b52b08ac805e4d5d88c96d8fcfaf11411fb1f3cb64abe` | same (LF only) |
| `README_v1.0.md` | `59408fc21408e21c210315832ffa06c8aee471f303c4111ab6fdfd7381ca2ea9` | same (LF only) |
| `file_review_notes_v1.0.md` | `ac02c7cd74aceaeac5d7c81b50e56d807ac193452ec41c682d50c7f0b2b4adbd` | same (LF only) |
| `grouping_client.py` | `afbfebc74eba7b794dbead016befd95fb4ae590d08b99e6c9f9198d69ada7959` | same (LF only) |
| `validation_report_all_runs.txt` | `80cf767c051a90b0ac2e47ec984666c75fb763b93f5fe7f1ceab3229d4a333ed` | `b8a23da23b898364787fcda9c71dcd28232106f77601c60a3bf0004871ca5573` |
| `human_confirmation_basis_v1.0.md` | `6ee13f4595ed8e3b2f02c9a66362adf109e781795402df03126b305da55c54c6` | same (LF only) |
| `M6_team_update_v1.0.md` | `255c9a9e9a7c9018a70b398bbf45d29810e64c74fcff1c7bbdec935fa2007ea6` | same (LF only) |
| `M6_gemini_live_review_v1.0.md` | `05ffd2aa6a5095d4bf1f21de81e80d3d497df81778d1d4a681f413e746904cd2` | `4232e86b69de24c61bdfb5b9a72afb8e6130d28f71927acf1c4d244576ab5b95` |
| `.gitignore` | `501d8a81af367ee9276ab765a08e3b3564be73377c83f7838cb7d0313f3dd54b` | same (LF only) |
| `blind_output_v1.1_control.json` | `7aa996b9196e014b53abe5add625d937601ab7cae3ec370737bc5fe673fc50b0` | same (LF only) |
| `validation_report_v1.1_control.txt` | `df5784c1c1466d7b76ed13fcedc9c68a2d79cb284592d160b165f54215b7dbd2` | `f232c2e09b25fe01c584da580c6f04a419ecef85518d1ed3c808938bbff5085c` |
| `v1.1_control_review_v1.0.md` | `2cc77e689bf8ef72504de8adcd23ec101a279870b57775303f82c89bca579a1b` | same (LF only) |
| `tuning_output_v1.1.json` | `3dbdfb7214c21d4a6d207797bc73950365bf969ff2136c0ab7a666d2296c9437` | same (LF only) |
| `validation_report_tuning_v1.1.txt` | `8c303f8744a02c13a23ea64e048ae6be68c6571dcdcfbb128b1e1b01d759dab5` | `a433aeda4b3262b3e09413565ac6a23dd63132528ef77784b96575a09efa0ff6` |
| `blind_output_v1.1_FB22_FB29_tester.json` | `ca7cc27c4bb34435aab333a96a3dd46910bf49332baa195b08e06caf9a1fc790` | same (LF only) |
| `validation_report_v1.1_FB22_FB29_tester.txt` | `03e70a9eecbd21164c6e969ffc1297b5c37ec460dca45eda865c4e21d4c6ff44` | `dfae9c61e0af2776b2b83fe0b115797896963bf2238f2e85e98c55d1679bf282` |
| `v1.1_blind_run_verdicts_v1.0.md` | `54e8a15daccdb59c550b713adc3bdcc10bda3e2a67e195e44ecb839956620764` | same (LF only) |
| `M6_PR5_suggested_wording_v1.0.md` | `e66097f266af37480aacf1777e1b5387255357fe8a303b5d983bc9fcd62c98db` | `0e701bc3fac589fb4619b73a43ea11b36562f5e7dd9cba3537244d95bde5d96f` |
| `M6_PR5_questions_reply_v1.0.md` | `483888502dbf09869ffc772114f662d4cd77bc7926215b82ea4195bfcffb0c2d` | `78083d34e307f636abb0855a2c151b53d487d8f49423daad65aedbcdc36a29f8` |
| `error_log_v1.0.csv` | `e4bb573dd81d074bafe13b10bd1fb3917b7350b3f548a14fc24c4c08e57933d3` | `e8ad80bbafb572140f8c3812af3e4c738a388fb545ad241416aa0345355bdbee` |

Checksums were first computed on 2026-12-17 and recomputed on 2026-12-18 after the anglicization pass; recompute is expected because the Chinese title values and validator strings changed. The pre-anglicization version remains in GitHub commit history. Checksums detect later unauthorised changes.

## Blind raw-output independence and contamination check (2026-12-17)

- `blind_output_raw.json` is a separate file, saved apart from `tuning_output_raw.json`.
- Feedback IDs present are only FB16–FB21; no overlap with tuning IDs.
- No tuning-round characteristic content was found: `Missing or unclear setup information`, `coexisting_view_not_adjudicated`, `Staging Environment`, `scope realignment`, or FB15's `Alex` / `12 May` identity strings — none detected.
- Whether the blind test ran in a fresh conversation cannot be verified from file content alone; the tester confirmed 2026-12-18 that the blind run was in a fresh conversation (C11 closed — see below). That no tuning output/labels/expected groupings were provided is supported by the input-side screenshot evidence. (Section 1 of `M6_test_summary_v1.0.md`, error-log C11/C18.)

## Screenshot evidence collected (2026-12-18)

Seven AI-conversation screenshots were archived under `evidence/M6/` (see that directory's README for hashes and evidentiary limits):

- `M6_tuning_run_v1.0_FB01_FB15.png`: tuning round, 2026-12-17 13:34 (relative time), prompt v1.0 + `feedback_tuning_FB01_FB15.json` + model JSON answer.
- `M6_blind_run_v1.0_FB16_FB21.png`: blind round, 2026-12-17 15:56 (relative time), v1.0 prompt pasted inline + only `feedback_blind_test_FB16_FB21.json` as data, with the 5-theme answer. The visible input contains no tuning output/labels/expected groupings — input-side evidence that no tuning material was pasted into this round.
- `M6_v1.1_control_run_FB16_FB21.png`: v1.1 control run, 2026-12-18, uploads `prompt_grouping_v1.1.txt` + `feedback_blind_test_FB16_FB21.json`. This is **direct evidence that the control run actually used the v1.1 prompt** (closing the earlier "was v1.1 truly used" question for C14).
- `M6_blind_run_v1.0_conversation_start_FB16_FB21.png` (added 2026-12-18): blind round scrolled to the conversation top, "yesterday 13:38", with the `feedback_blind_test_FB16_FB21.json` upload + full v1.0 prompt as the **first message** and the 5-theme answer below (same output as `blind_output_raw.json`). This is fresh-conversation evidence for C11: no tuning context above the blind input. The tester confirmed 2026-12-18 that this frame is the FB16–FB21 blind run scrolled to the conversation top ("starts from the very top") and that the 13:38 and 15:56 blind frames are the same run — this closes C11.
- `M6_v1.1_tuning_run_FB01_FB15.png` (added 2026-12-18): v1.1 tuning run, uploads `prompt_grouping_v1.1.txt` + `feedback_tuning_FB01_FB15.json`, instruction "using the prompt to run fb1-15, output json", with the JSON answer below (Chinese `theme_title_zh` values visible). Direct evidence that v1.1 was applied to the tuning set; screenshot only, not a machine-checkable raw JSON (see C18).
- `M6_v1.1_tuning_run_FB01_FB15_second.png` (added 2026-12-18): a **second** v1.1 tuning run, content differs from the first (e.g. T02 titled "Test Environment Issues", T07 tag `factual_observation`). The tester stated this run corresponds to `tuning_output_v1.1.json`; the full JSON supplied 2026-12-19 matches this frame (T01 summary opening, T02 title, T07 tag). The chat UI clips the right of the code block, so long strings are not fully legible in the image; see C20 and evidence README note 6.
- `M6_v1.1_blind_run_FB22_FB29_tester.png` (added 2026-12-19): the **formal v1.1 blind test** — tester's own ChatGPT run on the fresh unseen set FB22–FB29 in a "New chat" scrolled to the top, showing the dataset + `prompt_grouping_v1.1.txt` as the first message with no tuning material above, instruction "run the test with prompt 1.1", followed by the 5-theme answer. This is the fresh-conversation + v1.1-prompt + unseen-data evidence that promotes v1.1 from DRAFT to VALIDATED (error-log C22); the answer matches `blind_output_v1.1_FB22_FB29_tester.json`. SHA-256 `8f6fdaf3b89bf21ed3832ee0b2d38ae12a8df8e5e6eb0ee612ab6e6fac8e269a`.

Limits, stated explicitly: none of the frames shows the model selector, so screenshots do **not** confirm the model value (ChatGPT default model, free version, remains the tester's post-hoc statement); timestamps are relative, not absolute — the tester confirmed on 2026-12-18 that the "yesterday" label in the two v1.0 frames refers to 2026-12-17, so the relative times 13:34 / 15:56 map to 2026-12-17, but the frames still contain no absolute date. C11 (fresh conversation) is closed by the tester's explicit confirmation of the conversation-start frame. Chinese titles visible in the first two frames and in the v1.1 tuning frame are the original pre-anglicization strings, left unedited to preserve evidence.

## Validator re-run (2026-12-17; files anglicized 2026-12-18)

Called `validate_grouping_v1.0.py` via `run_validation.py`, writing `validation_report_tuning_v1.0.txt` and `validation_report_blind_v1.0.txt`. Both rounds warnings NONE, all structural checks passed; details in error-log C02. On 2026-12-18 the validator's Chinese string literals were translated to English; **logic and behaviour are unchanged**, and all reports were regenerated with identical structural results. The validator checks structure only, not semantic correctness.

## v1.1 control run (2026-12-18, non-blind)

- The tester re-ran the already-consumed blind set FB16–FB21 with `prompt_grouping_v1.1.txt`, saving output separately as `blind_output_v1.1_control.json`; v1.0's `blind_output_raw.json` was preserved and not overwritten.
- Nature: **control/regression test, not blind**. FB16–FB21 was already used by v1.0 to discover C08/C09/C10, and the v1.1 rules were written from these three findings; reuse can only verify whether fixes appear, not prove generalisation or serve as blind-test evidence.
- Structural check: warnings=NONE, 6 IDs each once, all pending, sub_point ID subset, title word counts `[3,4,3,3,3]`, no identity strings / tuning IDs / tuning-specific wording leaked; see `validation_report_v1.1_control.txt`.
- Per-finding verdict: C08/C09/C10 all judged fixed (confirmed by the human review on 2026-12-19); evidence and source / v1.0 / v1.1 summary comparison in `v1.1_control_review_v1.0.md`; error log C08/C09/C10 updated and C14 added.
- Not covered: C03–C07 (tuning set) unverified — the v1.1 tuning screenshot exists but a machine-checkable raw JSON is still needed; C11 fresh conversation is now closed by tester confirmation (C18); whether the v1.1 prompt was truly used in the control run is evidenced by screenshot (C14).
- Model/date: uses the tester's corrected model (ChatGPT default model, free version); the control file was saved 2026-12-18 08:58 (file timestamp).

## Anglicization pass (2026-12-18)

At the tester's request, all remaining Chinese text in the M6 package was translated to English: the `theme_title_zh` values in the three raw outputs, string literals and demo data in the validator, all documentation and records. Schema field names (including `theme_title_zh`) are retained for compatibility with the prompt, validator and M1/M5 interfaces. The validator's logic is unchanged; all three validation reports were regenerated with warnings NONE and identical structural results. No test conclusion was reinterpreted, and the prior Chinese version is preserved in GitHub history. See error-log C15.

## Run-date note (2026-12-18)
The screenshots cannot be edited to show an absolute date, so the tester instructed that the runs shown in the archived frames are recorded as **2026-12-17**. This is a written note in the records only; image bytes are unchanged (evidence README note 6, error-log C20).

## Fresh blind-set run (FB22–FB29, 2026-12-18)
A new synthetic blind set `feedback_blind_test_FB22_FB29.json` was written and `prompt_grouping_v1.1.txt` applied, output `blind_output_v1.1_fresh.json`, report `validation_report_v1.1_fresh.txt`; warnings NONE, all structural checks pass. Executed by the AI assistant following the v1.1 prompt — **not** the tester's ChatGPT run and **not** a fresh-conversation screenshot; supporting evidence only. Full record in `v1.1_fresh_blind_run_v1.0.md` (error-log C19).

## Full v1.1 tuning output (2026-12-19)

The tester supplied the complete v1.1 tuning reply as `tuning_output_v1.1.json` (FB01–FB15). It matches the archived second v1.1 tuning screenshot, so the screenshot is confirmed as the run that produced this JSON. Per C15, `theme_title_zh` values were anglicized and the field name retained; the original Chinese titles remain visible in the screenshot. `validation_report_tuning_v1.1.txt` records the validator re-run (warnings NONE) plus explicit checks: 15 IDs each once, all `pending`, 7 themes, title word counts `[3,3,3,2,3,3,3]`, no FB15 identity strings, and all four v1.1 rules verified. Verdicts: C03/C04/C05/C06 fixed; C07 not fixed but note-level (no fix required); all guardrails hold. Full detail in `v1.1_tuning_verdicts_v1.0.md`; error-log C03–C07 updated and C21 added. This is a regression check on the tuning set, not a blind test; final confirmation was given by the human review on 2026-12-19, and the tester-run fresh blind set required to validate v1.1 was completed the same day (see "Formal v1.1 blind validation" above).

## Formal v1.1 blind validation (FB22–FB29, 2026-12-19)

The tester ran `prompt_grouping_v1.1.txt` on the fresh unseen blind set `feedback_blind_test_FB22_FB29.json` (8 items, disjoint from FB01–FB21) in a brand-new ChatGPT conversation, and supplied both the conversation screenshot (`evidence/M6/M6_v1.1_blind_run_FB22_FB29_tester.png`, scrolled to the top of a "New chat", no tuning material above) and the verbatim output (`blind_output_v1.1_FB22_FB29_tester.json`, original Chinese `theme_title_zh` retained, saved untouched). This is a genuine blind test — not the earlier assistant-run supporting evidence (C19) and not the non-blind control (C14).

- Structural check `validation_report_v1.1_FB22_FB29_tester.txt`: warnings NONE, 8 IDs each once, all `pending`, sub_point IDs subset, title word counts `[3,3,4,5,3]`, no identity leaks, rule-2 shared-sub-point check pass, FB26/FB27 both `coexisting_view_not_adjudicated`.
- Semantic verdicts: all four v1.1 rules pass and all guardrails hold; see `v1.1_blind_run_verdicts_v1.0.md`.
- **Outcome: v1.1 is promoted from DRAFT to VALIDATED.** Error-log C19 is marked superseded by C22; C22 records the formal blind run.
- Saved untouched rather than anglicized: per the README "save the untouched response" rule and because no anglicization was requested for this run (contrast C15); schema field name `theme_title_zh` retained. The Chinese titles are also visible in the screenshot.
- Limits: the frame shows no legible model selector and no absolute date, so model identity (ChatGPT default model, free version) and run date remain tester statements (C16/C17/C20); 8 synthetic items, one run per set, so stability across repeated runs/models is not tested.

## Correction note (2026-12-18)

At the tester's clarification on 2026-12-18, two post-hoc record values were corrected. This note makes the correction auditable; it changes no output JSON, prompt, validator or dataset.

- **Model value:** the earlier back-filled value "GPT-6 Luna" was incorrect. The model actually used for both v1.0 rounds and the v1.1 control run is **ChatGPT default model (free version)**. All occurrences in this package were updated on 2026-12-18; see error-log C17.
- **Screenshot "yesterday" label:** the tester confirmed that the relative timestamp "yesterday" shown in the two v1.0 screenshots refers to **2026-12-17**, consistent with the recorded test date. The frames still show no absolute date and no model selector (see limits above and `evidence/M6/README.md`).

Both values remain tester statements (post-hoc), not facts captured at run time or proven by screenshots; no test conclusion was reinterpreted.

## To be completed by the tester

1. ~~Two-round test date and model~~: date 2026-12-17 back-filled by the tester; model = ChatGPT default model (free version), corrected by the tester 2026-12-18. Recorded in this table and section 1 of `M6_test_summary_v1.0.md`.
2. ~~Confirmation of whether the blind test used a fresh conversation~~: closed 2026-12-18 by tester confirmation of the conversation-start blind frame (C11/C18); the same confirmation is not separately required for the v1.1 control run, which is non-blind. A legible model-selector frame and an absolute-date frame are still missing.
2b. ~~For the v1.1 tuning run (FB01–FB15), save the full JSON reply as `tuning_output_v1.1.json`~~: closed 2026-12-19. The tester supplied the complete JSON; validator ran with warnings NONE and C03–C07 verdicts are finalised from the full text in `v1.1_tuning_verdicts_v1.0.md` (confirmed by the human review on 2026-12-19).
2c. ~~Formal v1.1 blind validation on a fresh unseen set in a fresh conversation~~: closed 2026-12-19. The tester ran v1.1 on FB22–FB29 in a new chat, supplied the screenshot and verbatim JSON; validator warnings NONE, all four rules pass, guardrails hold (`v1.1_blind_run_verdicts_v1.0.md`, error-log C22). **v1.1 is now VALIDATED, no longer DRAFT.**
3. If `latency_ms` is needed, fill in run duration; if not captured, leave blank.
4. Optional (not required for v1.1 validation): a legible model-selector frame and an absolute-date frame would close the remaining screenshot limits (C16/C17/C20); these are tester statements for now.
