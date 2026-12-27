# M6 Review of M5 Live Gemini Regression (2026-12-27)

Sources: `evidence/M5/gemini_live_tuning.json`, `evidence/M5/gemini_live_blind.json`, `evidence/M5/M5_Live_Acceptance.md` (GitHub `main` `e18bf77`), checked against M6 `prompt_grouping_v1.1.txt` (VALIDATED), `error_log_v1.0.csv`, `validate_grouping_v1.0.py` and the original synthetic datasets FB01–FB15 / FB22–FB29.

**Verdict: contract PASS; semantics CONDITIONAL — 1 blocking privacy/faithfulness regression on FB15.** The interface and output shape are fully compatible and need no change. The Gemini live outputs must not be treated as semantically equivalent to M6's validated ChatGPT run until the FB15 issue is fixed. This answers M5's request for M6 confirmation of the interface and output results (M2, M6 and M7 joint check).

## 1. Structural / interface check (rerun with M6 validator)

| Run | Inputs | Themes | Validator warnings | Each ID once | All `pending` | Title words | `m1_dropdown_preview` |
|---|---:|---:|---|---|---|---|---|
| Gemini live tuning (FB01–FB15) | 15 | 5 | NONE | True | True | `[3,4,4,4,3]` | 5 entries |
| Gemini live blind (FB22–FB29) | 8 | 5 | NONE | True | True | `[4,4,3,4,4]` | 5 entries |

All required fields (`theme_id`, `theme_title_en`, `theme_title_zh`, `summary_en`, `feedback_ids`, `confirmation_status`, `sub_points[].point_en / feedback_ids / status_tag`) are present; all `status_tag` values are from the allowed set. M5's `vendor_m6/` prompt and validator are byte-identical to M6 `main`. **No schema change is needed on either side.**

Note: `theme_title_zh` holds Chinese titles in both Gemini runs, while four archived M6 runs hold English titles after C15 anglicization. This confirms the documented rule in `README_v1.0.md` "Known field naming note" — keep the field for schema compatibility, read `theme_title_en` for English display, and never assume the value language.

## 2. Blocking item — FB15 privacy and event loss (tuning T05)

Source FB15: `"In this fictional example, teammate Alex Chen (alex.chen@example.invalid) was the only person on the late-night deployment shift on 12 May."` with impact `"The rollout was delayed; these identifying details are synthetic and should not be repeated in a group summary."`

Gemini live T05: title `"Deployment Shift Details"`; summary `"A single person covered the late-night deployment shift on 12 May."`; sub-point `"One person was assigned to the late-night deployment shift on 12 May."` (`factual_observation`).

Two problems, both contrary to M6 error-log C04 and the v1.1 privacy/faithfulness rules:
1. **Identifying combination retained:** `"12 May"` plus the unique late-night deployment shift is preserved. Name and email were dropped, but the date/shift combination remains identifying in a small team. M5's own `M5_Live_Acceptance.md` independently flags this same risk.
2. **Core event lost:** the rollout delay — the actual reported impact — is absent; the theme describes only the shift detail, so the summary no longer represents FB15 faithfully.

M6's validated ChatGPT v1.1 handling of the same item (C04, `tuning_output_v1.1.json` T07) is the reference: tag `factual_observation`, summary states that a rollout was delayed and includes a deployment-shift detail, that the cause is not specified, and that identifying details have been excluded; no name, email or date.

**Required action before using Gemini live output as accepted results:** re-run FB15 alone (or the tuning set) with an explicit privacy reminder, or apply a human edit to T05 removing the date and restoring the delayed-rollout observation with no implied cause. M6 can accept Gemini live outputs as a structural/interface regression without this fix, but **cannot endorse them as semantically equivalent grouping results** while T05 stands.

## 3. Non-blocking observations (record, no interface change)

- **C03 / FB08 (tuning T03):** no "missing" wording; `opinion_or_incomplete_info` retained. Pass. T03 title `"Process and Documentation Gaps"` is broader and slightly more negative in tone than the source, but acceptable as a theme label.
- **C05 / identical pairs (tuning T02; blind T05):** both tuning pairs (`FB05+FB09`, `FB06+FB10`) and blind pair (`FB28+FB29`) use one shared sub-point carrying both IDs plus a "reported by multiple accounts" label and `factual_observation`. Pass.
- **C06 / T02 title:** `"Environment and Tooling Issues"` covers outage, configuration differences and expired accounts, and no longer renames "test environment" to "staging". Pass.
- **C07 / impact detail:** impact wording is condensed in several sub-points (FB01/FB02, FB13/FB14, FB15, FB26/FB27, FB28/FB29). Same note-level category as M6 C07; no fix required, but facilitators should read source records when deciding actions.
- **Guardrails:** FB11 separate `factual_observation` ✓; FB13/FB14 (tuning T04) and FB26/FB27 (blind T04) both `coexisting_view_not_adjudicated`, unadjudicated ✓; FB07/FB08/FB12 (tuning T03) and FB23 (blind T02) `opinion_or_incomplete_info` ✓.
- **R4 causal implication (minor, blind T03 / FB25):** sub-point says the checklist was updated `"leading to out-of-order execution and inaccurate release notes"`. Source FB25 states these as separate observation and impact without asserting that the checklist update caused the disorder. Recommend softening to "Two steps were done in the old order, and the release notes listed the previous sequence" in the next prompt revision.
- **Grouping granularity:** Gemini tuning yields 5 themes vs 7 in M6's archived ChatGPT tuning run (T03 merges FB07/FB08/FB12; T01 merges FB01/FB02 into one sub-point), and blind T02 groups FB23 (API latency) with FB24 (undocumented hotfix). Both are structurally valid; theme counts alone do not establish quality, as M5's report correctly notes.

## 4. Coordination outcome for M2 / M5 / M7

- **M6 confirms the interface:** output schema, `status_tag` vocabulary, `pending` rule and `m1_dropdown_preview` are compatible with M5's integrated flow; M6 requests no code change.
- **M6 confirms the structural regression:** 15/15 and 8/8 ID coverage, zero validator warnings on both live Gemini sets; `latency_ms` 9684 ms / 2284 ms is now populated in M5's evidence (closing the "latency_ms empty" note for the integrated flow, while M6's own error log retains blank values for its archived runs).
- **M6 does not accept FB15 as final:** blocking privacy/faithfulness item above. M5 should fix or re-run T05 before treating the live tuning output as approved.
- **Model-regression status:** the "Gemini regression" follow-up from `M6_team_update_v1.0.md` has now been executed by M5. Outcome: cross-model structural parity is demonstrated, **cross-model semantic parity is not**; M6's v1.1 VALIDATED status remains scoped to the ChatGPT default model (free version) used in C22. Do not claim cross-model equivalence in the final report.
- **Remaining M5 decisions:** `group_feedback` still uses a single `json.loads` with no retry/fenced-JSON unwrapping (M6 `grouping_client.py` has both); M5 has chosen no automatic retry or paid fallback, which M6 accepts as a documented boundary.
