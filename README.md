# 6211-retro-without-blame

Help the team turn scattered retrospective feedback into themes, preserve differing accounts, clarify unclear points through neutral follow-up questions, and let the facilitator confirm themes before turning them into concrete improvement actions.

## Product design

Five core capabilities: feedback submission, AI theme grouping, preservation of differing viewpoints, neutral follow-up with human confirmation, and an action board.

| Page | What it does |
| --- | --- |
| Feedback submission | Members enter "what happened" and "what the impact was", then submit and save their feedback. |
| Facilitator review | Reads the current round's feedback, shows AI-proposed themes, original reports and follow-up questions, and lets the facilitator edit, confirm or reject suggestions. |
| Action board | Records tasks, owners, due dates, success criteria and progress, then tracks and exports confirmed results. |

These are the development goals. Each owner should update their module's description once it is implemented or integrated.

## Responsibilities of the seven members

| Member | Main deliverables | Suggested code directory |
| --- | --- | --- |
| M1 | Feature list, action board, product value statement | `M1_action_board/` |
| M2 | Synthetic feedback, differing-viewpoint handling, neutral follow-up questions | `M2_questions/` |
| M3 | Feedback submission page, page styling | `M3_feedback_page/` |
| M4 | Facilitator view, editing and confirmation page | `M4_review/` |
| M5 | Tooling notes, data persistence and reads, shared call helper, integration and deployment | `M5_backend/` |
| M6 | AI grouping, summaries, original-report ID linkage | `M6_grouping/` |
| M7 | Two-week plan, result export, presentation materials | `M7_export/` |

Each member first tests their own feature, then connects pages, storage and AI together. M5 coordinates the unified launch entry point; all members plug in their own parts.

## Where files go

```text
README.md                  Team-wide overview, at the repository root
.gitignore                 Git ignore rules
M1_action_board/           Action board code
M2_questions/              Follow-up code and synthetic cases
M3_feedback_page/          Feedback submission page and styling
M4_review/                 Facilitator review page
M5_backend/                Storage, reads and shared call code
M6_grouping/               AI grouping code and prompts
M7_export/                 Result export code
docs/                      Backlog, Sprint Plan, Tech Stack and related material
evidence/                  Per-member AI-use evidence under M1–M7 directories
```

Each module ships a short note: what is implemented, how to run or call it, its dependencies, and what is not yet connected.

## Language note

All documentation, UI text and code in this repository are in English. A small set of archived evidence files intentionally retains Chinese text: verbatim tester/model JSON outputs (`theme_title_zh`), the validation reports derived from those outputs, and quoted Chinese messages in `evidence/M1/EVIDENCE_INDEX.md`. These are preserved unedited to keep the archived SHA-256 hashes and verbatim evidence chain intact; downstream English display should use `theme_title_en`.
