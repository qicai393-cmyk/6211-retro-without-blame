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
            get(a.button,"**Submit Feedback").click().run()
            a.sidebar.radio[0].set_value("Discussion").run()
            self.assertFalse(a.exception)
            get(a.button,"Prepare topics").click().run()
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
            a.sidebar.radio[0].set_value("Export").run()
            self.assertFalse(a.exception)
            self.assertEqual(len(a.get("download_button")),1)
            self.assertEqual(len(a.dataframe),2)
            self.assertNotIn("private-note",str(repo.export_reviewed_round("R01")))
            rev=repo.get_review_context("R01")["grouping_revision"]
            with self.assertRaises(ConflictError):
                repo.review_notes("R01",rev,"TFB01",notes="stale",version=0)
            with self.assertRaises(ConflictError):
                repo.save_review("R01","TFB01",dict(grouping_revision=rev,review_status="pending",notes_version=0))
            repo.save_feedback("R01","New","Impact","new")
            with self.assertRaises(ConflictError):
                repo.review_notes("R01",rev,"TFB01")

    def test_m3_retry(self):
        import sqlite3
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, PE6211_DB_PATH=tmp+"/test.db",PE6211_RETRO_ID="R01"):
            a=AppTest.from_file("app.py",default_timeout=20).run()
            get(a.button,"**Submit").click().run()
            self.assertEqual(len(a.error),2)
            a.text_area[0].input("A change")
            a.text_area[1].input("Rework")
            original=WorkflowRepository.save_feedback
            def uncertain(repo,*args,**kwargs):
                original(repo,*args,**kwargs)
                raise sqlite3.OperationalError("lost acknowledgement")
            with patch.object(WorkflowRepository,"save_feedback",uncertain):
                get(a.button,"**Submit").click().run()
            self.assertEqual(a.text_area[0].value,"A change")
            get(a.button,"**Submit").click().run()
            self.assertTrue(a.success)
            self.assertEqual(len(WorkflowRepository(tmp+"/test.db").list_feedback("R01")),1)

    def test_gemini_mock(self):
        import json
        from unittest.mock import Mock
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, PE6211_DB_PATH=tmp+"/test.db",PE6211_RETRO_ID="R01",M5_GOOGLE_FREE_TIER_CONFIRMED="YES"):
            repo=WorkflowRepository(tmp+"/test.db")
            repo.save_feedback("R01","Scope changed","Rework","req")
            a=AppTest.from_file("app.py",default_timeout=20).run()
            a.sidebar.radio[0].set_value("Discussion").run()
            self.assertTrue(get(a.button,"Group once").disabled)
            a.checkbox[0].check().run()
            client=Mock()
            client.generate.return_value=json.dumps({"themes":[dict(theme_id="T01",theme_title_en="Scope",theme_title_zh="Scope",summary_en="Scope changed",feedback_ids=["FB01"],confirmation_status="pending",sub_points=[dict(point_en="Scope changed",feedback_ids=["FB01"],status_tag="factual_observation")])]})
            with patch("M5_backend.ai.OpenAICompatible.from_env",return_value=client):
                get(a.button,"Group once").click().run()
            client.generate.assert_called_once()
            self.assertFalse(a.exception)
            self.assertTrue(repo.get_review_context("R01"))
            self.assertTrue(get(a.button,"Confirm").disabled)
