import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, main
from unittest.mock import patch
from streamlit.testing.v1 import AppTest
from demo_store import Demo, ConflictError


class Tests(TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        db = Path(temp.name) / "test.db"
        env = patch.dict(os.environ, M4_MODE="demo", M4_DEMO_DB=str(db))
        env.start()
        self.addCleanup(env.stop)
        self.repo = Demo(db)
        self.app = AppTest.from_file(
            str(Path(__file__).with_name("m4_review_app.py")), default_timeout=10
        ).run()
        self.check()

    def check(self):
        assert not self.app.exception and not self.app.error, (
            self.app.exception,
            self.app.error,
        )

    def click(self, label):
        b = next(x for x in self.app.button if x.label.startswith(label))
        assert not b.disabled, label
        b.click().run()
        self.check()

    def test_trial(self):
        a = self.app
        self.assertTrue(a.button[2].disabled)
        self.click("Use sample")
        self.click("Save details")
        a.text_area[1].input("Updated Monday, seen Tuesday.").run()
        self.click("Confirm")
        a.radio[0].set_value(a.radio[0].options[1]).run()
        a.selectbox[-1].select("trial").run()
        self.assertTrue(a.button[-1].disabled)
        a.checkbox[-1].check().run()
        self.click("Record")
        self.assertEqual(
            self.repo.list_decisions("R01", eligible_only=True)[0]["decision_status"],
            "trial",
        )
        self.click("Reject")
        self.assertFalse(self.repo.list_decisions("R01", eligible_only=True))

    def test_defer(self):
        a = self.app
        self.click("Save pending")
        a.text_area[-1].input("Wait for details").run()
        a.checkbox[-1].check().run()
        self.click("Record")
        self.assertEqual(
            self.repo.list_decisions("R01")[0]["decision_status"], "deferred"
        )
        self.assertFalse(self.repo.list_decisions("R01", eligible_only=True))

    def test_clear(self):
        a = self.app
        a.selectbox[0].select("T02").run()
        self.click("Confirm")
        a.text_area[-1].input("Use checklist").run()
        a.selectbox[-1].select("adopted").run()
        a.checkbox[-1].check().run()
        self.click("Record")
        self.assertEqual(
            self.repo.list_decisions("R01", eligible_only=True)[0]["theme_id"], "T02"
        )

    def test_reopen(self):
        a = self.app
        self.click("Save pending")
        a.text_area[-1].input("Clarify timing").run()
        a.checkbox[-1].check().run()
        self.click("Record")
        a.text_area[-1].input("Review next Friday").run()
        self.assertFalse(a.checkbox[-1].value)
        a.checkbox[-1].check().run()
        self.click("Record")
        rows = self.repo.list_decisions("R01")
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["version"], 2)
        self.assertEqual(rows[0]["decision_text"], "Review next Friday")

    def test_insufficient(self):
        a = self.app
        a.text_area[0].input("Time unknown").run()
        self.click("Save details")
        self.assertTrue(a.button[2].disabled)
        self.click("Reject")
        a.selectbox[-1].select("trial").run()
        a.text_area[-1].input("Try this").run()
        a.checkbox[-1].check().run()
        self.assertTrue(a.button[-1].disabled)

    def test_version(self):
        review = dict(
            review_status="pending", summary="Earlier", grouping_revision="demo-v1"
        )
        save = self.repo.save_review
        self.assertEqual(save("R01", "T01", review), save("R01", "T01", review))
        with self.assertRaises(ConflictError):
            save("R01", "T01", dict(review, summary="Different"))
        with self.assertRaises(ConflictError):
            save("R01", "T01", dict(review, grouping_revision="old"))
        self.assertFalse(self.repo.list_reviews("R02", "demo-v1"))
        self.app.run()
        self.assertTrue(self.app.warning)


if __name__ == "__main__":
    main()
