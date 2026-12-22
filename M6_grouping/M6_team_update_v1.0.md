# M6 Team Update (2026-12-22)

Audience: M1, M2, M3, M4, M5 and the project lead. Purpose: state what M6 has delivered, what already exists in the repository for integration, and the specific decisions M6 needs from teammates. This is a coordination note, not a new test result.

## 1. M6 is ready to consume

- **Prompt:** `prompt_grouping_v1.1.txt` is **VALIDATED** (2026-12-19, error-log C22). v1.0 outputs are retained as the record of the first run; use v1.1 for new runs.
- **Evidence:** 22 error-log cases (C01–C22), 7 archived AI-use screenshots under `evidence/M6/`, raw outputs for all six runs, per-run verdicts and SHA-256 checksums. Validator warnings NONE on all six runs (`validation_report_all_runs.txt`, regenerable with `python run_validation.py`).
- **Runnable code (Python 3 standard library only):**
  - `grouping_client.py` — reads feedback JSON + prompt, calls an OpenAI-compatible endpoint (key/endpoint/model via `GROUPING_API_KEY` / `GROUPING_ENDPOINT` / `GROUPING_MODEL`, no stored credentials), unwraps fenced/prose JSON, retries malformed replies with linear backoff, runs `validate_and_repair_grouping`, writes validated JSON + `.warnings.txt`, and dumps the raw reply on failure. `--mode mock` replays a saved reply through the same pipeline with no API key.
  - `validate_grouping_v1.0.py` — structural repair; returns `{warnings, themes, m1_dropdown_preview}` and forces `confirmation_status = pending`.
  - `run_validation.py` — consolidated check over all six saved outputs plus v1.1-rule heuristics.
- **Output contract:** `themes[]` with `theme_id`, `theme_title_en`, `theme_title_zh` (compatibility field), `summary_en`, `feedback_ids`, `confirmation_status = pending`, `sub_points[]` (`point_en`, `feedback_ids`, `status_tag`). Full contract and responsibility boundary: `M6_M5_interface_v1.0.md`.

Quick offline verification (no key or network):
`python grouping_client.py --items feedback_tuning_FB01_FB15.json --prompt prompt_grouping_v1.1.txt --mode mock --mock-output tuning_output_v1.1.json --out validated.json`

## 2. What M6 observed in the repository on 2026-12-22

Checked against `main` `6e8c8b3` and branch `origin/m5/shared-backend` (not yet merged into `main`):

- **M5 already has a working grouping path on `m5/shared-backend`:** `M5_backend/ai.py:group_feedback()` sends the prompt + current-round feedback to an OpenAI-compatible endpoint, parses the reply, calls M6's `validate_and_repair_grouping`, requires `confirmation_status == pending`, and saves via `storage.py:save_grouping_draft()` (which rejects stale feedback). `workflow.py:WorkflowRepository` consumes `theme_id`, `theme_title_en`, `summary_en`, `feedback_ids` and `confirmation_status`, and fingerprints the draft with `grouping_revision`.
- **M5 bundled M6's prompt and validator** in `M5_backend/vendor_m6/` pinned to upstream commit `c84eeac`. Line-by-line check: the prompt **body** (after `--- PROMPT TEXT ---`) and the validator are identical to M6's current files; only the header (DRAFT → VALIDATED, fixed on M6 `74bc176`) and trailing blank lines differ. M5's `Interface_Contract.md` already cites M6's contract and uses M6's `blind_output_v1.1_FB22_FB29_tester.json` as a test fixture.
- **M1's integration test** (`M1_action_board/test_m5_integration.py`) calls `save_grouping_draft("R01", feedback, {"themes": [...]})` with the same core fields.
- **M2 explicitly depends on M6:** `M2_questions/README.md` "Planned integration" says "M6 · Grouping supplies the theme and associated feedback IDs and text." M2's `F01–F15` IDs differ from M6's `FB01–FB29`, but both use the same `id / observation / impact` record shape.

**Conclusion:** M6's output schema is a superset of what M5 stores and M1/M2 consume. No field rename or schema break is needed from M6.

## 3. What M6 needs from teammates

**M5 (4 concrete items):**
1. ~~Re-sync `M5_backend/vendor_m6/`~~ **Done 2026-12-22** on `m5/shared-backend` commit `c5dea9a`: both files synced to M6 `main` `4bce3aa` (header now VALIDATED; prompt body and validator logic unchanged; M5 offline suite 57 tests OK).
2. Decide on reply parsing: `group_feedback` currently uses a single `json.loads`. M6's `grouping_client.py` also unwraps fenced/prose JSON and retries malformed replies. Adopt that logic in M5 or keep the current "recoverable error + manual fallback" behaviour.
3. Model regression: M5 live calls are pinned to `gemini-3.1-flash-lite`, while M6's validation evidence used ChatGPT default model (free version). A regression run on the M6 tuning set (FB01–FB15) and blind set (FB22–FB29) is needed before claiming equivalent grouping quality on Gemini.
4. Confirm call ownership and failure surfacing (section 6 of `M6_M5_interface_v1.0.md`), and whether M5 will time calls and fill `latency_ms`.

**M2:** confirm whether M2 expects the theme summary/source text from M6's `sub_points[].point_en` or from `summary_en`, so the field mapping is explicit before integration.

**M1 / M4:** confirm that `m1_dropdown_preview` and `confirmation_status = pending` flow into the action board and facilitator confirmation page unchanged; M4 owns changing `pending` to a final review state.

**Whole team:** approve the M6→M5 contract in `M6_M5_interface_v1.0.md` (currently a proposal), and note that the root repository still lacks a root `.gitignore` (M6 already has its own).

## 4. Known limits to state honestly in the report

- Blind validation used 8 synthetic items in a single fresh conversation; no multi-run stability or cross-model evidence yet.
- Model identity and absolute run date are tester post-hoc statements: the archived screenshots do not show a legible model selector or an absolute date (error-log C16/C17/C20).
- `latency_ms` is empty in the error log.
- `theme_title_zh` is retained for schema compatibility but its value language differs by run (English in the anglicized runs, Chinese in the verbatim tester blind run). Downstream English display should use `theme_title_en`.
- Structural validation cannot judge semantics; confirmed semantic verdicts are documented per case in `human_confirmation_basis_v1.0.md`.
