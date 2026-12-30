# M6 → M5 Interface Contract (v1.0)

Purpose: define the input/output contract between M6 (AI grouping) and M5 (save/read, connect web page and AI), so grouping can be wired into the facilitator confirmation page (page two). The prompt is now VALIDATED (2026-12-19, error-log C22), M6 ships a runnable call prototype (`grouping_client.py`), and the contract is implemented in M5's integrated flow (`group_feedback` / `save_grouping_draft`; see section 8). Formal whole-team approval of this contract document is still pending. M6 owns the grouping capability, the call prototype and the structural contract; it is not responsible for web integration, deployment or API keys.

## 1. Responsibility boundary

- M6 owns: the prompt (`prompt_grouping_v1.1.txt`, VALIDATED 2026-12-19), the output structure, the annotation guide, the validator, a reusable runnable call prototype (`grouping_client.py`), and test evidence.
- M5 owns: reading the current round's feedback from the page, saving/reading, deciding when to call the AI, passing results to the facilitator confirmation page, and the single run entry point.
- M6 does not own: the database, the web pages, or AI service deployment and keys. The API key, endpoint and model are supplied by the caller through environment variables (`GROUPING_API_KEY`, `GROUPING_ENDPOINT`, `GROUPING_MODEL`); M6 never hard-codes credentials.

## 2. Input contract

```json
{
  "prompt_version": "v1.1",
  "feedback_items": [
    {"id": "FB01", "observation": "...", "impact": "..."}
  ]
}
```

- `feedback_items` is the current round's feedback; `id` must be unique (format FB01, FB02, ...).
- When calling the AI, pass only the prompt text + `feedback_items`; a blind test must not include labels, expected groupings, or tuning output.
- M5 reads the current round's feedback from storage, assembles it in this structure, and calls the AI.

## 3. Output contract (AI return, must be pure JSON)

```json
{
  "themes": [
    {
      "theme_id": "T01",
      "theme_title_en": "...",
      "theme_title_zh": "...",
      "summary_en": "...",
      "feedback_ids": ["FB01"],
      "confirmation_status": "pending",
      "sub_points": [
        {"point_en": "...", "feedback_ids": ["FB01"], "status_tag": "factual_observation"}
      ]
    }
  ]
}
```

Field constraints:
- `theme_title_en`: 2–5 words; `theme_title_zh`: retained for schema compatibility; value language varies by run (English in anglicized runs, Chinese in verbatim tester/model outputs — see section 8 and `README_v1.0.md` "Known field naming note").
- `feedback_ids`: each input ID appears exactly once at theme level.
- `confirmation_status`: fixed to `pending`, changed to a final state by the facilitator confirmation page (M4).
- `status_tag` is one of: `factual_observation`, `coexisting_view_not_adjudicated`, `opinion_or_incomplete_info`.
- Use `coexisting_view_not_adjudicated` for conflicts; keep similar/near-duplicate records as separate sub-points; use `opinion_or_incomplete_info` for incomplete details.

## 4. Validation contract

Before passing results to the confirmation page, M5 runs structural repair with `validate_and_repair_grouping(feedback_items, llm_output)` from `validate_grouping_v1.0.py`:

- Returns `{warnings, themes, m1_dropdown_preview}`.
- If `warnings` is non-empty, show them to the facilitator; never swallow them silently.
- `m1_dropdown_preview` is the theme-dropdown preview structure for the action board (M1).
- The validator checks structure only (ID coverage, duplicates, status values, sub-point ownership), not semantics; semantic review still needs human confirmation.

## 5. Status and human confirmation

- AI output status is always `pending`; after the facilitator (M4) confirms/edits/rejects, M5 saves the final result.
- Do not write AI suggestions directly as confirmed conclusions.

## 6. Call prototype and M5 decisions (status as of 2026-12-27)

M6 ships `grouping_client.py` (Python 3 standard library only), a provider-agnostic reference implementation of the call pipeline. It reads the feedback JSON + prompt, calls an OpenAI-compatible chat-completions endpoint, unwraps fenced/prose-wrapped JSON, retries malformed replies, runs `validate_and_repair_grouping`, and writes validated JSON plus a `.warnings.txt` sidecar (warnings are never swallowed). A `--mode mock` path replays a saved reply through the identical parse/validate pipeline with no API key. See `README_v1.0.md` "How to run" for commands.

