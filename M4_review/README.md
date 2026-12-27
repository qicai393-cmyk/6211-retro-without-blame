# Retro Without Blame · M4 Team Discussion

## Windows demo

Unzip the entire folder first. Python 3.12 is recommended. Double-click `Start_M4.cmd`; on first run it creates an isolated `.venv` in this folder and installs Streamlit over the network. Keep the black console window open; press Ctrl+C to stop. If the browser does not open automatically, use the local URL shown in the window. The script always runs in demo mode.

You can also run the following in PowerShell from the `M4_review` directory.

    python -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt
    .\.venv\Scripts\python.exe -m streamlit run m4_review_app.py --server.address=127.0.0.1

## Demo walkthrough

1. Select T01. Expand Compare originals. The two members are describing different times: when the change was recorded and when it was seen.
2. Use sample details → Save details locally. Evidence is kept only for this session. You may fill in partial content without checking "Information verified" to test saving a pending review.
3. Edit the summary, e.g. "The change was logged Monday at 17:00 and seen Tuesday at 10:00." Confirm. The facilitator can also save pending or reject.
4. Pick an option, choose Trial, check team confirmation, then Record decision. Changing a decision requires re-confirmation. Defer can be recorded after saving a pending review; deferred items do not enter the action board.
5. Switch to T02 to test a case with sufficient information. Save edits before switching themes. Demo reviews and decisions are stored in `.retro_m4/demo.sqlite3` under the user's home directory; synthetic information is sufficient. Refreshing clears unsaved edits and session-only supporting notes.
6. M4 shows the count of eligible decisions. It does not create M1 cards. The header shows stage labels only.

## M5 integration draft

The demo uses four synthetic reports and two fixed themes. No API keys or Gemini calls. Keep `M4_review` and `M5_backend` as siblings. From the group launcher use:

    from M4_review.m4_review_app import render_page
    render_page(repo, retro_id)

Pass an initialized `M5_backend.workflow.WorkflowRepository` and the same `retro_id` as M3. For a separate process set `M4_MODE=m5`, `M5_DB_PATH` to an existing absolute path to a test copy of the shared database, and `RETRO_ID` to a populated round. Launch with `python -m streamlit run m4_review_app.py` from this directory. Do not use the demo launcher for shared mode. M5 dependencies must already be installed. Test on a copy first. This mode writes reviews and decisions; there is no automatic fallback to demo.

Read `get_review_context`, `list_feedback`, `list_reviews` and `list_decisions`. Store revisions and expected versions on writes. Refresh after conflicts. The source feedback IDs come from the theme. Only confirmed reviews with explicit team approval qualify for `trial`/`adopted`. `deferred` stays in discussion. Editing a review may invalidate the eligibility of an earlier decision; reconfirm if appropriate.

Optional `render_page` keywords for the group launcher:

- `analyze` is a callable taking `retro_id` and saving a fresh grouping before returning. Without it M4 reads existing themes.
- `extras` is keyed by theme ID. Example: `{"T01":{"question":"When was it posted?","options":["Record the timestamp.","Request acknowledgement."]}}`. Supply an empty question string for a verified no-question case. Absent data defaults to manual verification. Options are plain strings. Connect M2/M6 here.
- Notes are session-only in demo mode and are never silently added to the shared summary. Confirm the verified conclusion in the editable summary. The additional evidence gate is an M4 proposal; M5 does not persist a dedicated evidence field in the reviewed contract.
- This module does not implement permissions or deployment. Embedded mode uses some page-wide CSS; verify styling with M3 during integration.

## Checks

From this folder run `python test_m4.py -v` with the installed environment. Tests use temporary databases. See `TEST_RESULTS.txt` for the local run. Live M5, Gemini, Windows launcher and cross-page integration were not tested.

Inter font distributed under SIL OFL 1.1. See `assets/OFL.txt`.

### Verification prompt

Pass an optional `verification_en` string per theme in `extras` or the theme itself, alongside `question`. A nonempty point or question triggers verification. For sufficient evidence pass an empty question with no point. If the integration supplies no context the UI requests manual verification. The prompt follows saved evidence in this session. Editing evidence or unchecking verification restores it. No individual report is flagged.
