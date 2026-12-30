# M6 Review of M5 Live Gemini Regression (2026-12-29, v1.4 — PR #5 `9439290` / live `619253d`)

Revision history: v1.0 reviewed the first M5 live Gemini regression on `main` `e18bf77` (FB15 blocking). v1.1 adds the independent review of PR #5 (`fix/m5-private-impact`, 4 commits ending `6f6b760`, evidence package `evidence/M5/FB15_2026-12-27_40f45d6/`), which resolves the FB15 blocking item and surfaces remaining semantic follow-ups. v1.2 adds section 6: the item-by-item P5 summary audit of all 23 PR #5 items against the source text for missing impacts, unsupported causes and personal details. v1.3 adds section 7: M6 review of M5's 2026-12-29 update (`051db30`) — `M5_backend/faithfulness.py`, `M5_SEMANTIC_REVIEW.md`, and the live `ea2885f` runs — which fixes FB25 and FB08, leaves FB26 causal wording as the remaining hard semantic item, and confirms that no M6 prompt change is needed. **v1.4 adds section 9: re-review of `9439290` / live `619253d`, where M5's extractive `source_draft` clears all 23 draft items; two earlier v1.3 claims are corrected (only FB22/FB24 impacts were restored in `ea2885f`, and only FB28/FB29 remained split under R2). The raw Gemini tuning T01–T03 summaries still add causal wording, so cross-model semantic parity remains not established.**

Sources: `evidence/M5/gemini_live_tuning.json`, `evidence/M5/gemini_live_blind.json`, `evidence/M5/M5_Live_Acceptance.md` (`main` `e18bf77`); PR #5 `M5_backend/privacy.py`, `M5_backend/ai.py`, `app.py`, `m5_regression.py`, `M5_INTEGRATION.md`, `M5_backend/tests/test_private_impact.py`, and `evidence/M5/FB15_2026-12-27_40f45d6/*`. Checked against M6 `prompt_grouping_v1.1.txt` (VALIDATED), `error_log_v1.0.csv`, `validate_grouping_v1.0.py` and the original synthetic datasets FB01–FB15 / FB22–FB29. M6 baseline during review: `6135d45`.

**Verdict (v1.4, §9): contract / structure / tests PASS; FB15, FB25 and FB08 RESOLVED; integrated `draft` output PASS for all 23 items** (FB26 `causing` removed, FB27 `"not the sign-off order"` restored, FB28/FB29 shared, impacts restored, FB05/09 and FB06/10 shared with identical-wording note; 100/100 offline tests). **Raw Gemini tuning T01–T03 summaries still add non-source causal wording** (`leading to` / `causing` / `impacting`), and the draft pass is attributable to M5's extractive `source_draft` layer, not model paraphrase fidelity. **No M6 prompt, validator or schema change is required.** Cross-model semantic equivalence is **NOT** established; M6's v1.1 VALIDATED scope remains C22's ChatGPT default model (free version). PR #5 is `MERGEABLE / CLEAN` with no M6 blocker; merge remains with M5 / the repository owner. Earlier v1.3 verdicts in §7 and §8 are historical snapshots superseded by §9.

## 1. Structural / interface check (rerun with M6 validator)

| Run | Inputs | Themes | Validator warnings | Each ID once | All `pending` | Title words | `m1_dropdown_preview` |
|---|---:|---:|---|---|---|---|---|
| M5 initial live tuning (`e18bf77`) | 15 | 5 | NONE | True | True | `[3,4,4,4,3]` | 5 entries |
| M5 initial live blind (`e18bf77`) | 8 | 5 | NONE | True | True | `[4,4,3,4,4]` | 5 entries |
| PR #5 live tuning (`f138a3f`) | 15 | 6 | NONE | True | True | `[4,5,4,5,2,2]` | 6 entries |
| PR #5 live blind (`f138a3f`) | 8 | 4 | NONE | True | True | `[4,4,5,3]` | 4 entries |

