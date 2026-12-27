# M6 grouping test package v1.0

All feedback records in this package are synthetic. The tuning set is FB01–FB15. The independent blind set is FB16–FB21. Do not combine the datasets or show the blind records to the model during tuning.

## Module summary (per root README requirement)

**What is implemented.** An AI grouping capability for retrospective feedback: two prompt versions (`prompt_grouping_v1.0.txt`, `prompt_grouping_v1.1.txt` — the latter VALIDATED 2026-12-19), the annotation guide, a structural validator (`validate_grouping_v1.0.py`) that repairs IDs and forces `confirmation_status = pending`, a runnable LLM-call prototype (`grouping_client.py`), and a consolidated validation entry point (`run_validation.py`). The package also archives the full test record: raw outputs, error log C01–C22, verdict documents, seven AI-use screenshots and their hashes. It produces themes with English titles/summaries, per-ID sub-points and status tags, plus an M1-compatible dropdown preview.

**How to run / call it.**
- Offline check of the whole pipeline (no API key needed): `python grouping_client.py --items feedback_tuning_FB01_FB15.json --prompt prompt_grouping_v1.1.txt --mode mock --mock-output tuning_output_v1.1.json --out validated.json`
- Live call to an OpenAI-compatible endpoint: set `GROUPING_API_KEY` (and optionally `GROUPING_ENDPOINT`, `GROUPING_MODEL`), then `python grouping_client.py --items <feedback.json> --prompt prompt_grouping_v1.1.txt --mode live --out validated.json`. Key/endpoint/model are read from the environment; no credentials are stored in the package.
- Re-run all structural checks: `python run_validation.py` → `validation_report_all_runs.txt` (6 rounds, v1.1 rule checks included).
- Manual test-run procedure (how the archived runs were produced) is in "First run" below.

**Dependencies.** Python 3 standard library only (`json`, `urllib`, `argparse`, `importlib`) — no pip install. A live call needs network access and an OpenAI-compatible chat-completions endpoint plus an API key supplied by the caller. Mock mode and the validator need neither.

**Not connected / open.** M5 owns the API key, the single run entry point, feedback storage and the web integration. M5's grouping path and cross-page integration are now merged into `main` (`group_feedback` + `save_grouping_draft` + vendored M6 prompt/validator, byte-identical to M6's); the M6→M5 contract in `M6_M5_interface_v1.0.md` is still awaiting formal team sign-off. M5's live Gemini regression and M6's semantic review are recorded in `M6_gemini_live_review_v1.0.md` (contract PASS; FB15 blocking semantic/privacy regression). See `M6_team_update_v1.0.md` for cross-module status. M6 does not own a database, web page, deployment or a hosted model. `latency_ms` is empty. Model identity and run date are tester post-hoc statements (no model-selector or absolute-date screenshot). The blind set has 8 synthetic items in a single run, so stability across runs/models is not tested.

## First run
1. Upload `prompt_grouping_v1.0.txt` and `feedback_tuning_FB01_FB15.json` to the AI you intend to evaluate.
2. Ask it to follow the prompt and return only the requested JSON. Save the untouched response as `tuning_output_raw.json`.
3. Review the output against `annotation_guide_v1.0.md`; record findings in `error_log_v1.0.csv`. Run the validator only after output is saved. The validator demo is illustrative, not an AI result.
4. After tuning review, start a separate new conversation for blind evaluation. Provide the same final prompt and `feedback_blind_test_FB16_FB21.json`; do not provide tuning outputs, labels, or expected groupings. Save the raw blind response separately.

The instructions and datasets above are the inputs for a test run; the saved v1.0 outputs are documented in the Run record section below. The validator is a structural repair aid; it cannot judge semantic correctness, duplicates, conflicts, privacy, or faithful summarization. Human review is required.

## Run record (first run, prompt v1.0)
Status: raw outputs saved; machine checks done; v1.0 semantic review is AI-drafted. **v1.1 is VALIDATED (2026-12-19)** after a tester-run fresh blind test on FB22–FB29 (see the 2026-12-19 block below and error-log C22). Some v1.0-era `retest_status` values remain `pending_human_review` / `confirmed_by_human` per the latest review; see the error log for the current state.

Files added:
- `tuning_output_raw.json`: model response for `feedback_tuning_FB01_FB15.json`.
- `blind_output_raw.json`: model response for `feedback_blind_test_FB16_FB21.json` (the blind output, saved without the leading note text). Whether it came from a fresh conversation without tuning material must be confirmed by the tester.
- `run_validation.py`: runs `validate_grouping_v1.0.py` on all six saved outputs (v1.0 tuning/blind, v1.1 control/tuning/fresh/tester-blind) and adds structural checks plus v1.1 rule checks; writes `validation_report_all_runs.txt`. The historical per-round reports are kept unchanged.
- `grouping_client.py`: runnable LLM-call prototype (mock + live modes); see "Module summary" above and `M6_M5_interface_v1.0.md` section 6.
- `validation_report_tuning_v1.0.txt`, `validation_report_blind_v1.0.txt`: results of the above. Both have no validator warnings.

