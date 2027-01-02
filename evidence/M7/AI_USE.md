# M7 AI use and test scope

ChatGPT/Codex helped organise the team's tasks, translate the Sprint 1 plan, inspect M5's implementation and prepare and run the Python tests. It also generated the synthetic example files and drafted the documentation.

The review focused on three questions.

1. Can a teammate link an action to the agreed decision without seeing the original report? The tests check decision_id and the list of permitted fields.
2. What happens before an action exists? The test checks that an eligible decision remains available with an empty actions list.
3. Can records leak across rounds? Two rounds reuse the same action and decision IDs with different text. Each export must contain only its own records.

[Automated results](../../M7_export/test_results.txt) cover eight function tests and two mocked page tests. Actual browser downloads, original AI conversation screenshots and team sign-off remain separate evidence items.
