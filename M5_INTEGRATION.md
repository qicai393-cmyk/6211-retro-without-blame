# Integration prerequisites
Use a clean local checkout with main 6e8c8b3, PR 1 (7414ca9) and PR 2 (a766fe1) combined.
This draft keeps the changes to both pending modules in a patch to avoid competing copies.
Before running from the repository root, use LF checkout and run once:

    git apply --check M5_integration.patch
    git apply M5_integration.patch

If the check fails, stop and reconcile the upstream revisions first.
Do not merge this preview until the dependent changes have been reviewed and applied.

# PE6211 local integration preview
From the extracted directory use Python 3.13 with Streamlit 1.63.0 (tested locally).
M4 standalone requirements target 1.51.0, which was not verified here.

    python -m pip install streamlit==1.63.0
    python -m streamlit run app.py --server.address=127.0.0.1

Use synthetic data only. The default database is ~/.pe6211-integration.db.
Set PE6211_DB_PATH and PE6211_RETRO_ID for a fresh local demo.
Submit a fictional observation and impact, then Prepare topics. Each feedback becomes
a separate topic. Discussion requires supporting notes, verification and saving before
confirmation. Enter a decision, select Trial, confirm and record. In Actions create
a task and save. New submissions invalidate the active grouping.
This local test harness substitutes for M3. M2 and Gemini are not called.
No authentication, hosted deployment or M7 UI. Keep private data out of the summary.
M4 UI changes in this copy are proposed only. Notes are shared in SQLite per round,
grouping revision and theme. Only the latest notes are retained. Later note changes
do not retroactively revoke decisions. The export excludes the notes field.

## Verification
Windows Streamlit AppTest and unittest, temporary SQLite databases.
Main 6e8c8b3, M4 a766fe1, local M5 shared copy based on PR 1.
M6 prompt refreshed from main. No new live AI validation.

    python -B -m unittest discover -s M5_backend/tests
    python -B -m unittest test_flow M1_action_board.test_m5_integration
    cd M4_review
    python -B test_m4.py

57 backend + 4 combined integration + 6 M4 demo tests passed.
test_flow.py reopens the session, checks a private note, records a trial decision,
saves an action through M1 and verifies export, version conflicts and isolation.
No browser visual inspection. This preview supersedes earlier status notes in subfolders.
