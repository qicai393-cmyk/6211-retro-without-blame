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
            from M5_backend.ai import check_model_wording
            response = request_grouping(client, [row])
            check_model_wording(response, [row])
            return response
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
            self.assertEqual(rejected, ["T01","T03"] if name=="tuning" else ["T04","T05"])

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


class SourceDraftTests(unittest.TestCase):
    def setUp(self):
        from m5_regression import SETS
        self.rows, self.raw = {}, {}
        for name, (file, *_) in SETS.items():
            self.rows[name] = json.loads((ROOT/"M6_grouping"/file).read_bytes())
            self.raw[name] = json.loads(
                (ROOT/"evidence"/"M5"/f"live_ea2885f_{name}.json").read_bytes())["raw"]

    def draft(self, name):
        from M5_backend.ai import build_draft
        return build_draft(self.raw[name], self.rows[name])

    def points(self, name):
        return {fid: p for t in self.draft(name)["themes"] for p in t["sub_points"]
                for fid in p["feedback_ids"]}

    def test_accounts(self):
        points = self.points("blind")
        self.assertIsNot(points["FB26"], points["FB27"])
        for fid in ("FB26", "FB27"):
            self.assertEqual(points[fid]["status_tag"], "coexisting_view_not_adjudicated")
        self.assertNotIn("causing", points["FB26"]["point_en"])
        self.assertIn("not the sign-off order", points["FB27"]["point_en"])

    def test_all_impacts_and_duplicates(self):
        for name, rows in self.rows.items():
            points = self.points(name)
            for row in rows:
                if row["id"] != "FB15":
                    self.assertIn(row["impact"], points[row["id"]]["point_en"])
            for a, b in ([("FB05", "FB09"), ("FB06", "FB10")] if name=="tuning"
                         else [("FB28", "FB29")]):
                self.assertIs(points[a], points[b])
                self.assertCountEqual(points[a]["feedback_ids"], [a,b])
                self.assertIn("same wording was reported by multiple accounts", points[a]["point_en"])
                self.assertEqual(points[a]["status_tag"], "factual_observation")
        self.assertEqual(self.points("tuning")["FB11"]["feedback_ids"], ["FB11"])
        self.assertEqual(self.points("tuning")["FB07"]["status_tag"], "opinion_or_incomplete_info")

    def test_summaries_and_preview(self):
        from M5_backend.ai import load_validator
        for name in self.rows:
            draft = self.draft(name)
            summaries = " ".join(t["summary_en"] for t in draft["themes"])
            self.assertNotRegex(summaries, "estimation accuracy|caused debugging|complicating debugging")
            result = load_validator()(self.rows[name], draft)
            self.assertEqual(result["warnings"], [])
            self.assertEqual(result["m1_dropdown_preview"], [
                dict(id=t["theme_id"], title=t["theme_title_en"], feedbackIds=t["feedback_ids"],
                     confirmation_status="pending") for t in draft["themes"]])

    def test_unknown_or_missing_links_stop(self):
        theme = self.raw["blind"]["themes"][0]
        theme["sub_points"][0]["feedback_ids"] = ["unknown"]
        with self.assertRaises(ValueError):
            self.draft("blind")

    def test_model_response_is_unchanged(self):
        from m5_regression import run
        for name in self.rows:
            client = Mock()
            original = json.dumps(self.raw[name])
            client.generate.return_value = original
            record = run(name, client)
            client.generate.assert_called_once()
            self.assertEqual(record["raw"], json.loads(original))
            self.assertNotEqual(record["raw"], record["draft"])

    def test_alternate_ids_and_separate_impacts(self):
        from M5_backend.faithfulness import source_draft
        rows = [dict(id=i, observation="The job stopped.", impact=impact)
                for i, impact in [("A","Tests paused."),("B","Work continued.")]]
        t = dict(summary_en="Job interruption", feedback_ids=["A","B"],
                 confirmation_status="pending", sub_points=[dict(point_en="Job stopped",
                 feedback_ids=["A","B"],status_tag="factual_observation")])
        points = source_draft({"themes":[t]}, rows, {})["themes"][0]["sub_points"]
        self.assertEqual([p["feedback_ids"] for p in points], [["A"],["B"]])

    def test_replay_manifest_and_separation(self):
        import hashlib
        from m5_regression import save_record, run
        with tempfile.TemporaryDirectory() as tmp:
            for name in ("tuning", "blind"):
                result = run(name, saved=True)
                self.assertEqual(result["mode"], "replay_ea2885f")
                self.assertEqual(result["raw"], self.raw[name])
                path = save_record(tmp, result)
                with self.assertRaises(FileExistsError):
                    save_record(tmp, result)
            hashes = (Path(tmp)/"SHA256SUMS").read_text().splitlines()
            self.assertEqual(len(hashes), 2)
            for line in hashes:
                digest, filename = line.split()
                self.assertEqual(digest, hashlib.sha256((Path(tmp)/filename).read_bytes()).hexdigest())
            with self.assertRaises(ValueError):
                save_record(tmp, {"mode":"live", "dataset":"target"})

    def test_saved_replay_never_calls_provider(self):
        from m5_regression import run
        client = Mock()
        with self.assertRaises(ValueError):
            run("blind", client, saved=True)
        client.generate.assert_not_called()
