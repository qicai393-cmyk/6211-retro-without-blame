# Gemini review for PR #5

**Please keep the PR open for M6 review.** FB26 still changes the meaning of the report. The model wrote “causing”, although the source gives two separate statements.

## Live run on `ea2885f`

| Synthetic set | Records | Themes | Structural warnings |
| --- | ---: | ---: | ---: |
| [Tuning](evidence/M5/live_ea2885f_tuning.json) | 15 | 7 | 0 |
| [Blind](evidence/M5/live_ea2885f_blind.json) | 8 | 5 | 0 |

The launcher used `gemini-3.1-flash-lite`. Both files contain the parsed response and the validated draft. Repeating validation reproduced both drafts. Each ID appeared in one theme and all themes remained pending.

### What improved

- **FB08** kept “seemed”, “a few” and “occasionally”. The model tagged the point as an impression.
- **FB15** retained the rollout delay, withheld identifying details and left the cause open.
- **FB25** kept both original sentences in the summary and point. The earlier “resulting in” was gone.

### Questions for M6

| Reports | What to check |
| --- | --- |
| FB26–27 | Keep both accounts separate. FB26 adds causality. FB27 drops the explicit exclusion of sign-off order. |
| Tuning T01 and T03 | T01 introduces “estimation accuracy”. Does the source support “caused” in T03? |
| Blind T01 and T05 | Check “preventing” and “complicating” against the original observations and impacts. |
| FB05/09 and FB06/10 | Both pairs mention multiple accounts. R2 also asks for an explicit note that the wording was identical. |
| FB23–24 | Should API latency and an undocumented hotfix share a theme? |

## After the run

The updated adapter checks English summaries and points against their linked reports before saving a draft. On replay it flagged tuning T01/T03 and blind T01/T04/T05. The check can reject valid paraphrases or miss an inference. Cross-model equivalence remains unverified.

The M6 prompt file and schema are unchanged. The updated check still needs a live run. Save the next results separately so the team can compare them with this run.

[Offline tests and earlier evidence](evidence/M5/Verification.md)