Files updated (2026-12-17):
- `error_log_v1.0.csv`: C02 refreshed with the actual validator re-run output for both rounds; C03 annotated with the FB11 review pointer; C13 added to close the FB11 tag review (conclusion: keep `factual_observation`, do not change to `coexisting_view_not_adjudicated`). `latency_ms` remains blank because it was not recorded.
- `validation_report_tuning_v1.0.txt`, `validation_report_blind_v1.0.txt`: regenerated by the 2026-12-17 re-run. Both still have no validator warnings.

Files added (2026-12-17):
- `test_run_metadata_v1.0.md`: prompt version, datasets, model (ChatGPT default model, free version) / date (2026-12-17) recorded by the tester, raw-output filenames with SHA-256, blind-output separation and contamination check, and validator re-run summary.
- `prompt_grouping_v1.1.txt`: **VALIDATED (2026-12-19)**. Applies the grouped candidate fixes from error-log C03–C10. Used in the 2026-12-18 non-blind control run on FB16–FB21, the 2026-12-19 full tuning run on FB01–FB15, and the 2026-12-19 tester-run fresh blind test on FB22–FB29; v1.0 outputs remain the record of the first run.
- `evidence/M6/README.md`: screenshot checklist, naming convention, and (by 2026-12-18) the list of four archived screenshots with hashes and evidentiary limits.
- `M6_M5_interface_v1.0.md`: proposed input/output contract for M6 grouping to be connected by M5.

Added (2026-12-18) — v1.1 CONTROL run, NON-BLIND:
- `blind_output_v1.1_control.json`: tester re-ran the already-consumed blind set FB16–FB21 with prompt v1.1. Saved as a separate file; `blind_output_raw.json` (v1.0) was NOT overwritten.
- `validation_report_v1.1_control.txt`: structural validator result (warnings NONE, 5 themes, 6 IDs once each, no contamination).
- `v1.1_control_review_v1.0.md`: per-finding verdict on C08/C09/C10 (all three fixed in the control run, confirmed by the human review on 2026-12-19) plus scope limits.
- `error_log_v1.0.csv`: C08/C09/C10 retest status updated; C14 added for the control run.

This control run is a regression check, NOT a blind test and NOT proof of generalisation. At the time it was recorded v1.1 was DRAFT; the real validation it called for was completed on 2026-12-19 (tuning set FB01–FB15 plus a NEW blind set FB22–FB29 in a fresh conversation — see the 2026-12-19 block below). v1.1 is now VALIDATED.

Screenshots (by 2026-12-18): six AI-conversation screenshots archived in `evidence/M6/` — tuning run (`M6_tuning_run_v1.0_FB01_FB15.png`), blind run (`M6_blind_run_v1.0_FB16_FB21.png`), v1.1 control run (`M6_v1.1_control_run_FB16_FB21.png`), a blind conversation-start frame (`M6_blind_run_v1.0_conversation_start_FB16_FB21.png`, scrolled to the top showing the blind input as the first message), and and two v1.1 tuning runs (`M6_v1.1_tuning_run_FB01_FB15.png` and `M6_v1.1_tuning_run_FB01_FB15_second.png`, both prompt v1.1 + FB01–FB15, different outputs). They confirm prompt/dataset/answer per round, directly confirm v1.1 prompt use in the control run and v1.1 applied to the tuning set, and — with the tester's 2026-12-18 confirmation of the conversation-start frame — close C11 (fresh conversation). Run date recorded as 2026-12-17 by tester note (C20). They do not show the model selector or an absolute date, so model identity and absolute date remain tester statements (error-log C16/C17/C18/C20).

- `v1.1_tuning_review_template.md`: BLANK template (not a result) for judging C03–C07 after the tester's v1.1 run on FB01–FB15; includes per-case pass criteria and guardrail re-checks.

Added (2026-12-19) — full v1.1 tuning output:
- `tuning_output_v1.1.json`: the tester's complete v1.1 reply on FB01–FB15, matching the second v1.1 tuning screenshot. Screenshots remain the AI-use evidence; this JSON is the machine-checkable content evidence.
- `validation_report_tuning_v1.1.txt`: validator warnings NONE; 15 IDs each once, all pending, 7 themes, title word counts `[3,3,3,2,3,3,3]`, no FB15 identity strings, all four v1.1 rules verified.
- `v1.1_tuning_verdicts_v1.0.md`: final verdicts from the full JSON — C03/C04/C05/C06 fixed, C07 not fixed (note-level, no fix required), all guardrails hold; confirmed by the human review on 2026-12-19.
- `error_log_v1.0.csv`: C03–C07 retest status updated from the full JSON; C21 added.

This is a regression check on the already-used tuning set, not a blind test. At the time it was recorded v1.1 stayed DRAFT until a tester-run fresh blind set was validated; that validation is now complete (below).

