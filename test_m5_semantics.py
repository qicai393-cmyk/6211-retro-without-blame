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
        # Isolate the archived point. Other themes may independently fail R1/R4.
        old = {"themes":[dict(feedback_ids=[fid], sub_points=[point],
                              summary_en=row["observation"] + " " + row["impact"])]}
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


class LiveRegression(unittest.TestCase):
    def test_preserved_live_records(self):
        from m5_regression import SETS, load_validator
        from M5_backend.privacy import check_response
        from M5_backend.faithfulness import constrain, verify, review_claims
        for name, (file, _, start, end) in SETS.items():
            rows = json.loads((ROOT/"M6_grouping"/file).read_text(encoding="utf-8-sig"))
            d = json.loads((ROOT/"evidence"/"M5"/f"live_ea2885f_{name}.json").read_bytes())
            self.assertEqual((d["mode"], d["dataset"]), ("live", name))
            _, safe, protected = prepare_request("", rows)
            check_response(d["raw"], protected)
            verify(d["raw"], constrain("", safe)[1])
            self.assertEqual(load_validator()(rows, d["raw"]), d["validated"])
            self.assertEqual(d["validated"]["warnings"], [])
            self.assertEqual(sorted(fid for t in d["raw"]["themes"] for fid in t["feedback_ids"]),
                             [f"FB{i:02}" for i in range(start, end+1)])
            rejected = []
            for t in d["raw"]["themes"]:
                with self.subTest(dataset=name, theme=t["theme_id"]):
                    try:
                        review_claims({"themes":[t]}, safe)
                    except ValueError:
                        rejected.append(t["theme_id"])
            self.assertEqual(rejected, ["T01","T03"] if name=="tuning" else ["T01","T04","T05"])

    def test_causal_statement_must_belong_to_linked_source(self):
        from M5_backend.faithfulness import review_claims
        rows = [dict(id="A", observation="The team waited.", impact="It caused a delay."),
                dict(id="B", observation="The team waited.", impact="Testing paused.")]
        t = dict(summary_en="Review timing", feedback_ids=["A","B"],
                 sub_points=[dict(point_en="It caused a delay.", feedback_ids=["A"])])
        review_claims({"themes":[t]}, rows)
        t["sub_points"][0]["feedback_ids"] = ["B"]
        with self.assertRaises(ValueError):
            review_claims({"themes":[t]}, rows)
