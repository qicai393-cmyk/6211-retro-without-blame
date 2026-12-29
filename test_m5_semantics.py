import json
import os
import re
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from integration_helpers import extras, manual_topics, question
from M5_backend.ai import request_grouping
from M5_backend.privacy import prepare_request

ROOT = Path(__file__).resolve().parent
DEMO = dict(id="X", observation="The release checklist changed during the sprint.",
            impact="Two tasks needed rework.")
EXPECTED = "When did the release checklist change, and which two tasks needed rework?"


class SemanticReview(unittest.TestCase):
    def test_question_uses_content(self):
        self.assertEqual(question([DEMO]), EXPECTED)
        generic = question([dict(DEMO, id="FB01", impact="Details unknown.")])
        self.assertNotRegex(generic, "handoff|two tasks|afterward")

    def test_discussion(self):
        from streamlit.testing.v1 import AppTest
        from M5_backend.workflow import WorkflowRepository
        with tempfile.TemporaryDirectory() as d, patch.dict(os.environ,
                PE6211_DB_PATH=d+"/test.db", PE6211_RETRO_ID="R", M5_GOOGLE_FREE_TIER_CONFIRMED="NO"):
            repo = WorkflowRepository(d+"/test.db")
            repo.save_feedback("R", DEMO["observation"], DEMO["impact"], "demo")
            app = AppTest.from_file(str(ROOT/"app.py"), default_timeout=25).run()
            app.sidebar.radio[0].set_value("Discussion").run()
            next(b for b in app.button if b.label == "Prepare topics").click().run()
            self.assertFalse(app.exception)
            self.assertIn(EXPECTED, str([m.value for m in app.markdown]))

    def test_six_manual_scenarios(self):
        cases = (ROOT/"M2_questions/test_cases.md").read_text(encoding="utf8").split("## 0")[1:]
        self.assertEqual(len(cases), 6)
        for i, case in enumerate(cases):
            rows = [dict(id=k, observation=o, impact=p) for k,o,p in
                    re.findall(r"\| (F\d+) \| (.*?) \| (.*?) \|", case)]
            themes = manual_topics(rows)
            self.assertEqual(len(themes), [2,1,2,2,3,3][i])
            self.assertEqual([k for t in themes for k in t["feedback_ids"]], [r["id"] for r in rows])
            for r in rows:
                self.assertTrue(any(r["impact"] in t["summary_en"] for t in themes))
            questions = extras({"themes":themes}, rows)
            for item in questions.values():
                q = item["question"]
                if i == 1:
                    self.assertEqual(q, "")
                else:
                    self.assertIn(["acknowledged","","unverified","planned","unverified","filters"][i], q)
            if i == 4:
                safe = prepare_request("", rows)[1]
                self.assertNotRegex(str([themes, safe, questions]), "overnight reviewer|ignored")
                self.assertIn("unverified", safe[0]["observation"])

    def check_source(self, dataset, fid):
        src = ROOT/"M6_grouping"/("feedback_blind_test_FB22_FB29.json" if dataset=="blind" else "feedback_tuning_FB01_FB15.json")
        rows = json.loads(src.read_text(encoding="utf-8-sig"))
        row = next(r for r in rows if r["id"] == fid)
        raw = ROOT/"evidence/M5/FB15_2026-12-27_40f45d6"/(dataset+".raw.txt")
        old = json.loads(raw.read_text(encoding="utf-8-sig"))
        point = next(p for t in old["themes"] for p in t["sub_points"] if fid in p["feedback_ids"])
        client = Mock()
        def send():
            client.generate.return_value = json.dumps(old)
            return request_grouping(client, [row])
        with self.assertRaisesRegex(ValueError, "R1/R4"):
            send()
        point["point_en"] = row["observation"] + " " + row["impact"]
        if fid == "FB08":
            with self.assertRaisesRegex(ValueError, "impression"):
                send()
            point["status_tag"] = "opinion_or_incomplete_info"
        self.assertEqual(send(), old)
        self.assertIn("verbatim", client.generate.call_args.args[0])
        theme = next(t for t in old["themes"] if fid in t["feedback_ids"])
        theme["summary_en"] += " This led to delays."
        with self.assertRaises(ValueError):
            send()

    def test_checklist(self):
        self.check_source("blind", "FB25")

    def test_qualifiers(self):
        self.check_source("tuning", "FB08")
