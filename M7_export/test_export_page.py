"""Exercise the Export route with a recording UI and a real temporary database."""
import json
import os
from pathlib import Path
import runpy
import sys
import unittest
from unittest.mock import MagicMock, patch

from M7_export import test_export


class ExportPageTests(unittest.TestCase):
    def setUp(self):
        self.fixture = test_export.ExportTests()
        self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)

    def open_export(self):
        ui = MagicMock()
        ui.sidebar.radio.return_value = "Export"
        modules = {name: MagicMock() for name in (
            "M5_backend.privacy", "M5_backend.ai", "M3_feedback_page.m3_feedback_app",
            "M4_review.m4_review_app", "M1_action_board.m1_action_board",
        )}
        modules["streamlit"] = ui
        env = {"PE6211_DB_PATH": str(Path(self.fixture.repo.path)), "PE6211_RETRO_ID": "R01"}
        with patch.dict(sys.modules, modules), patch.dict(os.environ, env):
            runpy.run_path(str(Path(__file__).resolve().parents[1] / "app.py"))
        return ui

    def test_no_download_before_decision(self):
        ui = self.open_export()
        ui.info.assert_called_once()
        ui.download_button.assert_not_called()

    def test_download_with_and_without_actions(self):
        self.fixture.decision(status="adopted")
        for count in (0, 1):
            if count:
                self.fixture.action()
            ui = self.open_export()
            ui.download_button.assert_called_once()
            _, payload, filename, mime = ui.download_button.call_args.args
            self.assertEqual((filename, mime), ("reviewed_round.json", "application/json"))
            data = json.loads(payload)
            self.assertEqual(data, self.fixture.export())
            self.assertEqual(len(data["actions"]), count)
            self.assertEqual(len(data["decisions"]), 1)