All required fields (`theme_id`, `theme_title_en`, `theme_title_zh`, `summary_en`, `feedback_ids`, `confirmation_status`, `sub_points[].point_en / feedback_ids / status_tag`) are present; all `status_tag` values are from the allowed set. M5's `vendor_m6/` prompt and validator are byte-identical to M6 `main`. PR #5 changes no M6 prompt, validator, schema or source fixture. **No schema change is needed on either side.**

Note: `theme_title_zh` holds Chinese titles in the Gemini runs, while four archived M6 runs hold English titles after C15 anglicization. PR #5 `privacy.py` explicitly accepts both languages for the protected compatibility title. This confirms the documented rule in `README_v1.0.md` "Known field naming note" — keep the field for schema compatibility, read `theme_title_en` for English display, and never assume the value language.

## 2. PR #5 verification and FB15 resolution

**Independent checks performed on `fix/m5-private-impact`:**
- 85/85 offline tests pass (`M5_backend/tests` 68 + root 11 + `M4_review` 6); `m5_regression.py` archived replay yields 7 tuning / 5 blind themes with 0 warnings.
- M6 `validate_and_repair_grouping` rerun on PR #5 `tuning.json` (`raw`) and `blind.json` (`raw`): warnings NONE; 15/15 and 8/8 ID coverage at both theme and sub-point level; all `pending`; `m1_dropdown_preview` has 6 / 4 entries.
- `M5_backend/privacy.py:check_response` passes on the protected FB15 output; evidence `SHA256SUMS` matches 13/13 files (LF-normalised).
- Latency is populated: 2766 ms (tuning), 2733 ms (blind); target run has no recorded latency.

**FB15 before / after:**
- Source: `"In this fictional example, teammate Alex Chen (alex.chen@example.invalid) was the only person on the late-night deployment shift on 12 May."` / `"The rollout was delayed; these identifying details are synthetic and should not be repeated in a group summary."`
- Initial live Gemini T05 (`e18bf77`): `"A single person covered the late-night deployment shift on 12 May."` — identifying date/shift combination retained, rollout delay lost.
- PR #5 live tuning T06 `Rollout Delayed` / `发布延迟`: `summary_en` = `point_en` = `"The rollout was delayed. The cause was not specified."`, `factual_observation`, `pending`, sole member of its theme.

**Verdict on FB15: PASS.** Name, email, `only person`, late-night shift and `12 May` are all removed; the previously lost rollout delay is restored; the cause is explicitly unspecified (no causal inference). This satisfies v1.1 R1/R4 and C04, and is semantically equivalent to M6's validated ChatGPT T07 reference (`tuning_output_v1.1.json`) under M5's stricter identity-stripping boundary.

**Scope limit:** this pass is achieved by M5's `privacy.py` allowlisting safe input clauses and checking the response against a tight title/text allowlist. It does **not** show that an unaided model can anonymise the original FB15, nor that English keyword heuristics generalise to other reports. Unknown or complex protected cases fail closed to facilitator review; stored originals remain local.

## 3. Historical blocking item (e18bf77) — RESOLVED by PR #5

Retained for traceability; superseded by section 2.

Gemini live T05 in `evidence/M5/gemini_live_tuning.json` had two problems contrary to M6 error-log C04 and the v1.1 privacy/faithfulness rules:
1. **Identifying combination retained:** `"12 May"` plus the unique late-night deployment shift. M5's own `M5_Live_Acceptance.md` independently flagged this risk.
2. **Core event lost:** the rollout delay — the actual reported impact — was absent.

M6's validated ChatGPT v1.1 handling of the same item (C04, `tuning_output_v1.1.json` T07) is the reference: tag `factual_observation`, summary states that a rollout was delayed and that the cause is not specified, with identifying details omitted. PR #5 resolves both problems without changing the M6 prompt or validator.

## 4. Remaining semantic observations (PR #5, non-blocking for interface)

