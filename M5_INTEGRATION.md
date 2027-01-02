# Run Retro Without Blame on Windows

Open the extracted project folder containing `app.py`. Check that `python --version` works. We tested Python 3.12.14 with Streamlit 1.63.0.

## Local demo

Double-click `Start.cmd`. The first run creates a virtual environment and may need internet access to install the packages. Open http://127.0.0.1:8621 and leave the terminal running. Press Ctrl+C to stop.

The launcher disables Gemini every time. It reopens round `DEMO` in `%LOCALAPPDATA%\PE6211\retro.db`. Restarting the app keeps saved records. For a clean rehearsal, use a fresh round below.

1. Open **Export** first. In an empty round there should be no download button.
2. Under **Feedback**, enter “The release checklist changed during the sprint.” and “Two tasks needed rework.” Submit once.
3. In **Discussion**, choose **Prepare topics**. Check that the question asks when the change happened and which tasks needed rework. Save a supporting note and confirm the summary. Enter “Use a shared checklist”, select **trial**, confirm the team’s agreement and record the decision.
4. Download **reviewed_round.json** from **Export**. Keep this first copy. The decision should appear with an empty `actions` list.
5. In **Actions**, add “Link the checklist to each release task”, assign “Member A”, choose a future date and enter “Every release task has a checklist link” as the success criterion. Save and download again. Compare the action’s `decision_id` with the first file.

Review typed text before sharing. Use fictional names throughout. Adding feedback invalidates a draft. Question edits last only for the session.

## Fresh round in PowerShell

Run these commands from the project root. If you already used Start.cmd, stop it and skip the first two lines. Choose an unused round ID each time.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:PE6211_DB_PATH = Join-Path $env:LOCALAPPDATA 'PE6211\rehearsal.db'
$env:PE6211_RETRO_ID = 'REHEARSAL01'
$env:M5_GOOGLE_FREE_TIER_CONFIRMED = 'NO'
.\.venv\Scripts\python.exe -m streamlit run app.py --global.developmentMode=false --server.address=127.0.0.1 --server.port=8621 --browser.gatherUsageStats=false
```

If the port is occupied, use 8622 in both the command and browser address. A direct launch without the two PE6211 variables uses `R01` in `~/.pe6211-integration.db`.

## Offline model checks

The demo groups what you enter using local rules. The commands below instead replay saved responses against synthetic reports FB01–FB15 and FB22–FB29 in M6_grouping. Neither contacts Google.

```powershell
.\.venv\Scripts\python.exe -B m5_regression.py
.\.venv\Scripts\python.exe -B m5_regression.py --saved
```

The first uses M6’s archived outputs. The second uses the saved Gemini replies from ea2885f. A successful replay does not establish that every raw summary preserves the original meaning. See the [wording review](M5_SEMANTIC_REVIEW.md).

## Optional live grouping

Only proceed if the exact project for the dedicated Windows credential `PE6211/M5/Gemini/team-local` shows Free Tier, no linked paid billing and remaining quota for `gemini-3.1-flash-lite`. If any detail is uncertain, stay offline. Never paste a key into a command, a report or GitHub.

Stop the demo. Use the fresh-round instructions with a new ID. In that PowerShell window, set `$env:M5_USE_LEGACY_ENV_KEY = 'NO'` and replace the confirmation value `'NO'` for `M5_GOOGLE_FREE_TIER_CONFIRMED` with `'YES'` before running Streamlit. The flag records your check. It cannot verify billing.

Submit fictional feedback only. In **Discussion**, before preparing topics, review the confirmation box and select **Group once with Gemini** once. This sends the current round’s prepared reports to Google. Compare the proposed wording with each source. If the request fails, use **Prepare topics** manually. There is no automatic retry or paid fallback.

Stop with Ctrl+C and close that PowerShell window to clear the temporary settings. Use Start.cmd for the next offline demo.

[Tech stack](docs/M5_Tech_Stack.md) · [Chrome downloads](evidence/M5/Export/README.md) · [Earlier test records](evidence/M5/Verification.md)
