# M5 Interface Contract — proposed v0.1

**Draft for M1, M3, M4, M6, M7 review. Not a team-approved contract.**

## Implemented P0 calls

| Function | Input | Result |
|---|---|---|
| Repository(path) | Local SQLite path | Initialises schema |
| save_feedback | retro_id, observation, impact, request_id | id, observation, impact |
| list_feedback | retro_id | List of M6-compatible records with id, observation, impact |
| group_feedback | repository, retro_id, client, synthetic_data_confirmed=True | warnings, themes, m1_dropdown_preview |
| load_grouping_draft | retro_id | Stored pending result or None |

Feedback record example (synthetic):

```json
{"id":"FB01","observation":"The fictional checklist changed.","impact":"Two tasks needed rework."}
```

The ID is unique within a round, not globally. Always address records by (retro_id, id). M3 should retain request_id across retries and generate a new one only for a new submission. A different payload using the same request ID is rejected. Empty values are rejected without creating a record.

## M6 adapter

The actual prompt text and validator are copied from the upstream baseline in vendor_m6 (synced to M6 main commit 4bce3aa on 2026-12-22; prompt body and validator logic unchanged). The upstream header is not sent to the model (ai.py splits on --- PROMPT TEXT ---). The grouping request sends only the prompt and current-round feedback items. The response must contain a JSON object with a themes array. M6's validator repairs ID coverage and reports warnings. Invalid responses cause a recoverable error; no new draft is saved. The draft is always pending and cannot directly create actions. A new feedback item invalidates the previous draft.

M6's current contract: theme_id, theme_title_en, theme_title_zh, summary_en, feedback_ids, confirmation_status, sub_points. Each sub-point contains point_en, feedback_ids, status_tag. The output preview is not approval.

## Sprint 2
See Sprint2_Storage_Contract.md for implemented workflow calls. M2 neutral questions remain open.

## Sources and status
Baseline: qicai393-cmyk/6211-retro-without-blame main commit 4bce3aaabe3c1534bf7619346d1ed0acd3711c2b (vendor_m6 synced from c84eeac on 2026-12-22; prompt body and validator logic unchanged); M1 and M3 READMEs, M6_M5_interface_v1.0.md and M6 validator. P0 interface and proposed storage are M5's draft. Team confirmation and actual cross-module integration are not claimed.

## M5 submission records
Use save_feedback(retro_id, observation=what_happened, impact=impact, request_id=request_id).
The returned id is feedback_id. For internal use, list_submission_records(retro_id)
returns feedback_id, what_happened, impact and submitted_time (UTC ISO 8601).
First open adds the column. Back up existing databases before upgrading.
Historical times remain NULL. Retrying the same request preserves the original time.
Use list_feedback for M6. Keep submission records out of screenshots and exports.
