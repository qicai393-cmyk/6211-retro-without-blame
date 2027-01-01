# M5 test results

The [Gemini review](../../M5_SEMANTIC_REVIEW.md) compares the new live run on `619253d` with the earlier run on `ea2885f`. Both new replies and both M5 drafts passed structural validation. [M6 independently verified all 23 draft reports](https://github.com/qicai393-cmyk/6211-retro-without-blame/pull/5#issuecomment-8179997950), including FB15 privacy, the M1 preview and both file checksums. Raw tuning summaries T01–T03 still fail the wording check.

## Live evidence

[Blind](live_619253d_blind.json) and [tuning](live_619253d_tuning.json) are the original launcher files with a version prefix. [SHA256SUMS](SHA256SUMS) covers those two files. The hashes match the local originals. The raw sections match the saved replies, and rebuilding the drafts reproduced the validated results. Both runs retained every impact sentence after privacy filtering.

## Offline tests

All 100 tests passed on Windows with Streamlit 1.63.0. M6 reproduced the same 100 passes with Python 3.12 and Streamlit 1.67. Run these commands from the repository root.

    python -B -m unittest discover -s M5_backend/tests
    python -B -m unittest test_m5_semantics test_acceptance test_flow M1_action_board.test_m5_integration M1_action_board.test_m4_handoff
    python -B -m unittest discover -s M4_review -p test_m4.py

| Suite | Passed | Coverage |
| --- | ---: | --- |
| Backend | 68 | SQLite storage, review workflow, privacy and validation |
| App and integration | 26 | Six M2 scenarios, Discussion, actions, export and saved Gemini responses |
| M4 | 6 | Review page |

Streamlit AppTest checked the revised checklist question without assuming a handoff. The semantic tests use saved responses and edit copies in memory for comparison. Running `python -B m5_regression.py` separately replays the archived M6 fixtures without calling Gemini.

## Reproduce the M5 replay

Run `python -B m5_regression.py --saved --out replay-check` from the root. Both original replies still trigger a wording review. The source-based drafts pass the structural checks. Compare the generated SHA256SUMS with these values.

    2d232daa5aa667534bc06de45d078419877dcfee496e4ace0f0a2c3ff91431d5  blind.json
    9b2c7820407e7544127c8d08949d5c0765b29970379540d3402345deee86d9e9  tuning.json

An earlier attempt stopped with ValueError before saving a result. The subsequent run completed both sets. Only the completed run is counted above.

## Earlier evidence

- [Backend checks](Offline.md) and [integration checks](Acceptance.md) record earlier runs of 57 and 74 tests. Those counts are historical.
- The [single-report smoke test](gemini_semantic_review.json) returned one pending theme for FB01. Its summary used “resulting in”, so the structural pass alone did not establish fidelity.
- The [browser walkthrough](M5_Live_Acceptance.md) and five screenshots show the earlier manual demo. They predate the revised question. The live Gemini tests ran separately.

## AI use

ChatGPT/Codex assisted with storage, the Gemini adapter, review notes, integration, follow-up rules, export, tests and the wording review. M2 supplied the scenarios. M3, M4 and M1 supplied the pages. Original Vibe Coding conversation screenshots are separate from these test records.
