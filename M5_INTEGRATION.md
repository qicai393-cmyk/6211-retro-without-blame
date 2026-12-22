# M5 integration preview
Local combined test baseline: main 9f62f88, PR #1 c5dea9a, PR #2 a766fe1.
On a clean LF checkout combine those revisions with the preview branch first.
Apply the patch only once, before starting. It changes M4 and M5 workflow only.

    git apply --check M5_integration.patch
    git apply M5_integration.patch

Stop if the check fails. Keep the PR in draft until dependencies and source changes land.
## Run locally
Python 3.13, Streamlit 1.63.0 on Windows. Only use synthetic data.
Run from the project root with python -m streamlit run app.py --server.address=127.0.0.1
Set PE6211_DB_PATH and PE6211_RETRO_ID for an isolated round.
The default is ~/.pe6211-integration.db and round R01.

Submit using the M3 form. Open Discussion and choose Prepare topics for the offline path.
Each feedback becomes a separate topic. Verify supporting notes, confirm the review,
record a trial decision and open Actions. Notes stay in SQLite and are excluded from
the export fields. A later note edit does not revoke existing decisions.
No authentication or deployment. M2 and M7 UI still pending.

## Verification
    python -B -m unittest discover -s M5_backend/tests
    python -B -m unittest test_flow M1_action_board.test_m5_integration
    python -B -m unittest discover -s M4_review -p test_m4.py
    python -B m5_regression.py

57 backend, 3 M1, 3 integrated and 6 M4 standalone tests passed locally.
M4 standalone tests ran from M4_review using python -B test_m4.py.
Includes a simulated lost save acknowledgment and mocked Gemini response.
M6 archived replay returned 7 themes for FB01-FB15 and 5 for FB22-FB29,
both with zero structural warnings. These are archived outputs, not Gemini results.

## Optional online checks
Keep M5_GOOGLE_FREE_TIER_CONFIRMED unset by default. Only after verifying the exact
credential project, no paid billing and sufficient free quota may the operator set
the flag to YES for the session. The flag cannot check billing. Use synthetic data only.
The Discussion page then offers a single explicitly confirmed request.
m5_regression.py --live tuning or --live blind requests one set per confirmation.
A valid result is saved in the home folder with latency_ms. No automatic retries.
Review the saved groups manually for meaning and conflicting accounts.
