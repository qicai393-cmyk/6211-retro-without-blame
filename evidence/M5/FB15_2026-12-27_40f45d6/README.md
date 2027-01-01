# M5 FB15 regression follow-up

Synthetic data only. AI-assisted review, pending facilitator and team review.
This package is separate from all nine artifacts at e18bf77. Those files are unchanged.
M6 independent baseline review and GitHub main at verification were both
6135d45fdb1499df5c4c80b93e7b3b8a826031dc. No upstream publication.

## Correction and evidence provenance

Original live tuning T05 retained a unique date and duty combination and lost the rollout delay.
Its structural check still passes. The new guard rejects that unedited output offline.
New live target T01 and new live tuning T06 both reference FB15. Both summary and point say
"The rollout was delayed. The cause was not specified." Both are pending, factual, and omit
the identity, contact, staffing and schedule. No team decision or human endorsement is implied.

The M5 integration reduces protected inputs to an explicitly stated event with a standard
cause caveat and asks the model to repeat it. This is a constrained integration check.
It does not show that an unaided model can anonymize the original, recover context, or match
the M6 ChatGPT validation. Unknown or complex protected events require facilitator review.
English heuristic coverage is limited. Stored originals remain local. Never send real data.
No M6 prompt, validator, schema or source fixture changed.

## Three live calls

The existing Windows PE6211 credential was used through the application client.
AI Studio showed the matching PE6211 project, Free tier, Set up billing, and model
peak usage 2/15 RPM, 2.94K/250K TPM and 2/500 RPD before testing. The configured request
model was gemini-3.1-flash-lite. One request per set, no retry or paid fallback.
Each *.raw.txt is the exact model assistant message content encoded as UTF-8,
excluding the HTTP envelope. Each *.attempt.json identifies the code and UTC start time.
The tuning.json and blind.json files include parsed responses and validator results.

| Run | Git revision | IDs | Themes | Warnings | Runtime |
| --- | --- | --- | --- | --- | --- |
| target | 3b802c4 | 1/1 | 1 | 0 on offline recheck | unrecorded |
| tuning | f138a3f | 15/15 | 6 | 0 | 2766 ms |
| blind | f138a3f | 8/8 | 4 | 0 | 2733 ms |

The target initially stopped at the M5 English-only compatibility title check.
The original response was retained. Its Chinese compatibility title accurately
describes a rollout delay. The revised allowlist accepts it offline without edits
or another target call. Tuning and blind passed the revised live path.
40f45d6 adds masked discussion source copies, a test and documentation.
Its provider behavior matches f138a3f. All three messages were checked offline
against 40f45d6 and the independent M6 validator. Every ID appears once at theme
and point level. Every theme is pending. Both title fields are populated.

## Remaining semantic observations

- FB05/09, FB06/10 and FB28/29 share points with both IDs and multiple-account wording.
  FB11 is separate. Both conflicting pairs retain unadjudicated tags.
- FB08 now turns tentative lateness into a factual assertion. FB07 retains an opinion
  tag but the wording is stronger. Tuning T01 infers an effect on estimation accuracy.
- FB25 still suggests causality. FB26/27 also use stronger causal wording than supplied.
  Some impacts are condensed. Keep these for separate review. No blanket semantic pass.

## Offline and Chrome checks

On 40f45d65dd73c17045ceb7e95bfc32a068bfd783, Python 3.12.14 and Streamlit 1.63.0,
all 85 tests passed. M6 archived replay yielded 7 tuning and 5 blind themes with zero warnings.
The Windows Start.cmd ran from a clean archive with the existing virtual environment and
isolated LOCALAPPDATA. Loopback health was OK. Chrome used manual grouping with a new synthetic
report assigned FB01. Discussion preview, expanded Compare originals and the draft hid the
date and shift while retaining the delay. Supporting notes enabled confirmation. The fictional
Trial decision became eligible, one linked action was saved, and Export showed both rows.
The JSON control was clicked but a fresh browser download could not be verified.
offline_public_export.json was regenerated using public_export on that same test database.
It omits raw reports and notes. The manual theme ID TFB01 still encodes the synthetic reference.

## Reproduce offline

From the patched checkout with the package path in PowerShell variable $evidence, run

    python -B -m unittest discover -s M5_backend/tests
    python -B -m unittest test_acceptance test_flow M1_action_board.test_m5_integration M1_action_board.test_m4_handoff
    python -B -m unittest discover -s M4_review -p test_m4.py
    python -B m5_regression.py
    $env:PYTHONPATH = (Get-Location).Path
    python -B "$evidence\independent.py" "$evidence"

M5-FB15.patch is the six-file code, documentation and test diff against 6135d45.
Use git apply --check on a clean baseline first. No credential or private launcher is included.
The local-only runner is a sibling of fb15-review under fb15-local. For a separately authorized
future live check verify the same PE6211 project, free model quota and disabled billing in AI Studio,
then from fb15-review use a new output folder and follow the confirmation prompt.

    ..\merged\.venv\Scripts\python.exe -B ..\fb15-local\verify_live.py ..\fb15-local\run2 target tuning blind