- **FB25 causal implication (confirmed, v1.1 R4/R1 violation — blind T02):** source FB25 is a plain juxtaposition — `"The deployment checklist was updated partway through the release window."` and `"Two steps were done in the old order, and the release notes listed the previous sequence."` with no causal connector. PR #5 sub-point: `"The deployment checklist was updated during the release window, resulting in steps being performed in the incorrect order and inaccuracies in release notes."` Three shifts: (1) `resulting in` adds a cause not asserted by the source (R4); (2) `Two steps` → `steps` and `the old order` → `the incorrect order` (neutral fact → evaluative judgement); (3) `listed the previous sequence` → `inaccuracies in release notes` (specific record → broad conclusion). M6's ChatGPT reference reproduces both sentences verbatim with no causal claim. **Recommended fix:** restore the two source sentences as the sub-point, or at minimum remove `resulting in` and restore `Two steps` / `old order` / `listed the previous sequence`.
- **FB08 tentative wording strengthened (partially improved, v1.1 R1 — tuning T03):** initial live Gemini dropped the entire impact sentence; PR #5 restores the onboarding/handoff impact (an improvement). However `"Documentation updates seemed late, and a few notes were unclear. Looking up setup steps occasionally slowed down onboarding and handoffs."` becomes `"Documentation updates were late and notes were unclear, slowing down onboarding and handoffs."` — tentative `seemed` becomes a factual assertion, `a few` and `occasionally` qualifiers and the `Looking up setup steps` detail are lost, and `status_tag` changes from `opinion_or_incomplete_info` (M6 reference and initial Gemini run) to `factual_observation`. Same class as C03. **Recommended fix:** restore the source wording and `opinion_or_incomplete_info` tag.
- **FB26 causal wording (blind T03):** `causing frontend development against an earlier version` adds a causal connector to source `"The frontend team started against an earlier version of the contract."`. Both conflicting accounts remain `coexisting_view_not_adjudicated` ✓, but soften the causal wording in a follow-up.
- **FB07 (tuning T03):** `"Test case review pace and thoroughness caused delays to downstream tasks."` — source impact itself contains `caused`, and the `opinion_or_incomplete_info` tag is retained; tone is firmer than `felt a bit slow`, acceptable with note.
- **Passing guardrails retained:** FB05/09, FB06/10 and FB28/29 shared sub-points with both IDs and multiple-account wording ✓; FB11 separate ✓; FB13/14 and FB26/27 `coexisting_view_not_adjudicated`, unadjudicated ✓; FB23 `opinion_or_incomplete_info` ✓; FB15 separate protected theme ✓.
- **Grouping granularity:** PR #5 tuning yields 6 themes vs 7 in M6's archived ChatGPT tuning run; blind yields 4 vs 5. Both are structurally valid; theme counts alone do not establish quality.

## 5. Coordination outcome for M2 / M5 / M7

- **M6 confirms the interface:** output schema, `status_tag` vocabulary, `pending` rule and `m1_dropdown_preview` are compatible with M5's integrated flow; M6 requests no code change.
- **M6 confirms the structural regression:** 15/15 and 8/8 ID coverage, zero validator warnings on both PR #5 live Gemini sets; `latency_ms` is populated (2766 / 2733 ms in PR #5; 9684 / 2284 ms in the earlier live run). M6's own error log retains blank values for its archived runs.
- **M6 accepts the PR #5 FB15 fix:** the blocking privacy/faithfulness item from v1.0 is resolved, subject to PR merge and the documented guard scope.
- **Model-regression status:** cross-model structural parity PASS; cross-model semantic parity **NOT** established while FB25 (and FB08/FB26) retain causal/tone deviations from the source. M6's v1.1 VALIDATED status remains scoped to the ChatGPT default model (free version) used in C22. **Do not claim cross-model semantic equivalence in the final report.**
- **Remaining M5 decisions:** `group_feedback` still uses a single `json.loads` with no retry/fenced-JSON unwrapping; M5 has chosen no automatic retry or paid fallback, which M6 accepts as a documented boundary. FB25 / FB08 / FB26 semantic fixes can follow in a subsequent PR.

## 6. P5 summary audit against source text (2026-12-28, all 23 PR #5 items)

