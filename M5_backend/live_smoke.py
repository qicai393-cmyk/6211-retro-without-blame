"""Explicit live test. Synthetic inputs only; optionally save validated review evidence."""
import argparse
import json
import tempfile
from pathlib import Path
from .storage import Repository
from .ai import OpenAICompatible, GEMINI_MODEL, group_feedback

def main(argv=None):
    parser = argparse.ArgumentParser(description="One synthetic Gemini smoke test")
    parser.add_argument("--evidence-json", type=Path, help="Optional new file for synthetic semantic-review evidence; never overwritten")
    args = parser.parse_args(argv)
    evidence = args.evidence_json
    if evidence is not None:
        if evidence.exists() or not evidence.parent.is_dir():
            print("LIVE AI SMOKE: NOT RUN - choose a new evidence file in an existing directory")
            return 1
        # Check that evidence destination is writable before sending a request.
        try:
            with tempfile.TemporaryFile(dir=evidence.parent):
                pass
        except OSError:
            print("LIVE AI SMOKE: NOT RUN - evidence directory is not writable")
            return 1
    with tempfile.TemporaryDirectory() as directory:
        repo = Repository(Path(directory) / "smoke.db")
        repo.save_feedback("SYNTHETIC", "The fictional checklist changed mid-sprint.",
                           "Two fictional tasks needed rework.", "R1")
        try:
            result = group_feedback(repo, "SYNTHETIC", OpenAICompatible.from_env(),
                                    synthetic_data_confirmed=True)
        except (RuntimeError, ValueError) as error:
            print("LIVE AI SMOKE: NOT PASSED —", error)
            return 1
        print("LIVE AI SMOKE: PASS (structural only)")
        print("Themes:", len(result["themes"]), "Warnings:", len(result["warnings"]))
        print("Review status: pending; human semantic review required")
        if evidence is not None:
            record = {
                "provider": "Google Gemini",
                "model": GEMINI_MODEL,
                "test_type": "single_synthetic_smoke",
                "review_status": "pending",
                "feedback_items": repo.list_feedback("SYNTHETIC"),
                "validated_grouping": result,
            }
            try:
                # No key, HTTP header, raw provider response or clock data is stored.
                # Exclusively create to protect existing evidence.
                with evidence.open("x", encoding="utf-8") as output:
                    json.dump(record, output, ensure_ascii=False, indent=2)
                    output.write("\n")
            except OSError:
                print("EVIDENCE SAVE: FAILED - do not rerun automatically")
                return 2
            print("EVIDENCE SAVE: PASS (synthetic input and validated grouping)")
        return 0

if __name__ == "__main__":
    raise SystemExit(main())