Status of the five items previously listed as open for M5:

1. **Call owner — Resolved by M5:** M5 owns the integrated call in `M5_backend/ai.py:group_feedback`; M6's `grouping_client.py` remains an optional reference implementation and does not select a model for the team.
2. **Failure handling — Resolved by M5 (accepted boundary):** `group_feedback` keeps a single `json.loads` with no automatic retry or paid fallback ("recoverable error + manual fallback"). M6's retry and raw-reply dump remain available as a reference, not a requirement on M5.
3. **v1.1 status — Resolved:** v1.1 is VALIDATED (2026-12-19, error-log C22, `v1.1_blind_run_verdicts_v1.0.md`); `M5_backend/vendor_m6/` is synced and byte-identical to M6 `main`, and M5 owns the switch in the integrated flow.
4. **latency_ms — Populated for the integrated flow:** M5's live regression evidence records 9684 ms (tuning) and 2284 ms (blind). M6's own archived error log intentionally keeps blanks for its historical runs, where latency was not measured.
5. **theme_title_zh value language — Documented rule (no action):** see `README_v1.0.md` "Known field naming note" — the field name is retained for schema compatibility; value language differs by run because verbatim tester/model outputs are preserved untouched. Downstream consumers should read `theme_title_en` for English display.

No M5 decision remains blocking on the M6 side; see section 8 for the FB15 resolution in PR #5 and the remaining semantic follow-ups (FB25 / FB08 / FB26).

## 7. Historical cross-branch observation (2026-12-22) — superseded by section 8

**Historical note:** this section is the factual snapshot of `main` `6e8c8b3` and `origin/m5/shared-backend` as of 2026-12-22, kept for the record. M5 has since merged into `main` (`e18bf77`); **section 8 is the current status** and takes precedence wherever this section describes an earlier state.

**M5 implementation observed at that time on branch `origin/m5/shared-backend` (since merged into `main`):**
- `M5_backend/ai.py` — `group_feedback(repository, retro_id, client, synthetic_data_confirmed=False)` sends `grouping_prompt()` + `{"feedback_items": items}` to an OpenAI-compatible endpoint, parses the reply with `json.loads`, calls `load_validator()` (`validate_and_repair_grouping`), enforces `confirmation_status == pending`, and stores the result via `repository.save_grouping_draft(...)`.
- `M5_backend/storage.py` — `save_grouping_draft(retro_id, expected_feedback, result)` requires all themes to be `pending` and rejects the save if the current-round feedback changed since it was read.
- `M5_backend/workflow.py` — `WorkflowRepository` consumes `theme_id`, `theme_title_en`, `summary_en`, `feedback_ids` and `confirmation_status` from the saved draft; `grouping_revision(draft)` fingerprints the draft so reviews cannot go stale.
- `M5_backend/vendor_m6/` — copies of `prompt_grouping_v1.1.txt` and `validate_grouping_v1.0.py`, initially pinned to upstream M6 `main` commit `c84eeac`. `M5_backend/Interface_Contract.md` explicitly cites M6's contract and includes `blind_output_v1.1_FB22_FB29_tester.json` as a test fixture.

