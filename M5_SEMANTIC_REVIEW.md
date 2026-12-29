# PR 5 | Notes for M6

The [review](M6_grouping/M6_PR5_questions_reply_v1.0.md) caught a change in meaning in FB26. Gemini connected the sign-off and the earlier contract with "causing". The source reports both events but gives no cause.

## What changed

Gemini still picks the themes and titles. M5 now builds the discussion points from the privacy-filtered observations and impacts. This keeps the source wording even when Gemini drops a qualification. For a single point, the summary repeats that point. For a mixed theme, a flagged summary falls back to the observations.

The evidence files keep three separate fields. `raw` is the parsed model reply, `draft` is the M5 version and `validated` is the M6 validator result for that draft. Review both versions before drawing conclusions about the model.

## Replay of the earlier run

| Saved reply | Reports | Themes | Draft warnings |
| --- | ---: | ---: | ---: |
| [Tuning](evidence/M5/live_ea2885f_tuning.json) | 15 | 7 | 0 |
| [Blind](evidence/M5/live_ea2885f_blind.json) | 8 | 5 | 0 |

- FB26 and FB27 remain separate accounts. FB27 keeps "not the sign-off order".
- FB05/09, FB06/10 and FB28/29 each share a point with both IDs and an explicit same-wording note. FB11 stays separate.
- FB02 keeps the rework risk. FB07 retains the reported delay and its opinion tag. The FB08, FB15 and FB25 checks still pass.
- The tuning summaries drop "estimation accuracy" and the inferred cause of debugging delays. Blind T05 gives the full impact. The login paraphrase in FB22 no longer triggers the earlier false alarm. FB23 and FB24 can share a theme.

To reproduce the comparison from the project root, choose a new output folder and run

    python -B m5_regression.py --saved --out replay-check

This writes tuning.json, blind.json and SHA256SUMS. All 23 IDs survived validation, and the M1 preview matches the pending themes. See [test results](evidence/M5/Verification.md).

## Next review

Run both sets again with Gemini in a separate folder. M6 can then compare the new model replies with the drafts. The replay only tests the integration. Cross-model parity and merge approval are still open.
