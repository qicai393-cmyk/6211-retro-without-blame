# Retro Without Blame | Local demonstration

Use fictional data only. No credentials are required. Windows with Python 3.13 on PATH:
extract all files and run Start.cmd. First launch installs Streamlit in a local virtual environment
and requires internet. Open http://127.0.0.1:8621 if needed. Stop with Ctrl+C.
Windows data persists in %LOCALAPPDATA%\PE6211\retro.db. Use a new round for a new exercise.
Other platforms: install requirements.txt in a virtual environment, then run
python -m streamlit run app.py --server.address=127.0.0.1 --server.port=8621
The default database without Start.cmd is ~/.pe6211-integration.db.
Set PE6211_DB_PATH and PE6211_RETRO_ID before manual launch to isolate a run.

## Demonstration
1. Feedback: enter "Release checklist changed" and "Tests had to be repeated". Submit once.
2. Discussion: select Prepare topics. Offline mode gives each report its own topic.
   Review the source and rule-based question. Edit or reject the suggestion if needed.
   Enter "Checked the change record", tick Information verified, then save notes.
   Confirm the summary, enter "Use a shared checklist", choose Trial, confirm with the team
   and record the decision. The checkboxes simulate human actions in this example.
3. Actions: create a task for the trial. Assign M1, a due date and a measurable criterion.
   Save. Mark Done only after entering completion evidence.
4. Export: inspect the approved decisions and actions, then download JSON.
   Check typed fields for names before sharing. The export excludes source IDs,
   raw report fields, topic titles and supporting/completion evidence.

## Boundaries
Trusted local prototype only, no login or public hosting. New feedback invalidates the current draft.
The six M2 examples guide rule-based suggestions, not trained predictions. Edits to the question
are session-only. This is an M5 proposal for M2 and M7 review. The privacy rule handles the F10
example only and is not general anonymisation. Do not send real reports. No live Gemini results
are claimed. The live option is off in Start.cmd. No automatic retry or paid fallback.
For regression setup see m5_regression.py. Review actual model outputs before claiming quality.
## Integration status
The changes from the earlier M5_integration.patch are in the source files.
Do not apply the historical patch. M2 and M7 features are M5 proposals.
See evidence/M5/Verification.md for the test scope.
