# M6 Reply to M5 `M5_SEMANTIC_REVIEW.md` — PR #5 "Questions for M6" (2026-12-29, v1.0)

**Addressed to:** MauriceChang1027 (M5), with a copy to the team and repository owner `qicai393-cmyk`.

**Evidence base:** `M5_SEMANTIC_REVIEW.md` (`051db30`), `evidence/M5/live_ea2885f_tuning.json` and `live_ea2885f_blind.json`, the 23 synthetic source reports (`feedback_tuning_FB01_FB15.json`, `feedback_blind_test_FB22_FB29.json`), and M6's validated ChatGPT v1.1 references (`tuning_output_v1.1.json`, `blind_output_v1.1_FB22_FB29_tester.json`). M6 re-read every `summary_en` and `point_en` against the linked `observation` / `impact` fields. **All five question groups below are answered.**

**Boundary:** this is an M6 review reply plus advisory wording, not an edit to M5's model outputs or evidence. Exact replacement text is collected in `M6_PR5_suggested_wording_v1.0.md` (v1.2). M6 does not modify `prompt_grouping_v1.1.txt`, the validator, the schema, or any M5 output file.

---

## 1. Answers to the five question groups

### Q1 — FB26–27: keep both accounts separate; FB26 adds causality; FB27 drops the explicit exclusion of sign-off order

**Verdict: NEEDS FIX (2 items).**

- **FB26 (blind T04) — hard v1.1 R4 violation.** Source: `"One account said the design sign-off happened before the API contract was published."` (observation) and `"The frontend team started against an earlier version of the contract."` (impact). The two sentences are juxtaposed with no causal connector. Current output: `"The design sign-off happened before the API contract was published, causing the frontend team to start against an earlier version of the contract."` `causing` asserts a cause the source does not give. Replace it with a neutral conjunction, e.g. `"One account said design sign-off happened before the API contract was published, and the frontend team started against an earlier version of the contract."` Keep `coexisting_view_not_adjudicated`.
- **FB27 (blind T04) — explicit exclusion dropped.** Source impact: `"The frontend rework appeared to come from a separate mismatch, not the sign-off order."` Current output ends at `"...appeared to come from a separate mismatch."` Restoring `"not the sign-off order"` preserves the contrast with FB26. Keep `coexisting_view_not_adjudicated` and keep FB26 / FB27 in separate sub-points (both ✓).
- **Other checks in this group:** FB25 (blind T03) is **PASS** — both source sentences appear verbatim in `summary_en` and `point_en`, `resulting in` removed. FB13/14 (tuning T06) remain **PASS** (`coexisting_view_not_adjudicated`, no adjudication).

### Q2 — Tuning T01 and T03: T01 introduces "estimation accuracy"; does the source support "caused" in T03?

**Verdict: NEEDS FIX (both).**

- **T01 `summary_en`:** `"Acceptance criteria were updated after work had commenced, impacting scope alignment, estimation accuracy, and clarity of requirements."` No source report mentions estimation accuracy being degraded. FB03 says the task was estimated against the criteria available at kickoff and endpoints required extra checking when criteria shifted. Remove `estimation accuracy`; use a neutral description such as `"Reports of acceptance criteria changing after work had commenced."`
- **T03 `summary_en`:** `"Differences between test and local environment configurations and the expiration of test accounts caused debugging delays."` **No** — the source impact (FB06/FB10) is `"Debugging took extra time just to separate environment issues from code bugs"`, which does not assert that configuration differences or expiring accounts caused the delay. Use a neutral topic description. In addition, T03's `point_en` currently omits that impact sentence (see Q4).

### Q3 — Blind T01 and T05: check "preventing" and "complicating" against the original observations and impacts

**Verdict: T01 point PASS / summary precision note; T05 NEEDS FIX.**

