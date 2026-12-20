# M5 offline verification

57 tests passed on Windows with Python 3.13 using the shared module layout.

    python -B -m unittest discover -s M5_backend/tests

Coverage includes submission timestamp migration, round isolation, AI response validation,
review and decision gates, action retries, concurrent writes and export filtering.
Two personal launcher permit tests are excluded. No live API call or joint UI test was run.
