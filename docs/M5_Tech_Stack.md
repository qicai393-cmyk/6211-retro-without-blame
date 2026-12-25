# Retro Without Blame — Sprint 1 Tech Stack

**PE6211 Group 4 | M5 — Backend & AI Integration | Proposal for team review**

## Product objective
Enable feedback submission, AI-assisted theme grouping, preservation of differing viewpoints, facilitator review, and an action board in one reproducible prototype. AI suggestions are never final decisions.

## Proposed stack

| Layer | Choice | Rationale / current evidence |
|---|---|---|
| Language | Python 3.12 recommended for team runtime | Existing M1/M3 use Python; M5 standard-library tests executed on Python 3.13.15. The earlier user-operated smoke also reported Python 3.12.14; current offline tests use Python 3.13.15. |
| UI | Streamlit; match existing M1/M3 requirements | Reuse both modules rather than rewrite their screens. Unified entry point planned in Sprint 2. |
| Persistence | SQLite through Python sqlite3 | Local durable records, constraints and scoped transactions without an external database service. |
| Application layer | Shared Python repository and AI adapter | Callable interfaces for M1–M7; avoid unnecessary microservices for the MVP. |
| AI | Google Gemini 3.1 Flash-Lite, OpenAI-compatible chat completions | User selected Google Gemini with a strict free-only policy. Official pricing lists free text input/output on eligible Free Tier projects. M5 blocks the request until the project is confirmed free-only and paid billing disabled; no key is committed. |
| AI output | JSON + M6 validator | Preserve source IDs and warnings; enforce pending review. Structural validation cannot replace human review. |
| Testing | Python unittest; Streamlit AppTest after UI integration | Verify persistence and failure handling; add UI end-to-end tests after integration. |
| Version control | Existing GitHub repository, reviewed feature branch | M5 does not overwrite other members' modules. |
| Deployment | Local single-instance demonstration first | Cloud deployment considered after access control, cost, data handling and persistent hosting are confirmed. |

## Architecture and data flow

1. M3 sends observation, impact and a stable request ID to M5. M5 stores a scoped feedback ID and original text.
2. M5 retrieves only the selected round's feedback and sends confirmed synthetic inputs to M6's grouping prompt through the AI adapter.
3. M6 structural repair returns themes, source IDs, warnings and preview. A draft is saved only if the feedback has not changed in the meantime.
4. M4 reviews the original evidence and may edit, accept or reject a suggestion. M2 supplies neutral questions. Actual review and decision persistence are Sprint 2 integration tasks.
5. M1 creates actions only from adopted/trial decisions; M7 exports only reviewed outcomes. The action and export repositories are Sprint 2 tasks.

## Controls and feasibility

- Use only synthetic or explicitly authorized inputs; the P0 API gate requires explicit synthetic-data confirmation. Do not send identifiers or secrets.
- On this Windows development machine, the dedicated PE6211 key is stored in the current-user Windows Credential Manager and retrieved by the adapter after explicit free-only verification. Other platforms can explicitly use an approved temporary environment key. Do not include credentials, raw private feedback or local paths in evidence.
- Persist feedback by retrospective round; idempotent request ID prevents duplicate retries. SQL parameters and transactions protect writes.
- On malformed JSON, timeout or unavailable AI, retain feedback and report failure for retry/manual fallback. Warnings remain visible to the facilitator.
- MVP assumes trusted local users; authentication, authorization, backup, deployment and concurrent user acceptance remain open. Do not claim production readiness.

## P0 evidence
The local persistence prototype and structural adapter tests pass. An earlier user-operated Gemini smoke test reported structural PASS; its actual grouping was not saved. The subsequent user-operated free-only request passed (1 theme, 0 warnings) and retained its validated grouping. AI-assisted semantic review passed 6/6 criteria; student acceptance remains separate. Local credential read-back and provider metadata verification have also succeeded. M6's saved blind output is replayed as a fixture, not a fresh blind test. See test output and interface proposal.

## Team decisions to confirm
1. Google Gemini 3.1 Flash-Lite, eligible Free Tier project with available quota and disabled paid billing, credential managed outside Git. Verify project status before any real request.
2. Python/Streamlit versions and common UI run entry point.
3. Interface boundaries and shared decision states with M1/M3/M4/M6/M7.
4. Whether the demo remains local or uses an access-controlled hosted environment.

Provider references: https://ai.google.dev/gemini-api/docs/openai ; https://ai.google.dev/gemini-api/docs/pricing ; https://ai.google.dev/gemini-api/docs/billing.