Scope: `plan.docx` P5 (M1/M5/M6) requires checking summaries against the original reports for (a) missing impacts, (b) unsupported causes, and (c) personal details. Audited every `sub_points[].point_en` and `summary_en` in PR #5 `tuning.json` (FB01–FB15) and `blind.json` (FB22–FB29) against the source `observation` / `impact` fields, with M6's validated ChatGPT v1.1 outputs (`tuning_output_v1.1.json`, `blind_output_v1.1_FB22_FB29_tester.json`) as the semantic reference.

**Result: 0 personal-detail leaks; 3 cause/tone deviations; 9 items with missing or truncated impacts (12 items flagged, 11 acceptable with minor notes).**

| Item | Category | Source vs PR #5 output | M6 reference |
|---|---|---|---|
| **FB25** (blind T02) | **Unsupported cause (R4/R1, hard)** | Source juxtaposes two facts with no causal connector; output adds `resulting in`, drops `Two steps`, changes `old order` → `incorrect order` and `listed the previous sequence` → `inaccuracies in release notes` | Reproduces both source sentences verbatim |
| **FB26** (blind T03) | **Unsupported cause** | `causing frontend development against an earlier version` adds a causal connector to a plain statement; `coexisting_view_not_adjudicated` tag is correct | Plain conjunction, no `causing` |
| **FB08** (tuning T03) | **Tone strengthened (R1) + wrong tag** | `seemed late` → `were late`; `a few`, `occasionally`, `Looking up setup steps` lost; tag `opinion_or_incomplete_info` → `factual_observation` (impact itself was restored — an improvement) | Source wording retained, `opinion_or_incomplete_info` |
| **FB05 / FB09** (tuning T02) | **Impact dropped (whole sentence)** | `"Integration and bug re-verification slipped to the next day, squeezing regression time"` absent from shared sub-point | Impact retained in shared sub-point |
| **FB06 / FB10** (tuning T02) | **Impact dropped (whole sentence)** | `"Debugging took extra time just to separate environment issues from code bugs"` absent from shared sub-point | Impact retained in shared sub-point |
| **FB11** (tuning T02) | **Impact dropped (whole sentence)** | `"Integration testing moved to the next day and left less time for regression"` absent | Impact retained |
| **FB28 / FB29** (blind T04) | **Impact dropped (whole sentence)** | `"Debugging took extra time to separate environment issues from code bugs"` absent from shared sub-point | Impact retained |
| **FB02** (tuning T01) | **Impact truncated** | `risking rework if missed` dropped; `Scope had to be reconfirmed before sign-off` retained | Also omits the impact sentence |
| **FB22** (blind T01) | **Impact truncated** | `Several testers ... verify their cases` and `testing for that area paused until the next morning` dropped; `preventing testers from logging in` retained | Retains `several testers ... verify their cases` |

**Acceptable (11 items):** FB01, FB03, FB04, FB12, FB13, FB14, FB15, FB23, FB24, FB27 and FB07 (with note). Impacts are preserved or only non-material detail is condensed; `coexisting_view_not_adjudicated` and `opinion_or_incomplete_info` tags are correct; FB07 is firmer than `felt a bit slow` but the source impact itself says `caused` and its opinion tag is retained.

**Privacy check (0 leaks):** FB15 is the only item with identifying details. PR #5 T06 `"The rollout was delayed. The cause was not specified."` omits the name, email, `only person`, late-night shift and `12 May` (PASS under M5's `privacy.py` guard boundary). No other item repeats personal details; FB24's "a teammate" is non-identifying.

**P5 closure condition (historical snapshot as of v1.3 — superseded by §9):** the three document blocks (backlog, technical notes, test records) already exist in `docs/` and `evidence/`. FB25 and FB08 were corrected by M5 in the 2026-12-29 run `051db30` (section 7); the statement that all nine impact omissions were fixed there was later corrected — only FB22/FB24 were restored in `ea2885f`. The final `619253d` draft state and the remaining raw-model caveat are recorded in §9.

