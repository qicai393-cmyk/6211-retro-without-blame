import json
import tempfile
import unittest
import io
import urllib.error
from unittest.mock import patch
from pathlib import Path
from M5_backend.storage import Repository
from M5_backend.ai import AIError, OpenAICompatible, GEMINI_ENDPOINT, GEMINI_MODEL, group_feedback, load_validator, grouping_prompt

HERE = Path(__file__).parent


class FixtureAI:
    # This transport is a deterministic test double, not a real AI call.
    def generate(self, prompt, items):
        return json.dumps({"themes": [{
            "theme_id": "T01",
            "theme_title_en": "Changed Checklist",
            "theme_title_zh": "Changed Checklist",
            "summary_en": "The fictional checklist changed.",
            "feedback_ids": [items[0]["id"]],
            "confirmation_status": "pending",
            "sub_points": [{"point_en": "Checklist changed", "feedback_ids": [items[0]["id"]],
                            "status_tag": "factual_observation"}]
        }]})


class BrokenAI:
    def generate(self, prompt, items):
        return "not JSON"


class TimedOutAI:
    def generate(self, prompt, items):
        raise TimeoutError("simulated")


class TestP0(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "test.db"
        self.repo = Repository(self.path)

    def tearDown(self):
        self.tmp.cleanup()

    def seed(self):
        return self.repo.save_feedback("R01", "Fictional checklist changed", "Two tasks needed rework", "one")

    def test_persistence_after_reopen(self):
        item = self.seed()
        self.assertEqual([item], Repository(self.path).list_feedback("R01"))
        self.assertEqual("FB01", item["id"])

    def test_blank_input_rejected(self):
        with self.assertRaises(ValueError):
            self.repo.save_feedback("R01", " ", "Impact", "one")
        self.assertEqual([], self.repo.list_feedback("R01"))

    def test_round_isolation(self):
        self.seed()
        other = self.repo.save_feedback("R02", "Other fictional issue", "Other effect", "one")
        self.assertEqual("FB01", other["id"])
        self.assertNotEqual(self.repo.list_feedback("R01"), self.repo.list_feedback("R02"))

    def test_retry_is_idempotent(self):
        self.assertEqual(self.seed(), self.seed())
        self.assertEqual(1, len(self.repo.list_feedback("R01")))
        with self.assertRaises(ValueError):
            self.repo.save_feedback("R01", "Different", "Impact", "one")

    def test_fixture_grouping_and_pending_draft(self):
        self.seed()
        result = group_feedback(self.repo, "R01", FixtureAI(), synthetic_data_confirmed=True)
        self.assertEqual(result, Repository(self.path).load_grouping_draft("R01"))
        self.assertEqual("pending", result["themes"][0]["confirmation_status"])
        self.assertEqual(["FB01"], result["themes"][0]["feedback_ids"])

    def test_malformed_json_fails_without_draft(self):
        self.seed()
        with self.assertRaises(AIError):
            group_feedback(self.repo, "R01", BrokenAI(), synthetic_data_confirmed=True)
        self.assertIsNone(self.repo.load_grouping_draft("R01"))

    def test_timeout_fails_without_draft(self):
        self.seed()
        with self.assertRaises(AIError):
            group_feedback(self.repo, "R01", TimedOutAI(), synthetic_data_confirmed=True)
        self.assertIsNone(self.repo.load_grouping_draft("R01"))

    def test_unconfirmed_data_never_sent(self):
        self.seed()
        with self.assertRaises(AIError):
            group_feedback(self.repo, "R01", FixtureAI())

    def test_live_call_blocked_without_verified_free_credit(self):
        with patch.dict("os.environ", {}, clear=True):
            with self.assertRaises(AIError):
                OpenAICompatible.from_env()

    def test_gemini_request_uses_pinned_model_and_endpoint(self):
        env = {"M5_GOOGLE_FREE_TIER_CONFIRMED": "YES", "GEMINI_API_KEY": "fictional-test-key", "M5_USE_LEGACY_ENV_KEY": "YES"}
        with patch.dict("os.environ", env, clear=True):
            client = OpenAICompatible.from_env()
            mock_payload = {"choices": [{"message": {"content": '{"themes":[]}'}}]}
            with patch("urllib.request.urlopen", return_value=io.BytesIO(json.dumps(mock_payload).encode())) as send:
                self.assertEqual(client.generate("Synthetic prompt", []), '{"themes":[]}')
                request = send.call_args.args[0]
                body = json.loads(request.data)
                self.assertEqual(request.full_url, GEMINI_ENDPOINT)
                self.assertEqual(body["model"], GEMINI_MODEL)
                self.assertEqual(request.get_header("Authorization"), "Bearer fictional-test-key")
                self.assertNotIn("tools", body)
                self.assertEqual(send.call_count, 1)

    def test_unapproved_model_rejected_without_network(self):
        env = {"M5_GOOGLE_FREE_TIER_CONFIRMED": "YES", "GEMINI_API_KEY": "fictional-test-key", "M5_USE_LEGACY_ENV_KEY": "YES", "M5_AI_MODEL": "unapproved-model"}
        with patch.dict("os.environ", env, clear=True), patch("urllib.request.urlopen") as send:
            with self.assertRaises(AIError):
                OpenAICompatible.from_env()
            send.assert_not_called()

    def test_quota_exhaustion_stops_without_retry(self):
        env = {"M5_GOOGLE_FREE_TIER_CONFIRMED": "YES", "GEMINI_API_KEY": "fictional-test-key", "M5_USE_LEGACY_ENV_KEY": "YES"}
        with patch.dict("os.environ", env, clear=True):
            client = OpenAICompatible.from_env()
            failure = urllib.error.HTTPError(GEMINI_ENDPOINT, 429, "quota exhausted", {}, None)
            with patch("urllib.request.urlopen", side_effect=failure) as send:
                with self.assertRaisesRegex(AIError, "without retry"):
                    client.generate("Synthetic prompt", [])
                self.assertEqual(send.call_count, 1)

    def test_new_feedback_invalidates_draft(self):
        self.seed()
        group_feedback(self.repo, "R01", FixtureAI(), synthetic_data_confirmed=True)
        self.repo.save_feedback("R01", "New fictional comment", "Additional delay", "two")
        self.assertIsNone(self.repo.load_grouping_draft("R01"))

    def test_upstream_fixture_structural_validation(self):
        # Replay of M6's preserved output, not a new AI run or blind test.
        items = json.loads((HERE / "feedback_blind_test_FB22_FB29.json").read_text(encoding="utf-8"))
        output = json.loads((HERE / "blind_output_v1.1_FB22_FB29_tester.json").read_text(encoding="utf-8"))
        result = load_validator()(items, output)
        self.assertEqual([], result["warnings"])
        self.assertEqual(sorted(i["id"] for i in items),
                         sorted(fid for theme in result["themes"] for fid in theme["feedback_ids"]))
        self.assertTrue(all(t["confirmation_status"] == "pending" for t in result["themes"]))

    def test_hallucinated_id_repaired_with_warning(self):
        self.seed()
        items = self.repo.list_feedback("R01")
        output = json.loads(FixtureAI().generate(grouping_prompt(), items))
        output["themes"][0]["feedback_ids"].append("FB99")
        result = load_validator()(items, output)
        self.assertTrue(result["warnings"])
        self.assertNotIn("FB99", result["themes"][0]["feedback_ids"])


if __name__ == "__main__":
    unittest.main()

