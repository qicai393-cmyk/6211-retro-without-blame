"""Run from the project root: python -m unittest M7_export.test_export -v."""
import json
import tempfile
import unittest
from pathlib import Path

from integration_helpers import public_export
from M5_backend.workflow import WorkflowRepository, grouping_revision


class ExportTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.repo = WorkflowRepository(Path(temp.name) / "m7.db")

    def decision(self, rid="R01", status="trial"):
        self.repo.save_feedback(rid, "PRIVATE_REPORT", "PRIVATE_IMPACT", "request-" + rid)
        rows = self.repo.list_feedback(rid)
        draft = {"themes": [{
            "theme_id": "T01", "theme_title_en": "PRIVATE_TITLE",
            "summary_en": "PRIVATE_SUMMARY", "feedback_ids": [rows[0]["id"]],
            "confirmation_status": "pending",
        }]}
        self.repo.save_grouping_draft(rid, rows, draft)
        rev = grouping_revision(draft)
        review = self.repo.save_review(rid, "T01", {
            "grouping_revision": rev, "review_status": "confirmed",
        })
        self.repo.save_decision(rid, {
            "decision_id": "D01", "theme_id": "T01", "grouping_revision": rev,
            "decision_status": status, "review_version": review["version"],
            "decision_text": "Use the shared checklist for " + rid,
            "team_confirmed": status != "pending",
        })

    def action(self, aid="A01", rid="R01"):
        return self.repo.upsert_action(rid, {
            "action_id": aid, "decision_id": "D01", "task": "Check release notes for " + rid,
            "owner": "Member A", "due_date": "2027-01-14", "status": "todo",
            "success_criteria": "Each task has a checklist link.",
        })

    def export(self, rid="R01"):
        return json.loads(json.dumps(public_export(self.repo, rid)))

    def test_no_decisions(self):
        self.assertEqual(self.export(), {"retro_id": "R01", "decisions": [], "actions": []})

    def test_trial_with_action(self):
        self.decision()
        self.action()
        data = self.export()
        self.assertEqual(data["decisions"][0]["decision_status"], "trial")
        self.assertEqual(data["actions"][0]["decision_id"], data["decisions"][0]["decision_id"])

    def test_adopted_no_actions(self):
        self.decision(status="adopted")
        data = self.export()
        self.assertEqual(data["decisions"][0]["decision_status"], "adopted")
        self.assertEqual(data["actions"], [])

    def test_excluded_decisions(self):
        for status in ("pending", "deferred", "rejected"):
            with self.subTest(status=status):
                self.decision(status, status)
                self.assertEqual(self.export(status)["decisions"], [])

    def test_round_isolation_with_reused_ids(self):
        for rid in ("R01", "R02"):
            self.decision(rid)
            self.action(rid=rid)
        for rid in ("R01", "R02"):
            data = self.export(rid)
            self.assertEqual(data["retro_id"], rid)
            self.assertEqual([a["task"] for a in data["actions"]], ["Check release notes for " + rid])
            self.assertEqual([d["decision_text"] for d in data["decisions"]],
                             ["Use the shared checklist for " + rid])

    def test_two_actions_one_decision(self):
        self.decision()
        self.action()
        self.action("A02")
        actions = self.export()["actions"]
        self.assertCountEqual([(a["action_id"], a["decision_id"]) for a in actions],
                              [("A01", "D01"), ("A02", "D01")])

    def test_latest_status_and_private_fields(self):
        self.decision()
        action = self.action()
        action.update(status="done", evidence="PRIVATE_EVIDENCE")
        self.repo.upsert_action("R01", action)
        data = self.export()
        self.assertEqual(data["actions"][0]["status"], "done")
        self.assertNotIn("PRIVATE_", json.dumps(data))
        self.assertEqual(set(data["decisions"][0]),
                         {"decision_id", "theme_id", "decision_status", "decision_text"})
        self.assertEqual(set(data["actions"][0]), {
            "action_id", "decision_id", "task", "owner", "due_date", "status", "success_criteria",
        })

    def test_typed_text_requires_manual_review(self):
        self.decision()
        action = self.action()
        action["task"] = "Contact FICTIONAL_PERSON"
        self.repo.upsert_action("R01", action)
        self.assertIn("FICTIONAL_PERSON", self.export()["actions"][0]["task"])