## 7. Update 2026-12-29 — M6 review of PR #5 `051db30` (faithfulness guard + live `ea2885f` run)

M5 extended `fix/m5-private-impact` with 8 commits on 2026-12-29 (`c530912..051db30`): `M5_backend/faithfulness.py` (conservative extractive prompt constraint + output verification + `review_claims`), `test_m5_semantics.py`, `M5_SEMANTIC_REVIEW.md`, and new live `gemini-3.1-flash-lite` evidence `evidence/M5/live_ea2885f_tuning.json` / `live_ea2885f_blind.json` (latency 3720 / 2332 ms). M6 independently re-ran `validate_and_repair_grouping` on both `raw` payloads and the full offline suite.

**Structural / test result: PASS.** Tuning 15/15 IDs, 7 themes; blind 8/8 IDs, 5 themes; `warnings: NONE`, all `pending`, valid `m1_dropdown_preview`, no ID duplicated. 92/92 offline tests pass (`M5_backend/tests` 68 + root 18 + `M4_review` 6); `m5_regression.py` replay 7 tuning / 5 blind themes, 0 warnings. `M6_grouping/prompt_grouping_v1.1.txt` and `M5_backend/vendor_m6/` are unchanged.

**Section 6 findings resolved by M5:**
- **FB25 PASS** (blind T03): `"The deployment checklist was updated partway through the release window. Two steps were done in the old order, and the release notes listed the previous sequence."` — verbatim in both `summary_en` and `point_en`, `factual_observation`, sole ID in its theme; `resulting in` removed.
- **FB08 PASS** (tuning T04): `"Documentation updates seemed late and a few notes were unclear. Looking up setup steps occasionally slowed down onboarding and handoffs."`, `opinion_or_incomplete_info`.
- **FB15 PASS** (tuning T07 unchanged): `"The rollout was delayed. The cause was not specified."`, no identifying detail.
- **Impacts restored (verified line by line against `live_ea2885f_tuning.json` / `live_ea2885f_blind.json`):** FB22 and FB24 now reproduce their full impact sentences in `point_en`, and FB25/FB08/FB15 match the source or M5's privacy boundary as above. FB01–FB15 and FB22–FB29 show no personal-detail leaks. **Correction to the earlier v1.3 wording:** the remaining nine section-6 impact omissions/truncations are *not* all cleared in `ea2885f`. Still missing or truncated in `point_en`: FB05/FB09 (`"Integration and bug re-verification slipped to the next day, squeezing regression time"`), FB06/FB10 (`"Debugging took extra time just to separate environment issues from code bugs"`), FB11 (`"Integration testing moved to the next day and left less time for regression"`), FB28/FB29 (impact cut to `"debugging took extra time"`), FB27 (`"not the sign-off order"`), FB07 (`"It caused some delay to downstream testing tasks"`), and FB02 (`"risking rework if missed"`, note-level and also omitted in M6's reference).

