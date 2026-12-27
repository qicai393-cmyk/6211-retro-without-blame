# M6 → M5 Interface Contract (v1.0)

Purpose: define the input/output contract between M6 (AI grouping) and M5 (save/read, connect web page and AI), so grouping can be wired into the facilitator confirmation page (page two). The prompt is now VALIDATED (2026-12-19, error-log C22) and M6 ships a runnable call prototype (`grouping_client.py`), but the contract itself is still a PROPOSAL and must be confirmed with M5 before it is finalised. M6 owns the grouping capability, the call prototype and the structural contract; it is not responsible for web integration, deployment or API keys.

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
- `theme_title_en`: 2–5 words; `theme_title_zh`: retained for schema compatibility, currently holds English text after the 2026-12-18 anglicization.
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

## 6. Call prototype and questions to confirm with M5

M6 now ships `grouping_client.py` (Python 3 standard library only), the reusable call function this section previously listed as missing. It reads the feedback JSON + prompt, calls an OpenAI-compatible chat-completions endpoint, unwraps fenced/prose-wrapped JSON, retries malformed replies, runs `validate_and_repair_grouping`, and writes validated JSON plus a `.warnings.txt` sidecar (warnings are never swallowed). A `--mode mock` path replays a saved reply through the identical parse/validate pipeline with no API key. See `README_v1.0.md` "How to run" for commands.

Open items that still need an M5 decision:

1. **Call owner (resolved on the M6 side, pending M5 acknowledgement):** M6 provides the reusable function; M5 decides whether to wrap it centrally or call it inline. The prototype is provider-agnostic and does not select a model for the team.
2. **Failure handling (default implemented, confirm ownership):** the prototype handles timeouts (`--timeout`), HTTP errors and non-JSON returns with linear-backoff retries (`--max-retries`), and saves the raw reply to `<out>.raw.txt` before failing. M5 decides whether to surface that as a user-visible error or retry at the page layer.
3. **v1.1 status (resolved):** v1.1 passed validation on 2026-12-19 (error-log C22, `v1.1_blind_run_verdicts_v1.0.md`) and may replace v1.0 for new runs. This is a proposal to M5; M5 owns the actual switch in the integrated flow.
4. **latency_ms:** still empty in the error log. The prototype does not measure latency; if M5 needs it, time the call in the caller and write the value there.
5. **theme_title_zh value language:** see `README_v1.0.md` "Known field naming note" — the field name is retained for schema compatibility; value language differs by run because the tester's verbatim output is preserved untouched. Downstream consumers should read `theme_title_en` for English display.

## 7. Observed integration status (2026-12-22, cross-branch check)

This section records what actually exists in the GitHub repository as of `main` `6e8c8b3`; it is factual observation, not a claim that cross-module integration has been approved or tested end to end.

**M5 implementation found on branch `origin/m5/shared-backend` (not yet merged into `main`):**
- `M5_backend/ai.py` — `group_feedback(repository, retro_id, client, synthetic_data_confirmed=False)` sends `grouping_prompt()` + `{"feedback_items": items}` to an OpenAI-compatible endpoint, parses the reply with `json.loads`, calls `load_validator()` (`validate_and_repair_grouping`), enforces `confirmation_status == pending`, and stores the result via `repository.save_grouping_draft(...)`.
- `M5_backend/storage.py` — `save_grouping_draft(retro_id, expected_feedback, result)` requires all themes to be `pending` and rejects the save if the current-round feedback changed since it was read.
- `M5_backend/workflow.py` — `WorkflowRepository` consumes `theme_id`, `theme_title_en`, `summary_en`, `feedback_ids` and `confirmation_status` from the saved draft; `grouping_revision(draft)` fingerprints the draft so reviews cannot go stale.
- `M5_backend/vendor_m6/` — copies of `prompt_grouping_v1.1.txt` and `validate_grouping_v1.0.py` pinned to upstream M6 `main` commit `c84eeac`. `M5_backend/Interface_Contract.md` explicitly cites M6's contract and includes `blind_output_v1.1_FB22_FB29_tester.json` as a test fixture.

**Compatibility verdict from M6's side:** the M6 output contract in section 3 is a superset of what M5 stores and what M1's `test_m5_integration.py` passes to `save_grouping_draft`. The extra fields (`theme_title_zh`, `sub_points`, and the validator's `m1_dropdown_preview`) do not conflict. Line-by-line comparison shows the M5 vendor copy of the prompt **body** (after `--- PROMPT TEXT ---`) and the entire validator are byte-identical to M6's current files; the only differences are M6's later header update (DRAFT → VALIDATED) and trailing blank lines. No schema change is needed on either side.

**M2 dependency found on `main`:** `M2_questions/README.md` states "M6 · Grouping supplies the theme and associated feedback IDs and text." M2's 15 synthetic items use IDs `F01–F15` versus M6's `FB01–FB29`, but both share the `id / observation / impact` record shape used by M6's input contract. No joint M2–M6 run has been performed.

**Concrete follow-ups for M5 (no M6 code change required):**
1. ~~Re-sync `M5_backend/vendor_m6/`~~ **Done 2026-12-22** on `m5/shared-backend` commit `c5dea9a`: both files synced to M6 `main` `4bce3aa` (header now VALIDATED; prompt body and validator logic unchanged; M5 offline suite 57 tests OK).
2. `group_feedback` currently parses the reply with a single `json.loads`. M6's `grouping_client.py` additionally unwraps fenced/prose-wrapped JSON and retries malformed replies; M5 should decide whether to adopt that logic or keep its "recoverable error, manual fallback" behaviour.
3. M5's live client is pinned to `gemini-3.1-flash-lite`, whereas M6's validation evidence was produced with the ChatGPT default model (free version). Switching models requires a regression run on the M6 tuning and blind sets before claiming equivalent grouping quality.
4. `latency_ms` remains empty; if needed, time the call in M5 and pass the value to the error log.

## 8. Update 2026-12-27 — M5 merged to main, live Gemini regression reviewed by M6

M5's backend and cross-page integration are now merged into `main` (`e18bf77`), with Chrome acceptance evidence under `evidence/M5/`. `M5_backend/vendor_m6/` is byte-identical to M6 `main`'s prompt and validator; no schema change is required. M5 ran live `gemini-3.1-flash-lite` regressions on the M6 tuning (FB01–FB15) and blind (FB22–FB29) sets (`evidence/M5/gemini_live_tuning.json`, `gemini_live_blind.json`). M6 re-ran its validator on both: warnings NONE, 15/15 and 8/8 ID coverage, all `pending`, valid `m1_dropdown_preview`. M6's semantic review (`M6_gemini_live_review_v1.0.md`) finds **1 blocking privacy/faithfulness regression on FB15** (the date `12 May` plus shift detail is retained and the rollout-delay event is lost), plus minor non-blocking observations (FB25 causal wording, condensed impacts, coarser theme granularity). Contract: PASS; semantic equivalence across models: NOT established. M5 should fix or re-run T05 before treating the live tuning output as accepted; M6's v1.1 VALIDATED scope remains the ChatGPT default model (free version) used in C22.