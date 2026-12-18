# M6 AI Conversation Screenshot Checklist

Purpose: the division of labour requires "each role saves key AI-conversation screenshots" and submits them as "AI use evidence". This directory holds only screenshots and this note; raw outputs stay in the package root.

## Required screenshots (at least 3)

| File name | Screenshot content | What it proves |
|---|---|---|
| `M6_tuning_input_v1.0.png` | Start of the tuning round: the conversation input showing `prompt_grouping_v1.0.txt` + `feedback_tuning_FB01_FB15.json`, with model name/version and timestamp visible | Which prompt, dataset and model were used |
| `M6_tuning_output_v1.0.png` | The model's JSON answer in the same conversation (corresponding to `tuning_output_raw.json`) | The raw output was indeed produced by that model and was not rewritten |
| `M6_blind_fresh_conversation.png` | Start of the blind conversation: a fresh conversation given only the same prompt + `feedback_blind_test_FB16_FB21.json`, with no tuning output/labels/expected groupings visible, and model name/version and timestamp visible | The blind test ran in a fresh conversation with no tuning material mixed in (error-log C11) |

## Recommended additions (if possible)

- `M6_blind_output_v1.0.png`: the blind model answer, corresponding to `blind_output_raw.json`.
- `M6_validator_run_2026-12-17.png`: terminal output of running `run_validation.py`, corresponding to the two validation reports and C02.
- After the v1.1 retest: repeat the naming above with the version segment changed to `v1.1`, and prepare a NEW blind set (do not reuse FB16–FB21).

## Screenshot notes

1. The model name/version and date/time must be legible in the screenshot; this is the only reliable source for the fields currently marked [to be filled] in `test_run_metadata_v1.0.md`.
2. The conversation-start screenshot must show the complete input, not just the answer, otherwise it cannot prove the blind test had no tuning material.
3. Use the file names in the table above; input and output of the same round share the same version segment for paired verification.
4. The directory is currently empty: the screenshots listed above have not been collected and cannot be claimed as saved.

## Mapping to the metadata file

Once screenshots are available, fill the model/version and date into:
- `../test_run_metadata_v1.0.md` (two-round basic information)
- section 1 of `../M6_test_summary_v1.0.md`
- `../error_log_v1.0.csv` C11 (whether the blind test used a fresh conversation) and C12 (missing run metadata)
