from streamlit.testing.v1 import AppTest
import tempfile,os,unittest
from unittest.mock import patch
from M5_backend.workflow import WorkflowRepository, ConflictError

def get(items,label):
    return next(x for x in items if x.label.startswith(label))

class Flow(unittest.TestCase):
    def test_flow(self):
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, PE6211_DB_PATH=tmp+"/test.db",PE6211_RETRO_ID="R01"):
            def start():
                return AppTest.from_file("app.py",default_timeout=20).run()
            a=start()
            a.text_area[0].input("Changed scope")
            a.text_area[1].input("Rework")
            get(a.button,"Submit").click().run()
            get(a.button,"Prepare topics").click().run()
            a.sidebar.radio[0].set_value("Discussion").run()
            self.assertFalse(a.exception)
            self.assertTrue(get(a.button,"Confirm").disabled)
            get(a.text_area,"Supporting").input("private-note").run()
            get(a.checkbox,"Information").check().run()
            get(a.button,"Save supporting").click().run()
            a=start()
            a.sidebar.radio[0].set_value("Discussion").run()
            self.assertEqual(get(a.text_area,"Supporting").value,"private-note")
            get(a.button,"Confirm").click().run()
            get(a.text_area,"Decision").input("Use checklist").run()
            get(a.selectbox,"Outcome").select("trial").run()
            get(a.checkbox,"The team").check().run()
            btn=get(a.button,"Record decision")
            self.assertFalse(btn.disabled)
            btn.click().run()
            repo=WorkflowRepository(tmp+"/test.db")
            decision,=repo.list_decisions("R01",eligible_only=True)
            a.sidebar.radio[0].set_value("Actions").run()
            self.assertFalse(a.exception)
            a.button(key="m1_R01_new_"+decision["decision_id"]).click().run()
            from datetime import date
            k="m1_R01_new_"+decision["decision_id"]+"_field_"
            a.text_input(key=k+"task").set_value("Write checklist")
            a.text_input(key=k+"owner").set_value("M1")
            a.date_input(key=k+"due_date").set_value(date(2027,1,29))
            a.text_area(key=k+"criteria").set_value("All steps reviewed")
            a.button(key=k+"save").click().run()
            self.assertFalse(a.exception)
            repo=WorkflowRepository(tmp+"/test.db")
            action,=repo.export_reviewed_round("R01")["actions"]
            self.assertEqual(action["task"],"Write checklist")
            self.assertEqual(action["decision_id"],decision["decision_id"])
            self.assertEqual(repo.load_actions("R02"),[])
            self.assertNotIn("private-note",str(repo.export_reviewed_round("R01")))
            rev=repo.get_review_context("R01")["grouping_revision"]
            with self.assertRaises(ConflictError):
                repo.review_notes("R01",rev,"TFB01",notes="stale",version=0)
            with self.assertRaises(ConflictError):
                repo.save_review("R01","TFB01",dict(grouping_revision=rev,review_status="pending",notes_version=0))
            repo.save_feedback("R01","New","Impact","new")
            with self.assertRaises(ConflictError):
                repo.review_notes("R01",rev,"TFB01")
