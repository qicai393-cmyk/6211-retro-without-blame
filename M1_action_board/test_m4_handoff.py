"""Offline page-to-page check; run in the prepared M5 integration preview."""

from datetime import date
from pathlib import Path
import os
import tempfile
import unittest
from unittest.mock import patch

from streamlit.testing.v1 import AppTest
from M5_backend.workflow import WorkflowRepository

APP_PATH = Path(__file__).resolve().parents[1] / "app.py"

def labelled(items, prefix):
    return next(item for item in items if item.label.startswith(prefix))


@unittest.skipUnless(APP_PATH.is_file(), "Prepare the M5 integration preview first")
class M4ActionHandoff(unittest.TestCase):
    def test_confirm_create_complete_and_reopen(self):
        with tempfile.TemporaryDirectory() as folder, patch.dict(
            os.environ, PE6211_DB_PATH=str(Path(folder) / "synthetic.db"),
            PE6211_RETRO_ID="M1-HANDOFF", M5_GOOGLE_FREE_TIER_CONFIRMED="",
        ):
            def start():
                return AppTest.from_file(str(APP_PATH), default_timeout=20).run()

            app = start()
            app.text_area[0].input("The checklist changed after kickoff")
            app.text_area[1].input("The team repeated acceptance checks")
            labelled(app.button, "**Submit").click().run()
            app.sidebar.radio[0].set_value("Discussion").run()
            labelled(app.button, "Prepare topics").click().run()
            self.assertTrue(labelled(app.button, "Confirm").disabled)
            app.sidebar.radio[0].set_value("Actions").run()
            self.assertFalse(any(x.label.startswith("Create action") for x in app.button))
            app.sidebar.radio[0].set_value("Discussion").run()
            labelled(app.text_area, "Supporting").input("Synthetic meeting record checked").run()
            labelled(app.checkbox, "Information").check().run()
            labelled(app.button, "Save supporting").click().run()
            labelled(app.button, "Confirm").click().run()
            labelled(app.text_area, "Decision").input("Trial a shared acceptance checklist").run()
            labelled(app.selectbox, "Outcome").select("trial").run()
            labelled(app.checkbox, "The team").check().run()
            labelled(app.button, "Record decision").click().run()

            repo = WorkflowRepository(os.environ["PE6211_DB_PATH"])
            decision, = repo.list_decisions("M1-HANDOFF", eligible_only=True)
            app.sidebar.radio[0].set_value("Actions").run()
            app.button(key="m1_M1-HANDOFF_new_" + decision["decision_id"]).click().run()
            key = "m1_M1-HANDOFF_new_" + decision["decision_id"] + "_field_"
            app.text_input(key=key + "task").set_value("Publish the checklist")
            app.text_input(key=key + "owner").set_value("M1")
            app.date_input(key=key + "due_date").set_value(date(2027, 1, 29))
            app.text_area(key=key + "criteria").set_value("Team checks all acceptance items")
            app.button(key=key + "save").click().run()
            self.assertFalse(app.exception)

            action, = repo.load_actions("M1-HANDOFF")
            self.assertEqual(action["decision_id"], decision["decision_id"])
            app = start()
            app.sidebar.radio[0].set_value("Actions").run()
            app.button(key="m1_M1-HANDOFF_edit_" + action["action_id"]).click().run()
            key = "m1_M1-HANDOFF_edit_" + action["action_id"] + "_field_"
            app.selectbox(key=key + "status").select("done").run()
            app.button(key=key + "save").click().run()
            self.assertTrue(any("completion evidence" in x.value.lower() for x in app.error))
            self.assertEqual(repo.load_actions("M1-HANDOFF")[0]["status"], "todo")
            self.assertEqual(app.text_input(key=key + "task").value, "Publish the checklist")
            app.text_area(key=key + "evidence").input("Synthetic checklist reviewed by team")
            app.button(key=key + "save").click().run()
            self.assertFalse(app.exception)
            reopened = WorkflowRepository(os.environ["PE6211_DB_PATH"])
            saved, = reopened.load_actions("M1-HANDOFF")
            self.assertEqual(saved["status"], "done")
            self.assertEqual(saved["evidence"], "Synthetic checklist reviewed by team")
            exported = reopened.export_reviewed_round("M1-HANDOFF")
            self.assertEqual(exported["actions"][0]["status"], "done")
            self.assertNotIn("evidence", exported["actions"][0])
            self.assertEqual(reopened.load_actions("OTHER-ROUND"), [])
            app = start()
            app.sidebar.radio[0].set_value("Actions").run()
            self.assertFalse(app.exception)
            self.assertTrue(any("Publish the checklist" == x.value for x in app.text))


if __name__ == "__main__":
    unittest.main()