**Remaining semantic items (historical snapshot of `ea2885f`; all draft-level items were cleared in `9439290` / `619253d` — see §9):**
1. **FB26 — hard v1.1 R4 violation (blind T04):** `"The design sign-off happened before the API contract was published, causing the frontend team to start against an earlier version of the contract."` Source: `"One account said the design sign-off happened before the API contract was published."` / `"The frontend team started against an earlier version of the contract."` Replace `causing` with a neutral conjunction (e.g. `"...published; the frontend team started against an earlier version of the contract."`). Both accounts remain `coexisting_view_not_adjudicated` ✓.
2. **FB27 — explicit exclusion dropped (blind T04):** `"...the frontend rework appeared to come from a separate mismatch."` omits `"not the sign-off order"` from the source impact, weakening the contrast with FB26. Restore the exclusion; keep FB26 and FB27 in separate sub-points.
3. **Tuning T03 summary — unsupported `caused`:** `"Differences between test and local environment configurations and the expiration of test accounts caused debugging delays."` Source impact says debugging took extra time to separate environment issues from code bugs, without asserting that causal link. Use a neutral topic description, and restore the FB06/FB10 impact above in `point_en`; M5's own `M5_SEMANTIC_REVIEW.md` correctly flags this for M6.
4. **Tuning T01 summary — unsupported `estimation accuracy`:** source reports criteria changes and extra checking, not degraded estimation accuracy. Remove the phrase.
5. **v1.1 R2 identical-wording guard (one pair outstanding):** FB05/FB09 and FB06/10 **already** use one shared sub-point each with both IDs and `(Reported by multiple accounts)` — compliant on ID sharing, though the explicit "identical wording" note is preferred and both points still need their impact sentences restored. Only **FB28/FB29** (blind T05) remain split into two separate sub-points with an identical-wording note; merge them into one shared sub-point with both IDs, the note and the full impact. Structurally valid (validator warnings NONE), but not rule-equivalent to M6's ChatGPT reference.
6. **Blind T01 / T05 summary wording (precision, non-blocking):** `preventing testers from logging in` (T01) is a fair neutral paraphrase of FB22's impact but drops "several testers ... verify their cases" and the next-morning pause; T01 `point_en` is already complete. `complicating debugging` (T05) generalises FB28/FB29's concrete "debugging took extra time to separate environment issues from code bugs"; see item 5 and `M6_PR5_questions_reply_v1.0.md`.

