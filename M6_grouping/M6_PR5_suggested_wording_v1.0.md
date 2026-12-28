# M6 Suggested Wording for M5 PR #5 Semantic Follow-ups (2026-12-28, v1.0)

**Purpose:** give M5 concrete, source-faithful replacement text for the 12 items flagged in M6's P5 source-text audit (`M6_gemini_live_review_v1.0.md` v1.2, section 6) so M5 can apply the fixes in its own pipeline.

**Status and boundary:** this is advisory wording composed by M6 directly from the synthetic source reports and M6's validated ChatGPT v1.1 reference outputs. It is **not** model output, **not** an edit to M5's evidence package, and **not** a substitute for M5's live run. M5 must apply any changes through its own guarded pipeline, regenerate `evidence/M5/FB15_2026-12-27_40f45d6/*`, update `SHA256SUMS`, and re-run its test suite; M6 will re-review afterwards. FB15 is **PASS — do not alter** its T06 output.

## 1. Unsupported causes and strengthened tone (3 items)

### FB25 — blind T02 (hard violation of v1.1 R4/R1)
- Current: `"The deployment checklist was updated during the release window, resulting in steps being performed in the incorrect order and inaccuracies in release notes."`
- **Suggested `point_en` (verbatim source sentences, neutral juxtaposition):**
  `"The deployment checklist was updated partway through the release window. Two steps were done in the old order, and the release notes listed the previous sequence."`
- Keep `status_tag: factual_observation`. The T02 `summary_en` (`"Issues related to process adherence, including unreviewed production pushes and mid-release checklist updates."`) contains no causal claim and needs no change.

### FB26 — blind T03 (R4)
- Current: `"Account states design sign-off occurred before the API contract was published, causing frontend development against an earlier version."`
- **Suggested `point_en`:**
  `"One account said design sign-off happened before the API contract was published, and the frontend team started against an earlier version of the contract."`
- Keep `status_tag: coexisting_view_not_adjudicated`.

### FB08 — tuning T03 (R1)
- Current: `"Documentation updates were late and notes were unclear, slowing down onboarding and handoffs."`, `status_tag: factual_observation`
- **Suggested `point_en` (verbatim source):**
  `"Documentation updates seemed late, and a few notes were unclear. Looking up setup steps occasionally slowed down onboarding and handoffs."`
- **Suggested `status_tag: opinion_or_incomplete_info`**.

## 2. Missing or truncated impacts (9 items)

### FB05 / FB09 — tuning T02, shared sub-point
- **Suggested `point_en`:**
  `"The same wording was reported by multiple accounts: the staging environment went down twice on Wednesday afternoon during API integration testing. Integration and bug re-verification moved to the next day, leaving less time for regression."`

### FB06 / FB10 — tuning T02, shared sub-point
- **Suggested `point_en`:**
  `"The same wording was reported by multiple accounts: test environment configuration differed from local setups, and test accounts frequently expired. Debugging took extra time to distinguish environment issues from code bugs."`

### FB11 — tuning T02
- **Suggested `point_en`:**
  `"The staging environment was unavailable for most of Wednesday afternoon during API integration testing. Integration testing moved to the next day, leaving less time for regression."`

### FB28 / FB29 — blind T04, shared sub-point
- **Suggested `point_en`:**
  `"The test environment configuration differed from local setups and test accounts expired frequently. Debugging took extra time to separate environment issues from code bugs. The same wording was reported by multiple accounts."`

### FB02 — tuning T01
- **Suggested `point_en`:**
  `"Acceptance criteria were updated mid-sprint with edge cases that were not in the initial ticket. Scope had to be reconfirmed before sign-off, risking rework if missed."`

### FB22 — blind T01
- **Suggested `point_en`:**
  `"On this fictional project, the login page started showing a spinner that never stopped after the Friday release. Several testers could not log in to verify their cases, and testing for that area paused until the next morning."`

## 3. Items that need no change

FB01, FB03, FB04, FB07, FB12, FB13, FB14, FB15, FB23, FB24 and FB27 are acceptable. In particular **FB15 T06** (`"The rollout was delayed. The cause was not specified."`, `factual_observation`) passes under M5's `privacy.py` guard boundary and must remain unchanged.

## 4. Verification M6 will perform after M5 applies these

1. M6 `validate_and_repair_grouping` on regenerated `tuning.json` / `blind.json`: warnings NONE, 15/15 and 8/8 ID coverage, all `pending`, valid `m1_dropdown_preview`.
2. `privacy.py:check_response` on the protected FB15 output; `SHA256SUMS` match.
3. P5 source-text re-audit on the 23 items, with special attention to FB25 (no `resulting in`), FB08 (wording + tag), and the five shared/separate impact sentences.
4. Only then can the team consider claiming cross-model semantic equivalence.
