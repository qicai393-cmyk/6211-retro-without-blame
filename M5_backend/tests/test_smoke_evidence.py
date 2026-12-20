"""Offline tests: no live provider requests or credentials."""
import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from M5_backend.live_smoke import main
from M5_backend.ai import AIError


class SyntheticFixtureClient:
    def generate(self, prompt, feedback):
        return json.dumps({"themes": [{
            "theme_id": "T01",
            "theme_title_en": "Checklist Change",
            "theme_title_zh": "Checklist Change",
            "summary_en": "The fictional checklist changed mid-sprint and two fictional tasks needed rework.",
            "feedback_ids": [feedback[0]["id"]],
            "confirmation_status": "pending",
            "sub_points": [{
                "point_en": "The fictional checklist changed mid-sprint.",
                "feedback_ids": [feedback[0]["id"]],
                "status_tag": "factual_observation"
            }]
        }]})


class TestSmokeEvidence(unittest.TestCase):
    def test_synthetic_evidence_retained_for_review(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "review.json"
            with patch("M5_backend.live_smoke.OpenAICompatible.from_env", return_value=SyntheticFixtureClient()), contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(main(["--evidence-json", str(path)]), 0)
            record = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(record["test_type"], "single_synthetic_smoke")
            self.assertEqual(record["review_status"], "pending")
            self.assertEqual(record["feedback_items"][0]["id"], "FB01")
            self.assertEqual(record["validated_grouping"]["themes"][0]["confirmation_status"], "pending")
            self.assertNotIn("api_key", record)
            self.assertNotIn("timestamp", record)

    def test_existing_evidence_not_overwritten_or_called(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "review.json"
            path.write_text("existing", encoding="utf-8")
            with patch("M5_backend.live_smoke.OpenAICompatible.from_env") as create, contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(main(["--evidence-json", str(path)]), 1)
                create.assert_not_called()
            self.assertEqual(path.read_text(encoding="utf-8"), "existing")

    def test_failed_gate_does_not_save_or_call(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "review.json"
            with patch("M5_backend.live_smoke.OpenAICompatible.from_env", side_effect=AIError("blocked")), contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(main(["--evidence-json", str(path)]), 1)
            self.assertFalse(path.exists())

if __name__ == "__main__":
    unittest.main()
