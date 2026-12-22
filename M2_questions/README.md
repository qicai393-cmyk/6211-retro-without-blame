# M2 · Neutral Follow-up Questions

M2 prepares simulated retrospective feedback and drafts neutral follow-up questions for facilitator review. When accounts differ or details are missing, the draft should retain the relevant feedback IDs and identify what needs verification.

## Current status

- Prepared [15 simulated feedback entries across 6 test scenarios](test_cases.md), with expected follow-up questions and pass criteria.
- The Gemini call and facilitator review integration are pending. The current files are test materials and require no installation.

## How to use the test cases

1. Use one scenario at a time. Each scenario provides feedback IDs, observations, and impacts.
2. Once M2 can call Gemini, compare its output with the expected follow-up and pass criteria. Equivalent wording is acceptable.
3. Check that the result preserves relevant accounts and IDs, flags missing or unverified details, and avoids assigning blame. Where the accounts agree and the shared observation is clear, no follow-up is required.

## Planned integration

- **M6 · Grouping** supplies the theme and associated feedback IDs and text.
- **M5 · Backend** provides the shared Gemini call and data interfaces.
- **M4 · Facilitator review** displays the source feedback and lets the facilitator edit, accept, or reject the suggested question.
