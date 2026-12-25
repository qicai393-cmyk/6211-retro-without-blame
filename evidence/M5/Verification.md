# M5 test evidence and AI use

## Live synthetic smoke
The retained gemini_semantic_review.json is the validated output of the earlier
single synthetic Gemini 3.1 Flash Lite request. It is not a new request or a raw
HTTP capture. The current validator was reapplied offline. It preserved FB01,
one pending theme, one linked sub-point and zero warnings.

AI-assisted semantic inspection: the English summary retains the checklist change
during the sprint and the rework affecting two tasks. No actor, blame or extra
cause was introduced. The Chinese title is consistent in meaning. Use theme_title_en
for English display. A single item cannot test separation, disagreement handling
or general model quality. Student review and team approval remain separate.

## Reproduction from the combined checkout
Run these commands from the project root with Python 3.13 and Streamlit 1.63.0.

    python -B -m unittest discover -s M5_backend/tests
    python -B -m unittest test_acceptance test_flow M1_action_board.test_m5_integration M1_action_board.test_m4_handoff
    python -B -m unittest discover -s M4_review -p test_m4.py
    python -B m5_regression.py

The 74 local tests use synthetic data, temporary SQLite, Streamlit AppTest and
mocked provider calls. The M6 tuning and blind fixtures are archived responses.
The replay produced 7 and 5 themes respectively, with zero structural warnings.
The live 15-item and 8-item Gemini regressions have not run. Do not interpret
replay as Gemini accuracy or cross-model equivalence.

## AI contribution
ChatGPT/Codex helped implement the shared storage, model adapter, review notes,
integration, rule-based question suggestions, export and tests. The M2 cases
informed the offline rules. M3, M4 and M1 supplied the page implementations.
The export omits evidence and source fields, but human-entered text still needs
inspection before sharing. No original conversation screenshots are included.
This is a test record, not a student declaration or manual browser sign-off.
