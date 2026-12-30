# M6 Suggested Wording for M5 PR #5 (2026-12-29, v1.2 — aligned with `051db30` / `live_ea2885f_*`)

**Purpose:** give M5 concrete, source-faithful replacement text for the semantic items still open after M6's line-by-line source audit of `live_ea2885f_tuning.json` / `live_ea2885f_blind.json` (`M6_gemini_live_review_v1.0.md` §7, `M6_PR5_questions_reply_v1.0.md`), so M5 can finish PR #5 without touching M6's prompt, validator or schema.

**Status and boundary:** advisory wording composed by M6 from the synthetic source reports and M6's validated ChatGPT v1.1 reference outputs. It is **not** model output and **not** an edit to M5's evidence package. M5 must apply changes through its own guarded pipeline, regenerate the affected live evidence and `SHA256SUMS`, and re-run its test suite; M6 will re-review afterwards. **No M6 prompt or schema change is required** — `M5_backend/faithfulness.py` stays in the M5 integration layer.

**Status update 2026-12-29 (16:xx):** all items in §2 below were addressed by M5 in `9439290` / live `619253d` — verified PASS for the `draft` output in `M6_gemini_live_review_v1.0.md` §9. Kept for traceability; the only remaining caveat is the `raw` model wording in tuning T01–T03 (see §9).

## 1. Already resolved in `051db30` / `ea2885f` — NO ACTION NEEDED

- **FB25** (blind T03): verbatim two-sentence source, no `resulting in` ✓
- **FB08** (tuning T04): `seemed` / `a few` / `occasionally` / `Looking up setup steps` restored, `opinion_or_incomplete_info` ✓
- **FB15** (tuning T07): `"The rollout was delayed. The cause was not specified."`, no identifying details ✓
- **FB22 and FB24 impacts**: both full impact sentences restored in `point_en` ✓
- **FB23, FB13/14**: acceptable ✓
- **FB05/FB09 and FB06/10 R2 ID sharing**: each pair is one shared sub-point with both IDs and `(Reported by multiple accounts)` ✓ (impacts and explicit "identical wording" note still needed — see §2)

**Correction to v1.1 of this advisory:** the earlier statement that all nine section-6 impact omissions were restored was not supported by `live_ea2885f_*`. The impact omissions / truncations listed in §2 remain open.

## 2. Items flagged in `ea2885f` (historical; all resolved in `draft` at `9439290` / `619253d`, kept for traceability)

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

### FB27 — blind T04 (explicit exclusion dropped)
- Current `point_en`: `"The API contract was already published before the design sign-off was recorded; the frontend rework appeared to come from a separate mismatch."`
- **Suggested `point_en`:** `"Another account said the API contract was already published before the design sign-off was recorded. The frontend rework appeared to come from a separate mismatch, not the sign-off order."`
- Keep `coexisting_view_not_adjudicated`; FB26 and FB27 stay in separate sub-points.

### Remaining impact restorations (v1.1 R1/R4 faithfulness)
Append the source impact sentence to the corresponding `point_en` (neutral, no added cause):
- **FB05/FB09** (tuning T02): `"Integration and bug re-verification slipped to the next day, squeezing regression time."`
- **FB06/FB10** (tuning T03): `"Debugging took extra time just to separate environment issues from code bugs."`
- **FB11** (tuning T02): `"Integration testing moved to the next day and left less time for regression."`
- **FB28/FB29** (blind T05): `"Debugging took extra time to separate environment issues from code bugs."` (replaces the truncated `"debugging took extra time"`)
- **FB07** (tuning T04): `"It caused some delay to downstream testing tasks."` (source wording itself contains `caused`; keep `opinion_or_incomplete_info`)
- **FB02** (tuning T01): `"risking rework if missed"` — note-level; M6's own reference also omits this clause, so not a blocking item.

### Blind T01 and T05 summary wording (precision, non-blocking)
- **Blind T01 `summary_en`:** `"The login page displayed a non-stopping spinner following the Friday release, preventing testers from logging in."` → `"After the Friday release, the login page showed a spinner that did not stop. Several testers could not log in to verify their cases, and testing for that area paused until the next morning."` (`point_en` is already complete.)
- **Blind T05 `summary_en`:** remove `complicating debugging` and use `"Multiple accounts report that the test environment configuration differed from local setups, test accounts expired frequently, and debugging took extra time to separate environment issues from code bugs. The same wording was reported by multiple accounts."`

### v1.1 R2 — one identical-wording pair still needs a shared sub-point
FB05/FB09 and FB06/FB10 **already** share one sub-point each with both IDs and `(Reported by multiple accounts)`; add the explicit "identical wording" note plus the impact sentences above. Only **FB28/FB29** (blind T05) remain split into two separate sub-points and must be merged:
- **FB28/FB29:** `feedback_ids: ["FB28", "FB29"]`, `point_en`: `"The test environment configuration differed from local setups and test accounts expired frequently. Debugging took extra time to separate environment issues from code bugs. The same wording was reported by multiple accounts."`
- All keep `status_tag: factual_observation`; each ID still appears once across theme and sub-point lists.

## 3. Verification M6 will perform after M5 applies these

1. M6 `validate_and_repair_grouping` on regenerated `tuning.json` / `blind.json`: warnings NONE, 15/15 and 8/8 coverage, all `pending`, valid `m1_dropdown_preview`.
2. `privacy.py:check_response` on protected FB15 output; `SHA256SUMS` match; 92/92 offline tests pass.
3. P5 source-text re-audit: FB26 has no `causing`, FB27 restores `not the sign-off order`, T01/T03/T05 summaries contain no unsupported claims, FB28/FB29 share one sub-point, and the remaining impact sentences are restored.
4. Only then can M6 mark cross-model semantic parity PASS.