**Compatibility verdict from M6's side (unchanged):** the M6 output contract in section 3 is a superset of what M5 stores and what M1's `test_m5_integration.py` passes to `save_grouping_draft`. The extra fields (`theme_title_zh`, `sub_points`, and the validator's `m1_dropdown_preview`) do not conflict. Line-by-line comparison showed the M5 vendor copy of the prompt **body** (after `--- PROMPT TEXT ---`) and the entire validator are byte-identical to M6's current files; the only differences were M6's later header update (DRAFT → VALIDATED) and trailing blank lines. No schema change is needed on either side.

**M2 dependency observed on `main` (unchanged):** `M2_questions/README.md` states "M6 · Grouping supplies the theme and associated feedback IDs and text." M2's 15 synthetic items use IDs `F01–F15` versus M6's `FB01–FB29`, but both share the `id / observation / impact` record shape used by M6's input contract. No joint M2–M6 run has been performed.

**Follow-ups from that snapshot (all resolved or superseded; no M6 code change required):**
1. ~~Re-sync `M5_backend/vendor_m6/`~~ **Done 2026-12-22** on `m5/shared-backend` commit `c5dea9a`: both files synced to M6 `main` `4bce3aa` (header now VALIDATED; prompt body and validator logic unchanged; M5 offline suite 57 tests OK).
2. ~~Decide JSON parsing / retry behaviour~~ **Resolved by M5** (section 6, item 2): single `json.loads`, recoverable error + manual fallback.
3. ~~Run a Gemini model regression before claiming parity~~ **Executed by M5 on 2026-12-27 and updated 2026-12-29 (`051db30`, `9439290`)**; see section 8 — structural parity PASS, FB15/FB25/FB08 resolved, `draft` output PASS for all 23 items at `619253d`, but cross-model semantic parity still NOT established (raw tuning T01–T03 causal wording).
4. ~~`latency_ms` empty~~ **Resolved** for the integrated flow: 9684 ms / 2284 ms recorded in M5 live evidence (section 6, item 4); PR #5 adds 2766 ms / 2733 ms.

## 8. Update 2026-12-27 — M5 merged to main, live Gemini regression and PR #5 reviewed by M6

M5's backend and cross-page integration are merged into `main` (`e18bf77`), with Chrome acceptance evidence under `evidence/M5/`. `M5_backend/vendor_m6/` is byte-identical to M6 `main`'s prompt and validator; no schema change is required. M5's initial live `gemini-3.1-flash-lite` regressions (`evidence/M5/gemini_live_tuning.json`, `gemini_live_blind.json`) were structurally valid (warnings NONE, 15/15 and 8/8 ID coverage, all `pending`, valid `m1_dropdown_preview`), but M6 review v1.0 found **1 blocking privacy/faithfulness regression on FB15** (the date `12 May` plus shift detail retained, rollout-delay event lost).

**PR #5 (`fix/m5-private-impact`) resolves the FB15 blocker.** `M5_backend/privacy.py` withholds matching synthetic identity/shift reports from the discussion view, sends only an allowlisted event clause with an unspecified cause to the grouping model, and fails closed on responses that alter the protected event. M6 review v1.1 (`M6_gemini_live_review_v1.0.md`, sections 2 and 4) independently confirmed: 85/85 offline tests pass; PR #5 live tuning (15/15, 6 themes) and blind (8/8, 4 themes) have warnings NONE, all `pending`, valid dropdowns; `check_response` PASS; `SHA256SUMS` 13/13 match. New T06 `Rollout Delayed` states `"The rollout was delayed. The cause was not specified."` in both summary and sub-point with no identifying detail — accepted under the documented guard scope (not a claim about unaided model anonymisation).

**Contract: PASS; cross-model semantic equivalence: still NOT established (v1.3 snapshot of `051db30`, superseded below).** M5's 2026-12-29 update (`051db30`) adds `M5_backend/faithfulness.py` and a new live Gemini run (`evidence/M5/live_ea2885f_tuning.json` / `blind.json`: 15/15 and 8/8, warnings NONE, 92/92 tests). M6 review v1.3 (`M6_gemini_live_review_v1.0.md` §7) confirms **FB25 and FB08 are fixed**; the earlier claim that all nine impact omissions were fixed and that three identical-wording pairs were split was corrected in §7/§9 — only FB22/FB24 impacts were restored in `ea2885f`, and only FB28/FB29 remained split under R2 (FB05/09 and FB06/10 already shared one sub-point each). **No M6 prompt or schema change is required** — `faithfulness.py` stays in the M5 integration layer.

**Update 2026-12-29 (v1.4 — `9439290` / live `619253d`, see `M6_gemini_live_review_v1.0.md` §9):** M5 added extractive `source_draft` rendering from privacy-filtered source text plus a `review_claims` gate. M6 independently re-ran the validator (warnings `[]`, identical to stored `validated`), 100/100 offline tests, FB15 privacy check, `SHA256SUMS` and offline replay. **The integrated `draft` output is PASS for all 23 items** under v1.1 R1–R4 and the privacy boundary, with no M6 semantic blocker to merging PR #5. **Raw Gemini tuning T01–T03 summaries still add non-source causal wording** (`leading to` / `causing` / `impacting`), and the draft pass comes from M5's integration layer rather than the model's own paraphrase fidelity, so **cross-model semantic equivalence remains NOT established**. M6's v1.1 VALIDATED scope remains the ChatGPT default model (free version) used in C22; do not claim cross-model semantic equivalence in the final report.