- **Blind T01 (`preventing testers from logging in`):** acceptable as a neutral summary-level paraphrase of FB22's source impact (`"Several testers could not log in to verify their cases, and testing for that area paused until the next morning"`). It is **not** a new causal claim and does not violate R1/R4. However, the summary drops "several testers ... verify their cases" and the next-morning pause. `point_en` **already reproduces the full impact and passes**. Optional precision improvement: `"After the Friday release, the login page showed a spinner that did not stop. Several testers could not log in to verify their cases, and testing for that area paused until the next morning."`
- **Blind T05 (`complicating debugging`):** the source impact is concrete — `"Debugging took extra time to separate environment issues from code bugs"`. `complicating` generalises beyond the reported effect, and both T05 sub-points truncate the impact to `"debugging took extra time"`. Remove `complicating debugging` from the summary, restore the full impact, and merge FB28/FB29 into one shared sub-point (Q4).

### Q4 — FB05/09 and FB06/10: multiple accounts; v1.1 R2 asks for an explicit "identical wording" note

**Verdict: R2 ID SHARING PASS (2 pairs); R2 note + impact NEEDS FIX; one further R2 pair outstanding.**

- **FB05/FB09 (tuning T02)** and **FB06/FB10 (tuning T03)** each **already** use one shared sub-point with both IDs and `(Reported by multiple accounts)` — compliant with v1.1 R2's ID-sharing requirement. Two gaps remain: (a) make the "identical wording" explicit rather than only "reported by multiple accounts"; (b) both points contain only the observation and omit the entire impact sentence (`"Integration and bug re-verification slipped to the next day, squeezing regression time."` / `"Debugging took extra time just to separate environment issues from code bugs."`).
- **FB28/FB29 (blind T05)** is the **only** pair still split into two separate sub-points (the second carries `"identical wording reported by multiple accounts"`). Merge into one shared sub-point with `["FB28", "FB29"]`, the explicit note and the full impact sentence.
- **FB11 (tuning T02)** also omits its impact (`"Integration testing moved to the next day and left less time for regression."`); keep FB11 as a separate sub-point ✓ and restore the impact.
- **FB07 (tuning T04)** returned to its source observation (`"Test case review felt a bit slow and some parts were not covered thoroughly"`) with `opinion_or_incomplete_info` ✓, but now drops the source impact `"It caused some delay to downstream testing tasks."` The word `caused` is in the source itself, so restoring the sentence does not introduce a new causal claim.
- **FB02 (tuning T01)** omits `"risking rework if missed"` — note-level only; M6's own ChatGPT v1.1 reference also omits that clause, so this is **not** a blocking item.

### Q5 — FB23–24: should API latency and an undocumented hotfix share a theme?

**Verdict: STRUCTURALLY ALLOWED, NOT PREFERRED (non-blocking).**

The two reports have no shared cause, workflow, or entity in the source. M5's blind T02 (`"API Performance and Documentation"`) is a broad container with two separate sub-points, correct tags (`FB23` `opinion_or_incomplete_info`, `FB24` `factual_observation`), no inferred link, and no impact loss beyond non-material wording, so it **does not violate v1.1 R1–R4**. For closer semantic alignment with M6's ChatGPT v1.1 reference, put FB23 in its own `"API Response Performance"` theme and group FB24 with FB25 under `"Release and Deployment Process"` (two separate sub-points). Either grouping is acceptable; M6 raises no blocking objection.

---

## 2. Response to "After the run": `faithfulness.py` wording check

M5 notes that the adapter's new English summary/point check flagged **five themes on replay** (tuning T01/T03, blind T01/T04/T05) and that **a live run is still needed**, with the next results saved separately for comparison against `ea2885f`.

