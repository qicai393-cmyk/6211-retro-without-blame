# M6 AI Conversation Screenshot Evidence

Purpose: the division of labour requires each role to save key AI-conversation screenshots and submit them as "AI use evidence". This directory holds only screenshots and this note; raw JSON outputs stay in the package root.

Status (2026-12-18): **four screenshots collected and archived** (see table). A blind-run conversation-start frame is now included (`M6_blind_run_v1.0_conversation_start_FB16_FB21.png`), which visibly shows the blind input as the first message — this substantially addresses C11. Still outstanding: a legible model selector and an absolute date/time (section "Still missing" below).

## Collected screenshots

| File name | Content shown | What it evidences | Limits |
|---|---|---|---|
| `M6_tuning_run_v1.0_FB01_FB15.png` | Tuning round, 2026-12-17 13:34 (relative timestamp "yesterday"): uploads `prompt_grouping_v1.0.txt` + `feedback_tuning_FB01_FB15.json`, instruction "return only the JSON the prompt specifies"; the model's JSON answer with 7 themes is visible below | Tuning round used prompt v1.0 with dataset FB01–FB15; the saved `tuning_output_raw.json` corresponds to a real model answer | Model name/version not legible in frame; timestamp relative ("yesterday", tester-confirmed = 2026-12-17), no absolute date; screenshot predates the 2026-12-18 anglicization so title values shown are the original Chinese strings |
| `M6_blind_run_v1.0_FB16_FB21.png` | Blind round, 2026-12-17 15:56 (relative timestamp): upload `feedback_blind_test_FB16_FB21.json` + the full v1.0 prompt pasted inline (blue block, "M6 GROUPING TASK — VERSION 1.0"), followed by the 5-theme JSON answer | Blind round used the v1.0 prompt with dataset FB16–FB21 only; no tuning output, labels or expected groupings appear in the visible input, supporting that no tuning material was pasted into this round | Does not show a fresh/empty conversation start or the model selector, so it cannot by itself prove the conversation was new (error-log C11); model name/version not legible; "yesterday" timestamp tester-confirmed = 2026-12-17 |
| `M6_v1.1_control_run_FB16_FB21.png` | v1.1 control run, 2026-12-18: uploads `prompt_grouping_v1.1.txt` + `feedback_blind_test_FB16_FB21.json`, instruction "using prompt to run test, output json form", followed by the 5-theme JSON answer | **Direct evidence that the v1.1 control run actually used `prompt_grouping_v1.1.txt`** with the blind dataset; output corresponds to `blind_output_v1.1_control.json` (C14). Non-blind by nature. | No model selector / absolute date in frame; non-blind run, so not valid as a blind test or generalisation evidence |
| `M6_blind_run_v1.0_conversation_start_FB16_FB21.png` | Blind-run conversation-start view, 2026-12-17 "yesterday 13:38": captured scrolled to the very top — the date separator is immediately followed by the `feedback_blind_test_FB16_FB21.json` upload and the full v1.0 prompt pasted inline, with the 5-theme answer below (same output as `blind_output_raw.json`) | **Fresh-conversation evidence for C11:** the blind input is the first message in the conversation, with no tuning round or tuning material above it in the scrolled-to-top frame. Complements `M6_blind_run_v1.0_FB16_FB21.png`. | Still no legible model selector and no absolute date ("yesterday" only); a single frame shows the visible conversation top but cannot exclude a deleted/hidden history — final freshness confirmation remains human (C11). Relative time here reads 13:38, while the earlier archived blind frame was recorded as 15:56; see note below. |

Archive file names map to the tester's originals as follows (originals were renamed on archive to a consistent English convention):
- `M6_tuning_run_v1.0_FB01_FB15.png` ← original "v1.0 prompt test FB1-15"
- `M6_blind_run_v1.0_FB16_FB21.png` ← original "BLIND TEST"
- `M6_v1.1_control_run_FB16_FB21.png` ← original "v1.1 run FB16-21"
- `M6_blind_run_v1.0_conversation_start_FB16_FB21.png` ← tester-provided 2026-12-18 screenshot (blind conversation scrolled to top)

SHA-256 of the archived screenshots (provider-original bytes, no resave):
- `M6_tuning_run_v1.0_FB01_FB15.png`: `f97c0a8aab99cbb25d3e2a9eb88b10b1c779a50aa8e4633c9176ecd8dcd3fe16`
- `M6_blind_run_v1.0_FB16_FB21.png`: `818da75f1a40859fdbafda7eb4ae5a7c09bee8dd8dde2e0e74a14b219f0bdebf`
- `M6_v1.1_control_run_FB16_FB21.png`: `5bb1f2b5dceb79757a74210884b972286157a4ea55e7021fd0ea133179a678da`
- `M6_blind_run_v1.0_conversation_start_FB16_FB21.png`: `2d81de164b320c754a42e21ea7a76df15bbe98d95c45dd1dad39597e1183e32f`

## Still missing

1. **Fresh-conversation proof for the blind round (C11) — now substantially addressed.** `M6_blind_run_v1.0_conversation_start_FB16_FB21.png` shows the conversation scrolled to the very top: the blind input (file + v1.0 prompt) is the first message, with no tuning context above it. If an even stronger proof is required, add a frame taken at the instant the new/empty conversation is created (before pasting) or a continuous recording from new-chat creation through the run. Final confirmation is still human, since a screenshot cannot exclude a deleted/hidden history. Note the two blind frames carry different relative times (13:38 here vs the earlier frame recorded as 15:56); the tester should confirm whether these are two captures of one run or two runs.
2. **Model name/version evidence.** None of the three frames shows the model selector clearly. The value recorded elsewhere (ChatGPT default model, free version, corrected by the tester 2026-12-18 from a mis-recorded value) is the tester's post-hoc statement, not something the screenshots confirm. A frame including the model selector label would close this gap.
3. **Absolute date/time.** The two v1.0 frames show only relative "yesterday 13:34 / 15:56"; the tester confirmed on 2026-12-18 that "yesterday" means 2026-12-17, but no frame carries an absolute date. A frame with an absolute timestamp would tie the runs to the recorded date.

Optional further evidence: terminal output of `run_validation.py`, and — after formal v1.1 validation — a repeat of this set with a NEW blind set (FB22+, not FB16–FB21).

## Notes

1. Screenshots are preserved as provided (no crop/resave) so they remain fair evidence; the archived files are byte-identical to the tester's originals (hashes above).
2. The Chinese titles visible inside screenshot 1/2 are the original pre-anglicization strings. They are left untouched: editing a screenshot would destroy its evidentiary value. The anglicization (C15) applies to the JSON files, not to historical screenshots.
3. Screenshots cannot by themselves prove conversation freshness or model identity; those remain tester confirmations (error-log C11/C12, `M6_test_summary_v1.0.md` section 1, `test_run_metadata_v1.0.md`). The conversation-start frame strengthens freshness evidence but does not remove the human-confirmation requirement.
4. The two blind-run frames show different relative timestamps: `M6_blind_run_v1.0_conversation_start_FB16_FB21.png` reads "yesterday 13:38"; `M6_blind_run_v1.0_FB16_FB21.png` was recorded as "15:56". Both show the same FB16–FB21 input and the same 5-theme answer. Whether this is two captures of one run or two separate runs has not been confirmed by the tester; no conclusion depends on the exact minute. Both remain unedited provider originals.
