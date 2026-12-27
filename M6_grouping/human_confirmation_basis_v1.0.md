# Basis for `confirmed_by_human` entries — audit note (2026-12-20)

Why this file exists: the error log marks C03–C10, C21 and C22 as `confirmed_by_human`, while the summary records that the original semantic review was AI-drafted. This note makes each confirmation traceable so a reviewer can see **what was checked and against which artefact**. It does not create new test results; it documents the evidence behind the human sign-off the tester gave on 2026-12-19.

## What "confirmed_by_human" means here

- It is the tester's sign-off that a **specific recorded problem is demonstrably absent or fixed in the named output**, after the AI-drafted verdict was checked against the raw artefact.
- It is not a claim that the whole semantic review was done by a human from scratch, and not a claim of blind validation (except C22, which is a genuine tester-run blind test — see its row).

## Per-case basis

| Case | Source artefact checked | What the human check compared | Result |
|---|---|---|---|
| C03 / FB08 / T04 | `tuning_output_v1.1.json` | T04 summary contains no "missing"; only late updates / unclear notes / slower onboarding, as in the source. | fixed — confirmed |
| C04 / FB15 / T07 | `tuning_output_v1.1.json` | tag = `factual_observation`; no "associated with"/"caused by"; name/email/date absent. The remaining "only one person on the late-night shift" is kept, but carries no identifying combination. | fixed — confirmed; softening the phrase is optional and left to the facilitator |
| C05 / FB05+FB09, FB06+FB10 / T02 | `tuning_output_v1.1.json` | both identical-wording pairs share one sub-point with both IDs and an explicit "reported by multiple accounts" label; FB11 still separate. | fixed — confirmed |
| C06 / FB06+FB10 / T02 | `tuning_output_v1.1.json` | title "Test Environment Issues" keeps the source term "test" and covers outage/config/expired accounts. | fixed — confirmed |
| C07 / FB01+FB02 / T01 | `tuning_output_v1.1.json` | note-level item; impact wording still not in sub-points. Error log records "no fix needed". | no action — confirmed |
| C08 / FB20 / v1.1 control | `blind_output_v1.1_control.json` | amplified summary wording removed. | fixed — confirmed (non-blind control) |
| C09 / FB16+FB17 / v1.1 control | `blind_output_v1.1_control.json` | timing/causal wording removed. | fixed — confirmed (non-blind control) |
| C10 / FB19 / v1.1 control | `blind_output_v1.1_control.json` | "coordinated" wording rewrite removed. | fixed — confirmed (non-blind control) |
| C21 | `tuning_output_v1.1.json` + `validation_report_tuning_v1.1.txt` | full JSON re-validated: warnings NONE, 15 IDs once, all pending, four v1.1 rules verified. | confirmed |
| C22 | `blind_output_v1.1_FB22_FB29_tester.json` + `M6_v1.1_blind_run_FB22_FB29_tester.png` | tester's own fresh-conversation blind run; all four v1.1 rules and all guardrails hold; validator warnings NONE. | confirmed — formal blind validation |

Supporting verdict documents: `v1.1_tuning_verdicts_v1.0.md`, `v1.1_control_review_v1.0.md`, `v1.1_blind_run_verdicts_v1.0.md`. Machine checks are reproducible with `python run_validation.py` (`validation_report_all_runs.txt`).

## Cases deliberately NOT marked `confirmed_by_human`

- C01: v1.0 overall conclusion — AI-drafted semantic review; no full item-by-item human re-review of the v1.0 raw output. Left `pending_human_review`.
- C02 / C12 / C14 / C16 / C17: structural re-run record, metadata gap (`latency_ms`), non-blind control, and evidence-boundary items (no model selector / absolute date in screenshots). These are records of known limits, not problems awaiting a fix sign-off; their status text describes the state, not a pending semantic judgement.
- C13 / C15 / C18 / C19 / C20 / C21-as-record: closed/no-change or record-keeping rows.

## Residual limits (unchanged, stated for transparency)

- The blind set FB22–FB29 has 8 synthetic items in a single run; stability across repeated runs and models is not tested.
- All runs used ChatGPT default model (free version) per tester statement; no model-selector frame and no absolute-date frame exist.
- `latency_ms` is empty.
- The M6→M5 contract is implemented in M5's integrated flow (`e18bf77`; section 8 of `M6_M5_interface_v1.0.md`); formal whole-team approval of the contract document is still pending.
