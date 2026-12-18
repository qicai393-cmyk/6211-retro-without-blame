# M6 → M5 Interface Contract (Draft v1.0)

Purpose: define the input/output contract between M6 (AI grouping) and M5 (save/read, connect web page and AI), so grouping can be wired into the facilitator confirmation page (page two). This is a draft and must be confirmed with M5 before it is finalised. M6 provides only the grouping capability and structural contract; it is not responsible for web integration or deployment.

## 1. Responsibility boundary

- M6 owns: the prompt (`prompt_grouping_v1.1.txt`, pending validation), the output structure, the annotation guide, the validator, and test evidence.
- M5 owns: reading the current round's feedback from the page, saving/reading, calling the AI, passing results to the facilitator confirmation page, and the single run entry point.
- M6 does not own: the database, the web pages, or AI service deployment and keys.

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

## 6. Questions to confirm with M5

1. AI call method: wrapped centrally by M5, or should M6 provide a reusable function? Currently M6 provides only the prompt and structural contract, no runnable script.
2. Who owns handling call failures, timeouts, and non-JSON returns.
3. Whether v1.1 passes validation and when it may replace v1.0: see `README_v1.0.md` and error-log C03–C10; do not switch to v1.1 before retesting.
4. Whether `latency_ms` should be written into feedback records; the field is currently empty in the error log.
