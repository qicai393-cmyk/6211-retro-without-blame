# M1 · M4/M5 integration follow-up

Checked on 2026-12-24 using synthetic data and temporary SQLite databases only.
M1 production page code required no change for the current preview.

## Exact baseline

| Source | Revision |
| --- | --- |
| main | 9f62f887ceea10dbb47e1201dfe381d79e63c384 |
| m5/integration-preview | fa49538648fbb1bcd99a1a761a2cb1ad37055bac |
| m5/shared-backend | c5dea9ae503c41114b8c92eb2aebda886526589d |
| m4/team-discussion | a766fe1e2edee6f4f35dfa577eb30f071b31e2bd |

Combined the preview and dependency branches in an isolated checkout. Applied
M5_integration.patch once after git apply --check passed, following the
preview's M5_INTEGRATION.md. No shared database or teammate branch was changed.

## Results

Using Python 3.13.15 and Streamlit 1.68.0 in the existing project environment:

    python -B -m unittest test_flow M1_action_board.test_m5_integration -q

6 tests passed: the preview's feedback → review → team decision → action flow,
simulated lost feedback-save acknowledgment, mocked AI response, and M1 database
persistence and stale-editor draft protection.

    python -B -m unittest M1_action_board.test_m4_handoff -v

1 additional cross-page test passed:

- No Create action button before an eligible team decision exists.
- M4 review confirmation plus explicit team trial decision becomes available in M1.
- The saved action retains the actual decision_id.
- Reopening a new app session reads the saved action.
- Marking Done without evidence fails, retains task input, and leaves saved status unchanged.
- Adding evidence saves Done and persists it after reopening the database.
- Export retains Done and excludes evidence; another round has no actions.

Streamlit emitted test-context warnings and an M4 widget default/session-state
warning. They did not fail these checks; the M4 warning has not been fixed here.

## Reproduction

Prepare the combined M5 preview as described in its M5_INTEGRATION.md, including
M4/M5 dependency branches and its patch. Copy the current M1_action_board folder
into that prepared checkout. Run the commands above from its root with
Streamlit installed. The new handoff test skips if app.py is missing; a skip on
main alone is not successful integration verification.

## Remaining group work

This is a local preview, not an integrated main release. M5 coordinates merging
the dependencies, final launcher and deployment. M2 neutral questions, real M6
model output and M7 export UI still need joint acceptance. The offline fallback
assigns each feedback a separate topic; it does not validate AI grouping quality.
No live Gemini request, credentials, real feedback, authentication, mobile browser
or public deployment was tested. Automated checks exercised Streamlit state and
callbacks rather than a visual browser review.

M1 can support integration defects without rewriting the action board or changing
the agreed human-review and team-decision workflow.
