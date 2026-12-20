import json
import tempfile
import sqlite3
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Barrier

from M5_backend.workflow import WorkflowRepository, ConflictError
from M5_backend.storage import Repository

class TestSprint2Workflow(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.db=Path(self.tmp.name)/"workflow.db"
        self.repo=WorkflowRepository(self.db)

    def tearDown(self):
        self.tmp.cleanup()

    def seed(self, retro="R01"):
        self.repo.save_feedback(retro,"Fictional checklist changed","Two synthetic tasks needed rework","req-1")
        feedback=self.repo.list_feedback(retro)
        draft={"warnings":[],"themes":[{"theme_id":"T01","theme_title_en":"Checklist changes",
            "theme_title_zh":"Checklist changes","summary_en":"Fictional checklist changed.",
            "feedback_ids":[feedback[0]["id"]],"confirmation_status":"pending",
            "sub_points":[{"point_en":"Checklist changed","status_tag":"factual_observation","feedback_ids":["FB01"]}]}],
            "m1_dropdown_preview":[]}
        self.repo.save_grouping_draft(retro,feedback,draft)
        return self.repo.get_review_context(retro)["grouping_revision"]

    def review(self, retro="R01",status="confirmed"):
        rev=self.seed(retro)
        return self.repo.save_review(retro,"T01",{"grouping_revision":rev,"review_status":status},0)

    def decision_input(self,review,status="adopted",id_="D01"):
        return {"decision_id":id_,"theme_id":review["theme_id"],
                "grouping_revision":review["grouping_revision"],"review_version":review["version"],
                "decision_status":status,"team_confirmed":True,
                "decision_text":"Try a shared checklist for the next fictional sprint."}

    def decide(self,retro="R01",status="adopted"):
        review=self.review(retro)
        return self.repo.save_decision(retro,self.decision_input(review,status),0)

    def action(self,retro="R01",**options):
        return {"retro_id":retro,"action_id":"A01","decision_id":"D01",
                "task":"Draft fictional checklist","owner":"M1","due_date":"2027-01-29",
                "status":"todo","success_criteria":"Checklist reviewed by the fictional team",
                "evidence":"",**options}

    def test_backward_compatible_existing_p0_database(self):
        p0=Repository(self.db.parent/"legacy.db")
        original=p0.save_feedback("R01","Legacy observation","Legacy impact","1")
        migrated=WorkflowRepository(p0.path)
        self.assertEqual(migrated.list_feedback("R01"),[original])
        self.assertEqual(migrated.load_actions("R01"),[])

    def test_round_trip_review_decision_action_across_reopen(self):
        self.decide()
        _,load,save=self.repo.action_board_inputs("R01")
        first=save(self.action())
        self.assertEqual(load(),[first])
        reopened=WorkflowRepository(self.db)
        self.assertEqual(reopened.load_actions("R01"),[first])
        self.assertEqual(reopened.list_decisions("R01")[0]["decision_status"],"adopted")

    def test_ai_draft_alone_cannot_create_action(self):
        self.seed()
        with self.assertRaises(ValueError):
            self.repo.upsert_action("R01",self.action())
        self.assertEqual(self.repo.load_actions("R01"),[])

    def test_final_decision_without_team_confirmation_rejected(self):
        review=self.review()
        d=self.decision_input(review); d["team_confirmed"]=False
        with self.assertRaises(ValueError):
            self.repo.save_decision("R01",d)

    def test_pending_or_rejected_review_cannot_adopt(self):
        for i,status in enumerate(["pending","rejected"]):
            retro=f"R{i}"
            review=self.review(retro,status)
            with self.assertRaises(ValueError):
                self.repo.save_decision(retro,self.decision_input(review))

    def test_stale_grouping_review_blocked(self):
        rev=self.seed()
        self.repo.save_feedback("R01","Another synthetic note","Other impact","req-2")
        with self.assertRaises(ConflictError):
            self.repo.save_review("R01","T01",{"grouping_revision":rev,"review_status":"confirmed"})

    def test_new_decision_from_invalidated_grouping_blocked(self):
        review=self.review()
        self.repo.save_feedback("R01","Another synthetic note","Other impact","req-2")
        with self.assertRaises(ConflictError):
            self.repo.save_decision("R01",self.decision_input(review))

    def test_review_source_ids_are_read_only(self):
        rev=self.seed()
        review=self.repo.save_review("R01","T01",{"grouping_revision":rev,"review_status":"confirmed","feedback_ids":["FAKE"]})
        self.assertEqual(review["feedback_ids"],["FB01"])

    def test_review_and_decision_retries_are_idempotent(self):
        rev=self.seed()
        review={"grouping_revision":rev,"review_status":"confirmed"}
        r1=self.repo.save_review("R01","T01",review,0)
        self.assertEqual(r1,self.repo.save_review("R01","T01",review,0))
        d=self.decision_input(r1)
        self.assertEqual(self.repo.save_decision("R01",d,0),self.repo.save_decision("R01",d,0))

    def test_stale_review_version_conflict(self):
        review=self.review()
        self.repo.save_review("R01","T01",{**review,"summary":"Revised by facilitator"},review["version"])
        with self.assertRaises(ConflictError):
            self.repo.save_review("R01","T01",{**review,"summary":"Stale edit"},review["version"])

    def test_two_rounds_isolated_even_same_ids(self):
        self.decide("R01");self.decide("R02")
        self.repo.upsert_action("R01",self.action("R01"))
        self.assertEqual(self.repo.load_actions("R02"),[])
        with self.assertRaises(ValueError):
            self.repo.upsert_action("R02",self.action("R01"))
        self.repo.upsert_action("R02",self.action("R02"))
        self.assertEqual(len(self.repo.load_actions("R01")),1)

    def test_noneligible_states_block_new_actions(self):
        for i,state in enumerate(["pending","deferred","rejected"]):
            retro=f"R{i}"
            self.decide(retro,state)
            with self.assertRaises(ValueError):
                self.repo.upsert_action(retro,self.action(retro))

    def test_trial_allows_action(self):
        self.decide(status="trial")
        self.assertEqual(self.repo.upsert_action("R01",self.action())["version"],1)

    def test_completed_action_requires_evidence(self):
        self.decide()
        with self.assertRaises(ValueError):
            self.repo.upsert_action("R01",self.action(status="done"))
        self.assertEqual(self.repo.upsert_action("R01",self.action(status="done",evidence="Synthetic proof"))["status"],"done")

    def test_action_idempotency_and_server_owned_timestamps(self):
        self.decide()
        a=self.action(created_at="fake",updated_at="fake")
        first=self.repo.upsert_action("R01",a)
        second=self.repo.upsert_action("R01",a)
        self.assertEqual(first,second)
        self.assertNotEqual(first["created_at"],"fake")
        self.assertEqual(len(self.repo.load_actions("R01")),1)

    def test_concurrent_updates_one_wins_other_conflicts(self):
        self.decide()
        record=self.repo.upsert_action("R01",self.action())
        barrier=Barrier(2)
        def update(task):
            local=WorkflowRepository(self.db)
            barrier.wait(timeout=5)
            try:
                local.upsert_action("R01",{**record,"task":task})
                return "saved"
            except ConflictError:
                return "conflict"
        with ThreadPoolExecutor(max_workers=2) as pool:
            result=list(pool.map(update,["Writer A","Writer B"]))
        self.assertCountEqual(result,["saved","conflict"])
        self.assertEqual(self.repo.load_actions("R01")[0]["version"],2)

    def test_existing_action_can_follow_up_after_deferred(self):
        d=self.decide()
        a=self.repo.upsert_action("R01",self.action())
        self.repo.save_decision("R01",{**d,"decision_status":"deferred"},d["version"])
        self.assertEqual(self.repo.upsert_action("R01",{**a,"status":"in_progress"})["status"],"in_progress")
        with self.assertRaises(ValueError):
            self.repo.upsert_action("R01",self.action(action_id="A02"))

    def test_export_only_reviewed_fields_and_eligible_decisions(self):
        d=self.decide()
        self.repo.upsert_action("R01",self.action(evidence="private-local-proof"))
        export=self.repo.export_reviewed_round("R01")
        self.assertEqual(set(export),{"retro_id","decisions","actions"})
        self.assertEqual(set(export["actions"][0]),{"action_id","decision_id","task","owner","due_date","status","success_criteria"})
        encoded=json.dumps(export)
        for private in ["private-local-proof","feedback_ids","created_at","updated_at","FB01","grouping_revision"]:
            self.assertNotIn(private,encoded)
        self.repo.save_decision("R01",{**d,"decision_status":"deferred"},d["version"])
        self.assertEqual(self.repo.export_reviewed_round("R01"),{"retro_id":"R01","decisions":[],"actions":[]})

    def test_review_changed_blocks_new_action_and_export(self):
        d=self.decide()
        review=self.repo.list_reviews("R01",d["grouping_revision"])[0]
        self.repo.save_review("R01","T01",{**review,"summary":"Review revised"},review["version"])
        with self.assertRaises(ValueError):
            self.repo.upsert_action("R01",self.action())
        self.assertEqual(self.repo.list_decisions("R01",eligible_only=True),[])

    def test_failed_database_save_can_retry_same_action_id(self):
        self.decide()
        with self.repo.connection() as conn:
            conn.execute("CREATE TRIGGER simulated_save_failure BEFORE INSERT ON action_cards "
                         "BEGIN SELECT RAISE(ABORT,'synthetic save failure'); END")
        with self.assertRaises(sqlite3.IntegrityError):
            self.repo.upsert_action("R01",self.action())
        self.assertEqual(self.repo.load_actions("R01"),[])
        self.assertEqual(len(self.repo.list_decisions("R01")),1)
        with self.repo.connection() as conn:
            conn.execute("DROP TRIGGER simulated_save_failure")
        first=self.repo.upsert_action("R01",self.action())
        self.assertEqual(first,self.repo.upsert_action("R01",self.action()))
        self.assertEqual(len(self.repo.load_actions("R01")),1)

    def test_invalid_date_status_and_blank_required_fields(self):
        self.decide()
        for changes in ({"due_date":"2027-02-30"},{"status":"unknown"},{"owner":" "},{"task":""}):
            with self.assertRaises(ValueError):
                self.repo.upsert_action("R01",self.action(**changes))
        self.assertEqual(self.repo.load_actions("R01"),[])

    def test_stale_decision_edit_conflict_preserves_original(self):
        d=self.decide()
        updated=self.repo.save_decision("R01",{**d,"decision_text":"Updated synthetic decision"},d["version"])
        with self.assertRaises(ConflictError):
            self.repo.save_decision("R01",{**d,"decision_text":"Stale edit"},d["version"])
        self.assertEqual(self.repo.list_decisions("R01"),[updated])

    def test_action_cannot_use_decision_from_other_round(self):
        self.decide("R01")
        self.seed("R02")
        with self.assertRaises(ValueError):
            self.repo.upsert_action("R02",self.action("R02"))

    def test_action_link_cannot_be_silently_changed(self):
        d=self.decide()
        review=self.repo.list_reviews("R01",d["grouping_revision"])[0]
        self.repo.save_decision("R01",self.decision_input(review,id_="D02"))
        a=self.repo.upsert_action("R01",self.action())
        with self.assertRaises(ValueError):
            self.repo.upsert_action("R01",{**a,"decision_id":"D02"})
        self.assertEqual(self.repo.load_actions("R01"),[a])

if __name__ == "__main__":
    unittest.main()

