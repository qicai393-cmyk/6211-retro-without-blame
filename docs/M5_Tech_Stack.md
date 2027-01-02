# Retro Without Blame | Sprint 1 tech stack

PE6211 Group 4 · M5

The team runs one Streamlit app on a laptop. A facilitator can collect reports, compare different accounts and record a decision before assigning work. The demo runs without an API key, so a lost connection does not interrupt a discussion once the dependencies are installed.

## What runs where

| Component | Implementation | Why we chose it |
| --- | --- | --- |
| Interface | Python 3.12.14 and Streamlit 1.63.0, tested on Windows | The feedback form, discussion, action board and export page share one entry point, `app.py`. |
| Storage | SQLite via Python’s `sqlite3` | Reopening a round restores saved work. A request ID protects against duplicate feedback submissions. |
| Grouping | Local rules for M2’s six scenarios or `gemini-3.1-flash-lite` through Google’s OpenAI-compatible endpoint | Local rules give a repeatable classroom example. Gemini can propose themes for an unfamiliar set of synthetic reports. |
| Review | M6 validation and M5 source checks, followed by facilitator review | A valid JSON response can still change the meaning of a report. |
| Handover | One JSON download per round | Each action carries its decision ID, so the team can trace a task without sharing the original report. |

## From feedback to action

M3 captures what happened and its impact separately. M5 saves both under a round ID. If another report arrives, the previous draft needs to be prepared again.

For example, a checklist changed during a sprint and two tasks needed rework. The report gives no handoff date or causal explanation. The discussion asks when the checklist changed and which tasks needed rework. The facilitator checks the source in M4 before recording the team’s decision.

Only confirmed decisions marked `adopted` or `trial` reach the action board and export. M1 records the task, owner, due date, success criteria and status. A decision can appear in the download before anyone has created an action. We leave out theme titles because they can repeat private wording. The facilitator still checks names and free text before sharing.

## Operating limits

Use fictional data only. The local app has no sign-in or role enforcement. Anyone with access to the running interface can switch pages. Keep it on loopback. Cloud hosting and classroom load testing are outside this configuration.

Gemini is optional. The operator verifies the project, billing and quota before each live session. The app cannot check the balance. It reads the dedicated key from Windows Credential Manager. A failed call leaves the reports available for manual grouping.

[Run the demo](../M5_INTEGRATION.md) · [Model wording review](../M5_SEMANTIC_REVIEW.md) · [Export checks](../evidence/M5/Export/README.md)
