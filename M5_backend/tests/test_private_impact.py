"""Synthetic, offline M5 request and persistence boundaries."""
import json
from pathlib import Path
import unittest
from unittest.mock import Mock

from M5_backend.ai import AIError, group_feedback, grouping_prompt
from M5_backend.privacy import DiscussionView, discussion_text, prepare_request
from m5_regression import run

ROOT = Path(__file__).resolve().parents[2]
SOURCE = json.loads((ROOT / "M6_grouping/feedback_tuning_FB01_FB15.json").read_text("utf-8-sig"))[-1]


def sample():
    text = "The rollout was delayed. The cause was not specified."
    return dict(theme_id="T08", theme_title_en="Rollout Delay", theme_title_zh="Rollout Delay",
                summary_en=text, feedback_ids=["FB15"], confirmation_status="pending",
                sub_points=[dict(point_en=text, feedback_ids=["FB15"], status_tag="factual_observation")])


class PrivateImpact(unittest.TestCase):
    def setUp(self):
        self.repo = Mock()
        self.repo.list_feedback.return_value = [SOURCE]
        self.client = Mock()

    def group(self, themes):
        self.client.generate.return_value = json.dumps(dict(themes=themes))
        return group_feedback(self.repo, "R", self.client, synthetic_data_confirmed=True)

    def test_original_live_regression_rejected(self):
        path = ROOT / "evidence/M5/gemini_live_tuning.json"
        themes = json.loads(path.read_text("utf-8-sig"))["validated"]["themes"]
        with self.assertRaises(AIError):
            self.group(themes)
        self.repo.save_grouping_draft.assert_not_called()

    def test_discussion_masks_source_copy_and_preserves_repository(self):
        view = DiscussionView(self.repo)
        row, = view.list_feedback("R")
        self.assertEqual(row["id"], SOURCE["id"])
        self.assertEqual(row["impact"], sample()["summary_en"])
        self.assertEqual(row["observation"], "Identifying context withheld.")
        self.assertIn("@", self.repo.list_feedback("R")[0]["observation"])
        self.assertIs(view.save_review, self.repo.save_review)

    def test_transport_and_storage(self):
        result = self.group([sample()])
        prompt, sent = self.client.generate.call_args.args
        self.assertTrue(prompt.startswith(grouping_prompt()))
        self.assertIn("M5 integration", prompt)
        self.assertEqual(sent, [dict(id="FB15", observation="Protected report.",
                                     impact=sample()["summary_en"])])
        self.assertEqual(discussion_text(SOURCE), sample()["summary_en"])
        self.assertIn("@", SOURCE["observation"])
        self.assertEqual(result["themes"], [sample()])
        self.repo.save_grouping_draft.assert_called_once_with("R", [SOURCE], result)

    def test_compatibility_title_may_be_a_safe_translation(self):
        t = dict(sample(), theme_title_zh="\u53d1\u5e03\u5ef6\u8fdf")
        self.assertEqual(self.group([t])["themes"], [t])
        for suffix in ("\u0035\u6708\u0031\u0032\u65e5", " Alex", " (night shift)"):
            with self.assertRaises(AIError):
                self.group([dict(t, theme_title_zh=t["theme_title_zh"] + suffix)])

    def test_explicit_cause_requires_review_instead_of_claiming_unknown(self):
        self.repo.list_feedback.return_value = [dict(SOURCE, observation="Night shift. A fault caused the delay.")]
        with self.assertRaises(AIError):
            self.group([sample()])
        self.client.generate.assert_not_called()

    def test_target_and_application_use_same_filter(self):
        self.group([sample()])
        args = self.client.generate.call_args
        self.assertEqual(run("target", self.client)["raw"]["themes"], [sample()])
        self.assertEqual(self.client.generate.call_args, args)

    def test_different_id_date_subject_and_status(self):
        row = dict(id="FB91", observation="Sole engineer on call, May 19", impact="A release was postponed.")
        self.repo.list_feedback.return_value = [row]
        event = "A release was postponed. The cause was not specified."
        t = sample()
        t.update(theme_title_en="Release Postponement", theme_title_zh="Release Postponement",
                 feedback_ids=["FB91"], summary_en=event)
        t["sub_points"][0].update(feedback_ids=["FB91"], point_en=event)
        self.assertEqual(self.group([t])["themes"], [t])
        self.assertNotIn("May", str(self.client.generate.call_args.args[1]))

    def test_ordinary_dates_kept(self):
        for obs in ("Outage on 12 May.", "Release completed on 2026-05-12.", "One account said testing paused."):
            rows = [dict(id="FB15", observation=obs, impact="A retest was needed.")]
            self.assertEqual(prepare_request("base", rows), ("base", rows, {}))
            self.assertIn(obs, discussion_text(rows[0]))

    def test_uncertain_impact_stops_before_transport(self):
        for obs in ("Only night operator", "Teammate Taylor", "user@example.invalid",
                    "On-call duty, 2026-05-12", "Staff ID 455", "Sunday shift"):
            for impact in ("The rollout was not delayed.", "A deployment may be delayed.",
                           "The launch was delayed because tests failed.", "The build was blocked. Actually it ran."):
                row = dict(id="FB01", observation=obs, impact=impact)
                self.repo.list_feedback.return_value = [row]
                with self.assertRaises(AIError):
                    self.group([sample()])
                self.assertNotIn(obs, discussion_text(row))
        self.client.generate.assert_not_called()
        self.repo.save_grouping_draft.assert_not_called()

    def test_rejects_leak_event_loss_invented_cause_and_wrong_status(self):
        for field, value in [
            ("theme_title_en", "Release Delay"), ("theme_title_zh", "12 May"), ("theme_id", "Alex"),
            ("summary_en", "One person handled deployment."), ("summary_en", "No rollout delay."),
            ("point_en", "Staffing caused the rollout delay. The cause was not specified."),
            ("point_en", sample()["summary_en"] + " May 12 night shift."),
            ("status_tag", "opinion_or_incomplete_info"), ("confirmation_status", "accepted")]:
            with self.subTest(field=field):
                t = sample()
                (t if field in t else t["sub_points"][0])[field] = value
                with self.assertRaises(AIError):
                    self.group([t])
        self.repo.save_grouping_draft.assert_not_called()

    def test_no_repair_of_missing_shared_or_duplicate_links(self):
        for themes in ([], [sample(), sample()], [dict(sample(), feedback_ids=["FB15", "FB03"])],
                       [dict(sample(), sub_points=[])]):
            with self.assertRaises(AIError):
                self.group(themes)
        self.repo.save_grouping_draft.assert_not_called()
