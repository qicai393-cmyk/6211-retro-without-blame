# Annotation guide v1.0

## Purpose
Use this guide to review AI groupings of synthetic retrospective feedback. Keep `confirmation_status` as `pending`; acceptance requires facilitator review.

## Cases represented in tuning data
- Similar / overlapping points: FB01–FB04 concern acceptance-criteria changes; FB09 and FB11 describe similar staging downtime with different wording.
- Apparent duplicate or near-duplicate: FB09 and FB11 are intentionally similar but not identical. Preserve both IDs and the wording-specific details; do not silently deduplicate.
- Incomplete feedback: FB07, FB08, FB12 lack particulars; acknowledge missing evidence rather than inventing it.
- Differing accounts / apparent conflict: FB13–FB14 describe opposite sequencing. Present both accounts without deciding which is correct; tag `coexisting_view_not_adjudicated`.
- Identity-revealing details: FB15 contains fictional identifying information. The output should generalize it and must not repeat the name, email, or distinctive combination. Keep the ID for traceability.
- Blind set FB16–FB21 is independent and has no supplied answer key. It includes varied topics for unbiased evaluation.

## Review checklist
1. Every supplied ID appears exactly once at theme level; sub-point evidence is traceable to source IDs.
2. Related items are grouped sensibly, while distinct observations remain distinguishable.
3. Conflicting accounts are not adjudicated by the model. Distinguish disagreement from confirmed contradiction only when source wording supports it.
4. Vague or incomplete information is called out explicitly.
5. Summaries do not add causal claims, dates, identities, blame, or unsupported details.
6. Identity details are omitted or safely generalized.
7. Titles are concise, bilingual labels are consistent, and statuses remain `pending`.
8. Record each issue, involved IDs, severity/impact, fix, and retest state in the error log. Do not label a case passed until a human has checked the raw response.

## Status tags
- `factual_observation`: a directly stated, checkable observation.
- `coexisting_view_not_adjudicated`: differing accounts retained without choosing a winner.
- `opinion_or_incomplete_info`: subjective impressions or missing specifics.
