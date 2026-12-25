# M5 Sprint 2 storage increment - local draft

## Baseline and scope

Original team allocation assigns M5 shared saving/reading, connecting the
web modules and AI, and coordinating a single run entry point. Read-only
check of team main: commit c84eeac166f5c76652e493395cac7bb1eb969400; no
open PR returned by the connector. M1 action-board source and README
are available at this commit. The M6 contract is draft. M3's demo was
present in a historical commit, but its README/source did not resolve at
the pinned main; M4/M7 README paths also did not resolve. Do not treat
historical or missing modules as current integration. No remote writes.

Current increment extends M5's P0 SQLite layer in a separate
`WorkflowRepository`. No changes to the P0 archive, other members' code,
provider key, Gemini model, billing, prompt or validator.

## Proposed M4/M5 contracts

- `get_review_context(retro_id)`: the current pending draft and SHA-256
  grouping revision. A changed draft invalidates a stale review.
- `save_review(retro_id, theme_id, review, expected_version)`: proposed
  review_status = pending/confirmed/rejected; permits facilitator text
  edits but derives original feedback IDs from the current draft.
  review requires grouping_revision, review_status; optional theme_title,
  summary. Version 0 creates a record, version N updates it; exact retry
  is idempotent. Save of a stale version with different data raises ConflictError.
- `save_decision(retro_id, decision, expected_version)`: preserves source
  grouping revision/theme review version and explicit team_confirmed flag.
  Required fields: decision_id, theme_id, grouping_revision, review_version,
  decision_status, decision_text, team_confirmed. adopted/trial requires a
  confirmed review and explicit team confirmation. New decisions must use
  the current grouping; historical confirmed decisions remain durable.
- `list_reviews(retro_id, grouping_revision)`, `list_decisions(retro_id)`.
- Decisions remain scoped by retro_id and cannot silently relink to another
  theme; existing actions can be followed up when a decision is deferred.
- The current implementation trusts its caller. Explicit team_confirmed
  is a data gate, NOT authentication or proof of a genuine team vote. M4
  must enforce the actual user flow and authorization.

## Verified M1 callback compatibility

At the pinned team commit M1 accepts:
```python
render_action_board(decisions, load_actions, upsert_action, retro_id=current_retro_id)
```
M5 provides:
```python
from M5_backend.workflow import WorkflowRepository
repo = WorkflowRepository("data/retro.db")
decisions, load_actions, upsert_action = repo.action_board_inputs(current_retro_id)
# When the team app imports its existing M1 module:
render_action_board(decisions, load_actions, upsert_action,
                    retro_id=current_retro_id, demo_mode=False)
```
The functions are tested independently of Streamlit. The current M1 source
copies **original into the saved action, so the backend version metadata
can be passed through. A separate joint UI change/test is required: retain
the version at editor-open time across Streamlit reruns, not a refreshed
version paired with stale widget values. The backend conflict test does not
prove full UI concurrency. Do not silently override a conflict.
Existing legacy actions without decision_id need a team-approved migration
plan; this increment does not guess their association.

## Proposed M7 export boundary

`export_reviewed_round(retro_id)` returns retro_id, decisions, actions.
Only current eligible adopted/trial decisions and linked actions enter
the export; no raw feedback, feedback IDs, evidence, timestamps, review
versions or internal revision hashes are exported. Each round is isolated.
M7 must confirm the final export contract and own the presentation.

## Tests
See ../evidence/M5/Offline.md.

## P0 semantic result - contract qualification discovered in this review

The saved real Gemini smoke remains structurally valid and its Chinese
title is semantically equivalent to English. However, the M6 draft
contract specifies that theme_title_zh currently retains English for
legacy schema compatibility after anglicization. The P0 response contains
Chinese in this field. This is a contract-alignment observation, not a
wrong source link or meaning error. Preserve the original JSON; confirm
with M6 whether to accept bilingual values or normalize the legacy field.
No silent rewrite, re-test, or provider call was performed.

## Remaining for actual Sprint 2 integration

1. Confirm these M4 decision/review field names and status values with the
   team; agree how to handle decision changes and new grouping revisions.
2. Obtain the current M3/M4/M7 modules and M2 neutral-question interface.
3. Wire the shared SQLite repository into the existing Streamlit pages
   using a single round selection and authenticated session.
4. Jointly test M1 editor-open optimistic version, save-failure UI
   behavior, permissions and cross-session use; agree startup and
   deployment. No deployment or UI integration is claimed.
5. Collect original test/Vibe Coding screenshots with only the relevant
   area visible; no timestamp, secret, or unrelated identifying data.

Sources:
- Group Meeting/initial allocation and PE6211_Codex work guide (local).
- https://github.com/qicai393-cmyk/6211-retro-without-blame/blob/c84eeac166f5c76652e493395cac7bb1eb969400/M1_action_board/README.md
- https://github.com/qicai393-cmyk/6211-retro-without-blame/blob/c84eeac166f5c76652e493395cac7bb1eb969400/M1_action_board/m1_action_board.py
- https://github.com/qicai393-cmyk/6211-retro-without-blame/blob/c84eeac166f5c76652e493395cac7bb1eb969400/M6_grouping/M6_M5_interface_v1.0.md