Added (2026-12-19) — formal v1.1 blind validation, v1.1 PROMOTED TO VALIDATED:
- `blind_output_v1.1_FB22_FB29_tester.json`: the tester's verbatim v1.1 reply on the fresh unseen blind set FB22–FB29, run in a brand-new ChatGPT conversation. Saved untouched with original Chinese `theme_title_zh` values (no anglicization requested for this run); field name retained for schema compatibility.
- `evidence/M6/M6_v1.1_blind_run_FB22_FB29_tester.png`: the seventh screenshot — "New chat" scrolled to the top, dataset + `prompt_grouping_v1.1.txt` as the only first inputs, no tuning material above; fresh-conversation + v1.1-prompt + unseen-data evidence.
- `validation_report_v1.1_FB22_FB29_tester.txt`: validator warnings NONE; 8 IDs each once, all pending, title word counts `[3,3,4,5,3]`, no identity leaks, rule-2 shared-sub-point check pass, FB26/FB27 both `coexisting_view_not_adjudicated`.
- `v1.1_blind_run_verdicts_v1.0.md`: all four v1.1 rules pass and all guardrails hold on the fresh blind set — a genuine blind test, not a regression/control run. **v1.1 is therefore VALIDATED (no longer DRAFT).**
- `error_log_v1.0.csv`: C19 (assistant-run) marked superseded by C22; C22 added for the formal tester-run blind validation. 22 cases, 11 columns verified.
- Remaining limits (unchanged): screenshots show no legible model selector and no absolute date (model = ChatGPT default model, free version, and run date remain tester statements, C16/C17/C20); the blind set is 8 synthetic items in a single run, so stability is not tested.

Anglicization (2026-12-18): at the tester's request, the whole package was made English-only. The Chinese `theme_title_zh` values in the three raw outputs were replaced with matching English titles, Chinese string literals in `validate_grouping_v1.0.py` (logic unchanged) were translated, all documentation was translated, and the Chinese-named review-notes file was renamed `file_review_notes_v1.0.md`. All three validation reports were regenerated from the anglicized files with identical structural results; all affected SHA-256 values were recomputed (see `test_run_metadata_v1.0.md`). The original Chinese-language version remains in GitHub commit history; see error-log C15.

Correction (2026-12-18): at the tester's clarification, the previously mis-recorded model value "GPT-6 Luna" was replaced throughout with **ChatGPT default model (free version)**, and the tester confirmed that the relative "yesterday" timestamp in the two v1.0 screenshots refers to 2026-12-17. Both remain tester post-hoc statements; no test result was reinterpreted. See error-log C17 and the "Correction note" in `test_run_metadata_v1.0.md`.

Unchanged in content except the anglicization above: `prompt_grouping_v1.0.txt`, `annotation_guide_v1.0.md`, both input datasets, the processing logic of `validate_grouping_v1.0.py`, `tuning_output_raw.json`, `blind_output_raw.json`.

## Handoff
- `M6_test_summary_v1.0.md`: one-page summary of both rounds, limits and open items. Test date (2026-12-17) back-filled and model (ChatGPT default model, free version) corrected 2026-12-18 by the tester; fresh-conversation confirmation closed by tester screenshot (C11/C18).
- `error_log_v1.0.csv` also has C12 for missing run metadata, C13 for the closed FB11 tag review, C14 for the v1.1 control run, C15 for the anglicization record, C17 for the 2026-12-18 model/date correction, C19 for the assistant-run fresh blind set and C21 for the full v1.1 tuning JSON validation.
- `test_run_metadata_v1.0.md`: model (ChatGPT default model, free version, corrected 2026-12-18) and date (2026-12-17) recorded with both local-raw and LF-normalised SHA-256 columns; fresh-conversation confirmation closed by the tester's 2026-12-19 screenshot (C11/C18/C22). The blind raw output is saved separately and showed no tuning-material contamination.
- `file_review_notes_v1.0.md`: per-file review notes (formerly the Chinese-named file).
- `human_confirmation_basis_v1.0.md`: per-case evidence trail for every `confirmed_by_human` entry (C03–C10, C21, C22) and for the cases deliberately left pending.
- `validation_report_all_runs.txt`: consolidated structural + v1.1-rule check over all six saved outputs (regenerable with `python run_validation.py`).
- `M6_team_update_v1.0.md` (2026-12-22, updated 2026-12-27): coordination note for M1–M5 — what M6 delivers, observed M5/M2/M1 integration status, and follow-up decisions.
- `M6_gemini_live_review_v1.0.md` (2026-12-27): M6 acceptance review of M5's live Gemini regression — contract PASS, FB15 blocking privacy/faithfulness regression, non-blocking observations, and coordination outcome for M2/M5/M7.

## Known field naming note (`theme_title_zh`)

The field name `theme_title_zh` is retained in the output schema for compatibility with the prompt, validator and M1/M5 consumers. Its **value language differs by run**: the three anglicized runs (v1.0 tuning/blind, v1.1 control/tuning) hold English titles because the tester requested whole-package anglicization on 2026-12-18 (C15), while the verbatim tester blind run `blind_output_v1.1_FB22_FB29_tester.json` holds Chinese titles because untouched raw responses are preserved as evidence. Renaming the field would break the schema; overwriting the tester's verbatim output would break the evidence chain. Consumers should read `theme_title_en` for English display and treat `theme_title_zh` as a compatibility field whose content language is not guaranteed.
