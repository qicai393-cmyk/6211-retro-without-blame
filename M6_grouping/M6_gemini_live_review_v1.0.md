# M6 Review of M5 Live Gemini Regression (2026-12-27, v1.2 — PR #5 + P5 summary audit)

Revision history: v1.0 reviewed the first M5 live Gemini regression on `main` `e18bf77` (FB15 blocking). v1.1 adds the independent review of PR #5 (`fix/m5-private-impact`, 4 commits ending `6f6b760`, evidence package `evidence/M5/FB15_2026-12-27_40f45d6/`), which resolves the FB15 blocking item and surfaces remaining semantic follow-ups. v1.2 adds section 6: the item-by-item P5 summary audit of all 23 PR #5 items against the source text for missing impacts, unsupported causes and personal details.

Sources: `evidence/M5/gemini_live_tuning.json`, `evidence/M5/gemini_live_blind.json`, `evidence/M5/M5_Live_Acceptance.md` (`main` `e18bf77`); PR #5 `M5_backend/privacy.py`, `M5_backend/ai.py`, `app.py`, `m5_regression.py`, `M5_INTEGRATION.md`, `M5_backend/tests/test_private_impact.py`, and `evidence/M5/FB15_2026-12-27_40f45d6/*`. Checked against M6 `prompt_grouping_v1.1.txt` (VALIDATED), `error_log_v1.0.csv`, `validate_grouping_v1.0.py` and the original synthetic datasets FB01–FB15 / FB22–FB29. M6 baseline during review: `6135d45`.

**Verdict (v1.1): contract PASS; FB15 privacy/faithfulness blocker RESOLVED in PR #5 (pending merge); cross-model semantic equivalence STILL NOT established** — FB25 retains a causal implication that violates v1.1 R4/R1, FB08 only partially improved and still strengthens tentative wording, and FB26 has a comparable causal addition. PR #5 can be approved on privacy, structure and tests; the remaining items are semantic follow-ups, not interface blockers.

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

**P5 closure condition:** the three document blocks (backlog, technical notes, test records) already exist in `docs/` and `evidence/`, so P5's remaining gap is this audit's closure on the M5 side — merge PR #5 and fix at minimum FB25 (unsupported cause), then the listed impact omissions if the team wants full source fidelity. Until FB25 is corrected, cross-model semantic equivalence cannot be claimed.
