# M7 export review

The team needs to share the decisions from one retrospective and the work agreed for the next sprint. M5 implemented the export. M7 checked the fields and the download behaviour against the agreed scenarios.

## Run the checks

From the repository root, run this command with Python 3.12 or later.

```sh
python -m unittest M7_export.test_export M7_export.test_export_page -v
```

The tests use temporary SQLite databases and synthetic data. They require only the Python standard library.

## M7 automated results on a7757860

All 10 tests passed. [Run log](test_results.txt)

- Eight tests cover the public export function. Only confirmed adopted or trial decisions qualify. Multiple actions can share a decision. The latest saved status appears in the export. Rounds remain separate even when they reuse IDs.
- Two tests run the Export route in app.py with a mocked Streamlit interface. The route withholds the button when no decision qualifies. With an eligible decision, it passes valid JSON to the button both before and after an action is created.
- Compare [a trial with one action](sample_export.json) with [an adopted decision awaiting action](sample_no_actions.json). These are separate synthetic examples.

## Recommendation

Keep the separate Export page and the existing field list. Use decision_id to link each action to its decision. A manually generated title may copy a private report, so omit theme_title. Raw feedback and completion evidence are excluded, but typed names can still appear. Review free text before sharing.

## Browser checks by M5

Maurice (M5) reported that all three checks passed and shared screenshots in the team chat.

| Scenario | Observed result |
| --- | --- |
| No adopted or trial decision | The page showed a message and hid the download button. |
| Confirmed decision with no actions | The JSON download succeeded with an empty `actions` list. |
| Confirmed decision with a linked action | The JSON download succeeded. The action referenced the correct decision. |

These three manual checks are separate from M7's 10 automated tests.
