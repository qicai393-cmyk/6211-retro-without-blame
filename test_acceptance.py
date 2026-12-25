import unittest, re, json, tempfile, os
from pathlib import Path
from unittest.mock import patch, Mock
from integration_helpers import extras, public_export, safe_text
from streamlit.testing.v1 import AppTest
from M5_backend.workflow import WorkflowRepository

class Acceptance(unittest.TestCase):
    def test_scenarios(self):
        cases=Path("M2_questions/test_cases.md").read_text(encoding="utf8").split("## 0")[1:]
        self.assertEqual(len(cases),6)
        total=0
        for case, expected in zip(cases,["acknowledged","","checklist history","planned","unverified","filters"]):
            rows=[dict(id=i,observation=o,impact=p) for i,o,p in re.findall(r"\| (F\d+) \| (.*?) \| (.*?) \|",case)]
            total+=len(rows)
            draft={"themes":[dict(theme_id="T",feedback_ids=[x["id"] for x in rows])]}
            q=extras(draft,rows)["T"]["question"]
            if expected:
                self.assertIn(expected,q)
            else:
                self.assertEqual(q,"")
            self.assertNotIn("overnight reviewer",q)
        self.assertEqual(total,15)

    def test_outbound(self):
        from M5_backend.ai import OpenAICompatible
        with patch("urllib.request.urlopen") as call:
            call.return_value.__enter__.return_value.read.return_value=b'{"choices":[{"message":{"content":"ok"}}]}'
            OpenAICompatible("https://example.invalid","dummy","mock").generate("test",[{"id":"F10","observation":"The only overnight reviewer ignored the handoff message."}])
            payload=call.call_args.args[0].data
            self.assertNotIn(b"overnight reviewer",payload)
            self.assertIn(b"F10",payload)

    def test_export(self):
        repo=Mock()
        repo.export_reviewed_round.return_value={"decisions":[{"theme_title":"private","decision_text":"Agreed"}]}
        self.assertNotIn("private",str(public_export(repo,"R")))

    def test_export_ui(self):
        with tempfile.TemporaryDirectory() as tmp,patch.dict(os.environ, PE6211_DB_PATH=tmp+"/export.db",PE6211_RETRO_ID="R01"):
            a=AppTest.from_file("app.py",default_timeout=25).run()
            a.sidebar.radio[0].set_value("Export").run()
            self.assertFalse(a.exception)
            self.assertTrue(a.info)
            self.assertFalse(a.get("download_button"))
