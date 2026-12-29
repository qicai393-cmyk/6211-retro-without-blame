# PR 5 | Notes for M6

The [review](M6_grouping/M6_PR5_questions_reply_v1.0.md) caught a change in meaning in FB26. Gemini connected the sign-off and the earlier contract with "causing". The source reports both events but gives no cause.

## What changed

Gemini still picks the themes and titles. M5 now builds the discussion points from the privacy-filtered observations and impacts. This keeps the source wording even when Gemini drops a qualification. For a single point, the summary repeats that point. For a mixed theme, a flagged summary falls back to the observations.

The evidence files keep three separate fields. `raw` is the parsed model reply, `draft` is the M5 version and `validated` is the M6 validator result for that draft. Review both versions before drawing conclusions about the model.

## Live results on `619253d`

| Gemini 3.1 Flash Lite | Reports | Themes | Structural warnings |
| --- | ---: | ---: | ---: |
| [Tuning](evidence/M5/live_619253d_tuning.json) | 15 | 7 | 0 |
| [Blind](evidence/M5/live_619253d_blind.json) | 8 | 5 | 0 |

The new blind reply kept FB26 and FB27 separate. FB26 now reports the two events without "causing". FB27 ends with "not the sign-off order". FB28 and FB29 share one point with both IDs. Gemini put the identical-wording note in the summary. M5 also includes it in the point.

The tuning reply preserved the impact sentences, including the rework risk in FB02 and the reported delay in FB07. FB05/09 and FB06/10 each share a point. FB11 stays separate. The FB08, FB15 and FB25 checks still pass.

**For M6:** Please compare tuning T01, T02 and T03 in `raw` and `draft`. Gemini used "leading to", "causing" and "impacting" in those summaries. The draft uses the observations for T01 and T02 and the full report for T03. FB08 also includes an extra "Impact:" label in the raw point. The wording check flags the tuning reply. We have not established cross-model semantic parity.

All 23 IDs appear once at each level. The M1 preview matches the pending themes. [Test results and checksums](evidence/M5/Verification.md)

## Earlier run

To replay the [tuning](evidence/M5/live_ea2885f_tuning.json) and [blind](evidence/M5/live_ea2885f_blind.json) replies from `ea2885f` without calling Gemini, run this from the repository root with a new output directory.

    python -B m5_regression.py --saved --out replay-check