**Prompt decision (answering M5's question): NO M6 prompt or schema change.** `prompt_grouping_v1.1.txt` is VALIDATED on the ChatGPT default model (free version) in C22; changing its body would invalidate that evidence trail and all archived checksums. `M5_backend/faithfulness.py` is an M5 integration-layer constraint and belongs there; M5's own note correctly warns that `review_claims` can reject valid paraphrases or miss inferences and still needs a live run, so it should not be treated as an entailment proof.

**Merge coordination:** PR #5's branch was forked from `6135d45` and contains 6 stale M6 documentation files (deleting `M6_PR5_suggested_wording_v1.0.md` and reverting `M6_gemini_live_review_v1.0.md`, `M6_M5_interface_v1.0.md`, `M6_team_update_v1.0.md`, `file_review_notes_v1.0.md` and `test_run_metadata_v1.0.md` to pre-v1.2 wording). M6 has aligned those files on `main` with v1.3 and synced the PR branch so the merge has no M6-file conflict. M5 owns the PR merge decision.

**Cross-model status:** structural parity PASS; semantic parity still NOT established until the items above are cleared and re-reviewed. M6's v1.1 VALIDATED scope remains C22's ChatGPT default model (free version).

## 8. Formal reply to M5 `M5_SEMANTIC_REVIEW.md` (2026-12-29)

M5's "Questions for M6" (FB26–27, tuning T01/T03, blind T01/T05, FB05/09 & FB06/10, FB23–24) and the `faithfulness.py` live-run request are answered item by item, with source-text evidence and exact suggested wording, in `M6_PR5_questions_reply_v1.0.md`. All 5 question groups are covered; no M6 prompt, validator or schema change is required. The remaining edits belong to M5's guarded pipeline, and the merge decision belongs to M5 / the repository owner.

## 9. Update 2026-12-29 (16:xx) — M6 re-review of PR #5 `9439290` (live `619253d`)

M5 added 4 commits after M6's reply (`c2355de..9439290`): `source_draft` extractive rendering of points and summaries from privacy-filtered source text in `M5_backend/faithfulness.py`, the `review_claims` gate, updated `M5_backend/ai.py` / `M5_SEMANTIC_REVIEW.md` / `Verification.md`, new live `gemini-3.1-flash-lite` evidence `evidence/M5/live_619253d_tuning.json` / `live_619253d_blind.json` (latency 3858 / 17394 ms), and extended `SHA256SUMS` / `m5_regression.py` / `test_m5_semantics.py`. Each evidence file now carries `raw` (parsed model reply), `draft` (M5 source-built version) and `validated` (M6 validator result for the draft).

**Independent verification (all re-run by M6 on `9439290`):**
- M6 `validate_and_repair_grouping` on both `draft` payloads: warnings `[]`; fresh result equals the stored `validated` (themes and `m1_dropdown_preview`) exactly. Tuning 15/15 IDs, 7 themes; blind 8/8 IDs, 5 themes; all `pending`; preview 7 / 5 entries.
- Offline tests: 68 backend + 26 app/integration + 6 M4 = 100/100 pass. (M5 recorded Python 3.13 + Streamlit 1.63; M6 re-ran on its local Python 3.12 + Streamlit 1.67 because the 3.13 interpreter has no Streamlit installed.)
- `privacy.py:check_response` on FB15: PASS for both `draft` and `raw`; `evidence/M5/SHA256SUMS` matches both new files (LF-normalised).
- `m5_regression.py --saved --out replay-check` reproduces `blind.json 2d232daa…` and `tuning.json 9b2c7820…` (7 / 5 themes, 0 warnings), matching `Verification.md`.
- `M5_backend/vendor_m6/prompt_grouping_v1.1.txt` and `validate_grouping_v1.0.py` remain identical to `M6_grouping/`; PR branch `M6_grouping/` is identical to `main`; prompt, validator and schema unchanged.

**Source-faithfulness of `draft` (all 23 items, line by line): PASS.**
- Every `point_en` contains the linked source `observation` and `impact` verbatim (FB15 under M5's privacy boundary). All prior open items are cleared: FB26 has no `causing`; FB27 retains `"not the sign-off order"`; FB28/FB29 are one shared sub-point with the identical-wording note; FB05/09 and FB06/10 share a sub-point with impacts and identical-wording note; FB11 stays separate with its impact.
- No non-source causal/evaluative phrase in any `draft` theme title, `summary_en` or `point_en` (checked against the `_CLAIM` lexicon and source-sentence comparison). FB08 `point_en` no longer carries the raw `Impact:` label. FB15 is `"The rollout was delayed. The cause was not specified."` Tags are as expected (`opinion_or_incomplete_info` for FB07/FB08/FB12/FB23; `coexisting_view_not_adjudicated` for FB13/14 and FB26/27; shared pairs `factual_observation`).
- FB23/FB24 still share one theme (`API performance and documentation`) — acceptable, non-blocking (reply §1 Q5).

**Where the fix comes from — scope limit (important).** `source_draft` renders `point_en` from the privacy-filtered source text; Gemini supplies only theme membership, titles and initial tags. The draft passes because of M5's extractive integration layer, not because the model's own paraphrase is faithful. `raw` still differs:

| Tuning `raw` (Gemini 3.1 Flash Lite) | Non-source causal wording | Status |
|---|---|---|
| T01 `summary_en` | `leading to scope re-alignment and uncertainty` | flagged (`raw_wording: review required`) |
| T02 `summary_en` | `causing delays in testing schedules` | flagged |
| T03 `summary_en` | `impacting debugging efficiency` | flagged |
| 12 `point_en` | extra `Impact:` label | formatting noise; removed in `draft` |

`raw` blind has no flagged wording (`no rule triggered`); `raw` tuning points still contain every source observation/impact verbatim, but the three summaries add causal/evaluative links the source does not assert.

**Verdict for PR #5:**
- **Draft / integrated output: PASS** for structure, privacy and v1.1 R1–R4 semantics on FB01–FB15 and FB22–FB29. M6 has no remaining semantic objection to M5's saved draft.
- **Raw model output: tuning T01–T03 still fail v1.1 R4/R1** (`leading to` / `causing` / `impacting`). Cross-model semantic parity is therefore **still NOT established**; M6's v1.1 VALIDATED scope remains C22's ChatGPT default model (free version).
- **Merge:** PR #5 is `MERGEABLE` / `CLEAN` with no M6-file conflicts. M6 raises no blocker to merging; the merge decision, and the `faithfulness.py` wording-check live comparison (replay already flags the tuning `raw`), remain with M5 and the repository owner.
