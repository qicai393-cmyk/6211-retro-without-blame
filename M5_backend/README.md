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

In the app, use one persistent database outside Git and pass the same retro_id across pages.
Back up older databases before opening. Old submission times remain unknown.
See [feedback and AI](Interface_Contract.md), [review, actions and export](Sprint2_Storage_Contract.md)
and [tech stack](../docs/M5_Tech_Stack.md). M6 prompt and validator are bundled for repeatable tests.
The offline fixtures use synthetic feedback. UI integration, access control and deployment remain open.
Live Gemini calls require independent verification of free quota and no paid billing.
The confirmation flag cannot check billing. Personal launchers and keys are excluded.
The shared Windows credential target is PE6211/M5/Gemini/team-local.
