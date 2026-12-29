# M5 shared backend
Run from the repository root with Python 3.12+ and the standard library.
No API credentials or network are needed for the offline suite.

    python -B -m unittest discover -s M5_backend/tests -v

Example for M3 using synthetic data and a temporary database

    from tempfile import TemporaryDirectory
    from pathlib import Path
    from M5_backend.workflow import WorkflowRepository
    with TemporaryDirectory() as tmp:
        repo = WorkflowRepository(Path(tmp) / "demo.db")
        item = repo.save_feedback("round1", "Scope changed", "Tests delayed", "request1")
        assert repo.list_feedback("round1") == [item]

Use the same database and `retro_id` across pages. Keep the database outside Git and back it up before upgrading. Older submissions may have no timestamp.

## Integration

The [local demo](../M5_INTEGRATION.md) connects feedback, discussion, actions and export. It has no access controls. Use synthetic data only. The source stays in local storage. The adapter withholds selected identifying details and sends only supported event wording for protected reports. Other sensitive cases need private review.

## Gemini

The shared Windows credential target is `PE6211/M5/Gemini/team-local`. Keep keys and personal launchers out of Git. Before using the live options in `m5_regression.py`, verify free quota and disabled billing for the key’s project. The confirmation flag cannot verify billing. Requests stop on failure without retry or paid fallback.

[Feedback and AI](Interface_Contract.md) · [Review and export](Sprint2_Storage_Contract.md) · [Tech stack](../docs/M5_Tech_Stack.md) · [Test results](../evidence/M5/Verification.md)
