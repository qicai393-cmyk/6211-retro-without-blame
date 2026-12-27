# M1 Action Board

2026-12-24: cross-page verification completed in the M5 integration preview combined with the M4 branch; 6 existing tests plus 1 new handoff test passed. No M1 page code changes were needed. Exact versions, results and the scope still awaiting whole-team verification are in [INTEGRATION_STATUS.md](INTEGRATION_STATUS.md).

This third page follows the design of page two. Page two saves team decisions, M5 reads them back by round, and users pick an adopted or trial decision to create an action, entering the task, owner team alias, due date and success criterion, then updating progress.

## Standalone run

Install dependencies and run from this folder.

    python -m pip install -r requirements.txt
    python -m streamlit run m1_action_board.py

On the author's Windows machine, the existing project virtual environment can be used directly.

    Set-Location 'C:\Users\lenovo\Documents\Codex\2026-11-10\ntulearn-pe6211-agile-ai-product-development'
    .\.venv_m3\Scripts\python.exe -m streamlit run .\M1_action_board\m1_action_board.py --server.address 127.0.0.1 --server.port 8502 --server.headless true --browser.gatherUsageStats false

Then open http://127.0.0.1:8502 locally. Press Ctrl+C to stop.

The demo uses synthetic decisions and keeps data only for the current session, with an explicit demo-mode notice in the UI. Database persistence and unified deployment are handled by M5.

## Integration contract for M4 and M5

Call the following function from the third page. The `retro_id` argument selects the current round; set `demo_mode=False` once real storage is connected.

    from M1_action_board.m1_action_board import render_action_board
    render_action_board(decisions, load_actions, upsert_action, retro_id=current_retro_id)

- `decisions` is read by M5 from the saved team decisions of page two for this round: `decision_id`, `theme_id`, `theme_title`, `decision_status`, `decision_text`. `retro_id` may be included; if present it must match the current round.
- Only `adopted` and `trial` decisions can create actions. `pending`, `deferred` and `rejected` are not shown in the creation entry. AI themes and options must first become a team decision.
- `load_actions()` returns the actions visible to the authorised user in the current round. If legacy records lack `retro_id`, M5 must determine their round before returning them. The page excludes records explicitly belonging to another round.
- `upsert_action(action)` inserts or updates by `action_id`, raises on failure, and must be idempotent when retried with the same ID. M5 should use transactions or version checks for concurrent editing rather than overwriting another editor's simultaneous changes by ID alone.
- Saved fields: `retro_id`, `action_id`, `decision_id`, `task`, `owner`, `due_date`, `status`, `success_criteria`, `evidence`, `created_at`, `updated_at`. Dates use `YYYY-MM-DD`; statuses are `todo`, `in_progress`, `done`.
- Legacy `id`, `due`, `criteria` and legacy Chinese status labels can still be read (see `LEGACY_STATUSES` in `m1_action_board.py`). Older actions without `decision_id` require the user to select a team decision manually; their IDs and original provenance are kept on save.
- Existing actions remain followable even if their decision is deferred or absent from this round's creation list. New actions can only be created from valid decisions of the current round.
- The form retains input on save failure and reuses `action_id` so retries do not create duplicates. After success, the user can create the next blank action card.

## Alignment with M7 export

This module provides action data; M7 performs the export. One file per round, top-level fields `retro_id`, `decisions`, `actions`. `decisions` contains only `adopted` or `trial` decisions; `actions` links to them by `decision_id`. Use an empty list when there are no actions. Owners enter their team alias.

Each exported action includes only `action_id`, `decision_id`, `task`, `owner`, `due_date`, `status`, `success_criteria`. Raw feedback, original report IDs, unselected options, follow-up questions, completion evidence and internal timestamps stay in the web app and storage.

## M5 database connection and multi-user editing

M5's implementation is on the team repository branch `m5/shared-backend`, exposing `WorkflowRepository.action_board_inputs(retro_id)`. When `M1_action_board` and `M5_backend` are present in the same local checkout, `m1_connected_app.py` in this folder can be run directly.

Opening an existing database for the first time may run M5 schema migrations; back up the database first and confirm the path and round with M5. Replace the PowerShell path below with the real shared database location.

    $env:PE6211_DB_PATH = 'C:\path\to\shared-retro.db'
    $env:PE6211_RETRO_ID = 'R01'
    .\.venv_m3\Scripts\python.exe -m streamlit run .\M1_action_board\m1_connected_app.py --server.address 127.0.0.1 --server.port 8502 --server.headless true --browser.gatherUsageStats false

This entry point only reads an existing database and uses M5 to save and read confirmed decisions and actions. Feedback creation, AI theme generation, facilitator confirmation and team decisions still come from the first two pages. It reports the current state when the database is unconfigured, the backend is missing, or no decisions exist.

When editing, the form stores the full record and `version` as opened. If another member changes the record, the user's draft is kept and direct overwrite is blocked; click "Discard draft and reload saved action" to re-enter changes. Even if another edit lands at the moment of save, M5 rejects the conflict using the original `version` and the page retains the input.

This local entry point is for trusted team members' integration testing. Public deployment, user authentication and server-side access control remain the responsibility of the integration layer.

## Offline integration tests performed

Verified on an isolated temporary SQLite database using M5 branch commit `7414ca9b73ea0c4548669d154fe706b6d88427de`, with no AI API calls and no real team records.

    python -m unittest M1_action_board.test_m5_integration -v

Three Streamlit integration tests cover reads after reopening the database, action progress updates, decision linkage and export fields, other-round isolation, and draft retention plus explicit reload on concurrent edits. M5's `test_sprint2_workflow.py` was also run: 24 tests passed.

These tests use synthetic feedback and manually constructed confirmed decisions. The actual M4 page flow, user permissions and integrated deployment still require whole-team verification.

## Current delivery scope

The standalone demo, third-page callback entry point and M5 local connection entry point are provided. M5's branch still needs to be merged into the team's unified entry point. The real M4 page flow, final user permissions and deployment still await whole-team integration testing.

The product value is turning team discussions into concrete owners, due dates and checkable success criteria so the next round can follow up by action and evidence.
