# M5 live regression and browser acceptance — synthetic demonstration

## Scope
Windows local execution using the existing PE6211 dedicated Gemini 3.1 Flash Lite credential. AI Studio displayed PE6211 Free tier and Set up billing (no paid billing configured); peak usage 2/500 RPD, 1/15 RPM, 857/250K TPM before execution. Two synthetic requests completed. No further live API request was sent for the browser demo. No real participant data. No credential included.

## Live regression
| Set | Input | Output | ID coverage | Warnings | Runtime |
|---|---:|---:|---:|---:|---:|
| Tuning | 15 | 5 themes | 15/15 | 0 | 9.684 s |
| Blind | 8 | 5 themes | 8/8 | 0 | 2.284 s |

Both outputs are live, not replays. All themes remain pending. Retained distinct conflicting accounts FB13/14 and FB26/27, not adjudicated. Duplicate observations FB05/09, FB06/10 and FB28/29 grouped without deleting their IDs. FB07/08/12 and FB23 marked opinion/incomplete information. FB15 name and email not repeated, but shift/date specificity can still identify an individual in a small team; omit identifying contextual detail before sharing. Some impacts are omitted in condensed summaries (e.g. FB13/14, FB15, FB28/29), so structural success is not perfect semantic equivalence. Tuning produces 5 themes vs archived replay's 7; blind produces 5 vs 5; theme counts alone do not establish quality. Human review and M6 team acceptance are required. Chinese titles are valid Unicode. The original raw API response files remain in the local regression_results directory; the copies here retain validated results only.

## Actual Chrome browser acceptance (separate offline mode)
Local launcher started on a free loopback port; server health and HTML returned HTTP 200. A new local DEMO database was created. Direct visible Chrome desktop operation verified:
1. Submitted fictional checklist change and two tasks reworked; feedback saved as FB01.
2. The Discussion page retrieved FB01, generated a manual topic and a rule-based clarification question.
3. Saved fictional supporting notes and confirmed the facilitator review.
4. Recorded a fictional team-confirmed Trial decision; eligibility became 1.
5. Created a linked Action Board action with fictional owner M5-DEMO, date and measurable criterion; UI showed Action saved.
6. Export page displayed 1 decision and 1 action, and Chrome downloaded reviewed_round.json. The saved JSON excludes raw observation, raw impact and supporting/completion evidence. Free text must still be inspected before external sharing.

The browser workflow used manual fallback, not live Gemini; the live API regression was verified separately. This is a labelled synthetic acceptance run, not actual facilitator/team approval. No public deployment. Five direct Chrome viewport PNG screenshots of the same persisted synthetic demonstration are saved alongside this report: 01_Feedback_Saved_FB01.png, 02_Discussion_Confirmed_FB01.png, 03_Team_Decision_Saved.png, 04_Action_Board_Persisted.png, 05_Reviewed_Export.png. Screenshots exclude browser chrome and system timestamps; the displayed fictional action due date is test data. Original Vibe Coding conversation evidence remains separate.

Artifacts: gemini_live_tuning.json; gemini_live_blind.json; browser_reviewed_round.json.