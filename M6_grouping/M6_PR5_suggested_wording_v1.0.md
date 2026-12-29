# M6 Suggested Wording for M5 PR #5 (2026-12-29, v1.1 — aligned with `051db30`)

**Purpose:** give M5 concrete, source-faithful replacement text for the semantic items still open after M6 review v1.3 (`M6_gemini_live_review_v1.0.md` §7), so M5 can finish PR #5 without touching M6's prompt, validator or schema.

**Status and boundary:** advisory wording composed by M6 from the synthetic source reports and M6's validated ChatGPT v1.1 reference outputs. It is **not** model output and **not** an edit to M5's evidence package. M5 must apply changes through its own guarded pipeline, regenerate the affected live evidence and `SHA256SUMS`, and re-run its test suite; M6 will re-review afterwards. **No M6 prompt or schema change is required** — `M5_backend/faithfulness.py` stays in the M5 integration layer.

## 1. Already resolved in `051db30` — NO ACTION NEEDED

- **FB25** (blind T03): verbatim two-sentence source, no `resulting in` ✓
- **FB08** (tuning T04): `seemed` / `a few` / `occasionally` restored, `opinion_or_incomplete_info` ✓
- **FB15** (tuning T07): `"The rollout was delayed. The cause was not specified."`, no identifying details ✓
- **Nine impact omissions** from v1.0 (FB05/FB09, FB06/FB10, FB11, FB28/FB29, FB02, FB22, FB24, FB27): impacts restored ✓
- **FB07, FB13/14, FB23, FB24, FB27**: acceptable ✓

## 2. Remaining items to fix

### FB26 — blind T04 (hard v1.1 R4 violation)
- Current `point_en`: `"The design sign-off happened before the API contract was published, causing the frontend team to start against an earlier version of the contract."`
- **Suggested `point_en`:**
  `"One account said design sign-off happened before the API contract was published, and the frontend team started against an earlier version of the contract."`
- Replace `causing` with a neutral conjunction; keep `status_tag: coexisting_view_not_adjudicated`. Both FB26 and FB27 must stay in separate sub-points.

### Tuning T03 `summary_en` — unsupported `caused`
- Current: `"Differences between test and local environment configurations and the expiration of test accounts caused debugging delays."`
- **Suggested:** `"Differences between test and local environment configurations, expired test accounts, and time spent separating environment issues from code bugs."`
- Source impact never asserts that causal link; use a neutral topic description covering both sub-points.

### Tuning T01 `summary_en` — unsupported `estimation accuracy`
- Current: `"Acceptance criteria were updated after work had commenced, impacting scope alignment, estimation accuracy, and clarity of requirements."`
- **Suggested:** `"Acceptance criteria were updated after work had commenced, affecting scope alignment, verification effort, and clarity of requirements."`
- Or a shorter neutral description: `"Reports of acceptance criteria changing after work had commenced."`

### v1.1 R2 — three identical-wording pairs should share one sub-point
FB05/FB09, FB06/FB10 and FB28/FB29 currently have two separate sub-points each with a multiple-accounts note. R2 asks for **one shared sub-point containing both IDs** plus an explicit multiple-accounts note:
- **FB05/FB09:** `feedback_ids: ["FB05", "FB09"]`, `point_en`: `"The same wording was reported by multiple accounts: the staging environment went down twice on Wednesday afternoon during API integration testing. Integration and bug re-verification moved to the next day, leaving less time for regression."`
- **FB06/FB10:** `feedback_ids: ["FB06", "FB10"]`, `point_en`: `"The same wording was reported by multiple accounts: test environment config differed from local setups and test accounts frequently expired. Debugging took extra time to distinguish environment issues from code bugs."`
- **FB28/FB29:** `feedback_ids: ["FB28", "FB29"]`, `point_en`: `"The test environment configuration differed from local setups and test accounts expired frequently. Debugging took extra time to separate environment issues from code bugs. The same wording was reported by multiple accounts."`
- All keep `status_tag: factual_observation`; each ID still appears once across theme and sub-point lists.

## 3. Verification M6 will perform after M5 applies these

1. M6 `validate_and_repair_grouping` on regenerated `tuning.json` / `blind.json`: warnings NONE, 15/15 and 8/8 coverage, all `pending`, valid `m1_dropdown_preview`.
2. `privacy.py:check_response` on protected FB15 output; `SHA256SUMS` match; 92/92 offline tests pass.
3. P5 source-text re-audit: FB26 has no `causing`, T01/T03 summaries contain no unsupported claims, R2 pairs are shared sub-points.
4. Only then can M6 mark cross-model semantic parity PASS.
