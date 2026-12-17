# M6 grouping test package v1.0

All feedback records in this package are synthetic. The tuning set is FB01–FB15. The independent blind set is FB16–FB21. Do not combine the datasets or show the blind records to the model during tuning.

## First run
1. Upload `prompt_grouping_v1.0.txt` and `feedback_tuning_FB01_FB15.json` to the AI you intend to evaluate.
2. Ask it to follow the prompt and return only the requested JSON. Save the untouched response as `tuning_output_raw.json`.
3. Review the output against `annotation_guide_v1.0.md`; record findings in `error_log_v1.0.csv`. Run the validator only after output is saved. The validator demo is illustrative, not an AI result.
4. After tuning review, start a separate new conversation for blind evaluation. Provide the same final prompt and `feedback_blind_test_FB16_FB21.json`; do not provide tuning outputs, labels, or expected groupings. Save the raw blind response separately.

No AI test runs or results are included in this package. Validator is a structural repair aid; it cannot judge semantic correctness, duplicates, conflicts, privacy, or faithful summarization. Human review is required.

## Run record (first run, prompt v1.0)
Status: raw outputs saved; machine checks done; semantic review is a draft and still needs human confirmation (see `retest_status = pending_human_review` in the error log).

Files added:
- `tuning_output_raw.json`: untouched model response for `feedback_tuning_FB01_FB15.json`.
- `blind_output_raw.json`: untouched model response for `feedback_blind_test_FB16_FB21.json` (the "盲测" output, saved without the leading note text). Whether it came from a fresh conversation without tuning material must be confirmed by the tester.
- `run_validation.py`: runs the unchanged `validate_grouping_v1.0.py` on both outputs and adds structural checks (ID coverage, status values, sub-point ID subset, title length, FB15 identity strings).
- `validation_report_tuning_v1.0.txt`, `validation_report_blind_v1.0.txt`: results of the above. Both have no validator warnings.

Files updated:
- `error_log_v1.0.csv`: C01/C02 filled; C03–C11 added for findings. `latency_ms` was not recorded and is left blank. No finding blocks use; all are low severity wording/label points for facilitator review.

Unchanged: `prompt_grouping_v1.0.txt`, `annotation_guide_v1.0.md`, `validate_grouping_v1.0.py`, both input datasets. Candidate prompt fixes are listed in the error log only; none have been applied, so there is no retest yet.

## Handoff
- `M6_test_summary_v1.0.md`: one-page summary of both rounds, limits and open items. Fields marked 【待填】 (test date, model, fresh-conversation confirmation) were not recorded and must be filled by the tester.
- `error_log_v1.0.csv` now also has C12 for the missing run metadata.
