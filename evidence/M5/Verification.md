# M5 test results

The [Gemini review](../../M5_SEMANTIC_REVIEW.md) covers the 15 tuning and 8 blind records from `ea2885f`. Both runs finished. M6 still needs to review the wording, especially FB26.

## Offline tests

All 92 tests passed on Windows with Python 3.13 and Streamlit 1.63.0. Run these commands from the repository root.

    python -B -m unittest discover -s M5_backend/tests
    python -B -m unittest test_m5_semantics test_acceptance test_flow M1_action_board.test_m5_integration M1_action_board.test_m4_handoff
    python -B -m unittest discover -s M4_review -p test_m4.py

| Suite | Passed | Coverage |
| --- | ---: | --- |
| Backend | 68 | SQLite storage, review workflow, privacy and validation |
| App and integration | 18 | Six M2 scenarios, Discussion, actions, export and saved Gemini responses |
| M4 | 6 | Review page |

Streamlit AppTest checked the revised checklist question without assuming a handoff. The semantic tests use saved responses and edit copies in memory for comparison. Running `python -B m5_regression.py` separately replays the archived M6 fixtures without calling Gemini.

## Earlier evidence

- [Backend checks](Offline.md) and [integration checks](Acceptance.md) record earlier runs of 57 and 74 tests. Those counts are historical.
- The [single-report smoke test](gemini_semantic_review.json) returned one pending theme for FB01. Its summary used “resulting in”, so the structural pass alone did not establish fidelity.
- The [browser walkthrough](M5_Live_Acceptance.md) and five screenshots show the earlier manual demo. They predate the revised question. The live Gemini tests ran separately.

## AI use

ChatGPT/Codex assisted with storage, the Gemini adapter, review notes, integration, follow-up rules, export, tests and the wording review. M2 supplied the scenarios. M3, M4 and M1 supplied the pages. Original Vibe Coding conversation screenshots are separate from these test records.
