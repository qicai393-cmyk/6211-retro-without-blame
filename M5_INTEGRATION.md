# Run the local demo

On Windows, install Python 3.13 and run `Start.cmd` from the extracted project. The first launch downloads Streamlit. Open http://127.0.0.1:8621 if the browser does not open automatically. Press Ctrl+C to stop.

Use fictional feedback only. The demo runs locally without sign-in or Gemini calls. It reuses round `DEMO` in `%LOCALAPPDATA%\PE6211\retro.db`. The old integration patch is already applied.

## Try the checklist example

1. **Feedback** — Submit “The release checklist changed during the sprint.” and “Two tasks needed rework.”
2. **Discussion** — Select **Prepare topics**. Check that the question asks when the checklist changed and which two tasks needed rework. It should not assume a handoff. Review the source, save a supporting note and confirm the summary. Record “Use a shared checklist” as a trial after confirming the decision.
3. **Actions** — Assign the trial, add a due date and define success. Enter completion evidence before marking it done.
4. **Export** — Check the decisions and actions before downloading JSON. Source fields and evidence are excluded, but names can still appear in typed text.

The offline rules use M2’s six scenarios. Matching Monday access reports can share a topic. Question edits last for the session. New feedback invalidates the draft. The M2 and M7 integrations are proposals for team review.

## Start a separate round

In a virtual environment, install `requirements.txt`. Set `PE6211_RETRO_ID` and optionally `PE6211_DB_PATH` (default `~/.pe6211-integration.db`), then run

    python -m streamlit run app.py --server.address=127.0.0.1 --server.port=8621

See [backend setup](M5_backend/README.md) and [test results](evidence/M5/Verification.md).