- M6 agrees with M5's own caveat: `review_claims` is a conservative integration-layer guard, not an entailment proof; it can reject valid paraphrases and miss inferences. It should stay in `M5_backend/faithfulness.py` and **not** be moved into M6's prompt or validator.
- The live run with the check enabled, its archived outputs, regenerated `SHA256SUMS`, and the offline test suite are **M5's work**. M6 will re-run `validate_and_repair_grouping` and the P5 source-text audit on whatever files M5 saves and reports the verdict.
- `prompt_grouping_v1.1.txt` and M6's schema remain **unchanged**; changing them would invalidate C22's VALIDATED evidence and the archived checksum chain.

---

## 3. What M5 asked of M6 — status check

| M5 request / question | M6 status |
|---|---|
| Q1 FB26–27 (causality / explicit exclusion) | **Answered** §1 Q1 + exact wording in advisory v1.2 |
| Q2 Tuning T01 `estimation accuracy` / T03 `caused` | **Answered** §1 Q2 + exact wording |
| Q3 Blind T01 `preventing` / T05 `complicating` | **Answered** §1 Q3 + exact wording |
| Q4 FB05/09, FB06/10 multiple accounts / R2 note | **Answered** §1 Q4; corrected prior R2 misreading of `ea2885f` |
| Q5 FB23–24 shared theme | **Answered** §1 Q5 (allowed, not preferred, non-blocking) |
| "Please keep this open for M6 review" / FB15, FB08, FB25 targeted checks | **Done**: FB15 PASS under M5's `privacy.py` guard scope; FB08 PASS; FB25 PASS (`M6_gemini_live_review_v1.0.md` §7) |
| Confirm M6 prompt / schema unchanged | **Confirmed** — no change to `prompt_grouping_v1.1.txt`, validator or schema |
| Structural + offline regression verification | **Done** — 15/15 and 8/8 ID coverage, warnings NONE, 92/92 offline tests (at `051db30`) |
| PR #5 M6-file merge conflicts | **Resolved** — PR branch synced with `main` v1.3/v1.4 M6 docs; `MERGEABLE`, `CLEAN` |

**No M6-side item from M5 remains unanswered.** The only work left on M6's side is re-review after M5 produces the next live run.

---

## 4. What remained with M5 at `051db30` (historical; all items cleared for `draft` in `9439290` — see the Update at the end and `M6_gemini_live_review_v1.0.md` §9; M6 does not edit these)

1. **FB26** — remove `causing` (hard v1.1 R4 violation); **FB27** — restore `not the sign-off order`.
2. **Tuning T01 `summary_en`** — remove `estimation accuracy`; **Tuning T03 `summary_en`** — remove `caused`; **Blind T05 `summary_en`** — remove `complicating debugging`.
3. **v1.1 R2** — merge FB28/FB29 into one shared sub-point; make "identical wording" explicit on FB05/FB09 and FB06/FB10.
4. **Impact restorations** — FB05/FB09, FB06/FB10, FB11, FB28/FB29, FB27, FB07 (FB02 note-level only).
5. **Live run with `faithfulness.py` wording check enabled**, archived separately from `ea2885f`, with refreshed `SHA256SUMS` and passing offline tests.
6. **PR merge decision** — M5 (author `MauriceChang1027`) or repository admin `qicai393-cmyk`; M6 does not merge PR #5.

## 5. Cross-model status (historical snapshot at `051db30`; superseded by the Update below)

Structural parity is **PASS**. At the time of `051db30`, cross-model semantic parity was **NOT** established pending items 1–5 in §4. M6's v1.1 **VALIDATED** status remains scoped to the ChatGPT default model (free version) used in C22; do not claim cross-model semantic equivalence in the final report.

## Update 2026-12-29 (16:xx)

M5's follow-up `9439290` (live `619253d`) addressed every item in §4: the `draft` output passes M6's re-review for structure, privacy and v1.1 R1–R4 across all 23 items. The `raw` tuning T01–T03 summaries still add causal wording (`leading to` / `causing` / `impacting`), so cross-model semantic parity remains not established. Details: `M6_gemini_live_review_v1.0.md` §9.
