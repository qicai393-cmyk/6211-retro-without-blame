"""Offline regression checks. Requires the M5 backend and Streamlit."""

from datetime import date
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from streamlit.testing.v1 import AppTest
from M5_backend.workflow import WorkflowRepository


ROOT = Path(__file__).resolve().parents[1]
APP = """
from M5_backend.workflow import WorkflowRepository
from M1_action_board.m1_action_board import render_action_board
import os
repo = WorkflowRepository(os.environ['M1_INTEGRATION_TEST_DB'])
decisions, load, save = repo.action_board_inputs('R01')
render_action_board(decisions, load, save, retro_id='R01')
"""


class TestM1M5Integration(unittest.TestCase):
    def setUp(self):
        self.directory = TemporaryDirectory()
        self.database = Path(self.directory.name) / "synthetic.db"
        self.previous_path = os.environ.get("M1_INTEGRATION_TEST_DB")
        os.environ["M1_INTEGRATION_TEST_DB"] = str(self.database)
        self.repo = WorkflowRepository(self.database)
        self.repo.save_feedback("R01", "Synthetic scope change", "Synthetic rework", "req-1")
        feedback = self.repo.list_feedback("R01")
        self.repo.save_grouping_draft("R01", feedback, {"themes": [{
            "theme_id": "T01", "theme_title_en": "Scope changes",
            "summary_en": "A fictional scope change occurred.",
            "feedback_ids": [feedback[0]["id"]], "confirmation_status": "pending",
        }]})
        revision = self.repo.get_review_context("R01")["grouping_revision"]
        review = self.repo.save_review("R01", "T01", {
            "grouping_revision": revision, "review_status": "confirmed",
        })
        self.repo.save_decision("R01", {
            "decision_id": "D01", "theme_id": "T01", "grouping_revision": revision,
            "review_version": review["version"], "decision_status": "trial",
            "decision_text": "Record scope changes on the task card.", "team_confirmed": True,
        })

    def tearDown(self):
        if self.previous_path is None:
            os.environ.pop("M1_INTEGRATION_TEST_DB", None)
        else:
            os.environ["M1_INTEGRATION_TEST_DB"] = self.previous_path
        self.directory.cleanup()

    def create_action(self):
        app = AppTest.from_string(APP, default_timeout=20).run()
        self.assertFalse(app.exception)
        app.button(key="m1_R01_new_D01").click().run()
        key = "m1_R01_new_D01_field_"
        app.text_input(key=key + "task").set_value("Write a change log")
        app.text_input(key=key + "owner").set_value("M1")
        app.date_input(key=key + "due_date").set_value(date(2027, 1, 29))
        app.text_area(key=key + "criteria").set_value("Every change has a recorded date")
        app.button(key=key + "save").click().run()
        self.assertFalse(app.exception)
        return app, self.repo.load_actions("R01")[0]

    def test_database_round_trip_and_progress(self):
        _, action = self.create_action()
        reopened = WorkflowRepository(self.database)
        self.assertEqual(reopened.load_actions("R01")[0], action)
        self.assertEqual(reopened.load_actions("R02"), [])
        app = AppTest.from_string(APP, default_timeout=20).run()
        app.button(key="m1_R01_edit_" + action["action_id"]).click().run()
        key = "m1_R01_edit_" + action["action_id"] + "_field_"
        app.selectbox(key=key + "status").select("in_progress").run()
        app.button(key=key + "save").click().run()
        updated = reopened.load_actions("R01")[0]
        self.assertEqual(updated["version"], 2)
        self.assertEqual(updated["status"], "in_progress")
        self.assertEqual(updated["decision_id"], "D01")
        exported = reopened.export_reviewed_round("R01")
        self.assertEqual(exported["actions"][0]["decision_id"], "D01")
        self.assertNotIn("evidence", exported["actions"][0])

    def test_stale_editor_keeps_draft_and_requires_reload(self):
        app, action = self.create_action()
        app.button(key="m1_R01_edit_" + action["action_id"]).click().run()
        key = "m1_R01_edit_" + action["action_id"] + "_field_"
        app.text_input(key=key + "task").set_value("My unsaved draft").run()
        other = WorkflowRepository(self.database)
        other.upsert_action("R01", {**action, "owner": "M5"})
        app.run()
        self.assertTrue(app.button(key=key + "save").disabled)
        self.assertEqual(app.text_input(key=key + "task").value, "My unsaved draft")
        self.assertEqual(app.session_state["m1_R01_snapshot"]["version"], 1)
        self.assertEqual(other.load_actions("R01")[0]["owner"], "M5")
        app.button(key=key + "reload").click().run()
        self.assertFalse(app.exception)
        self.assertFalse(app.button(key=key + "save").disabled)
        self.assertEqual(app.text_input(key=key + "owner").value, "M5")
        self.assertEqual(app.session_state["m1_R01_snapshot"]["version"], 2)

    def test_connected_entry_loads_the_shared_database(self):
        self.create_action()
        environment = {key: os.environ.get(key) for key in ("PE6211_DB_PATH", "PE6211_RETRO_ID")}
        try:
            os.environ["PE6211_DB_PATH"] = str(self.database)
            os.environ["PE6211_RETRO_ID"] = "R01"
            app = AppTest.from_file(str(ROOT / "M1_action_board" / "m1_connected_app.py"), default_timeout=20).run()
            self.assertFalse(app.exception)
            self.assertTrue(any(item.value == "Write a change log" for item in app.text))
        finally:
            for key, value in environment.items():
                if value is None:
                    os.environ.pop(key, None)
                else:
                    os.environ[key] = value


if __name__ == "__main__":
    unittest.main()
