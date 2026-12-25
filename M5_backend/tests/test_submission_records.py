import sqlite3
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from M5_backend.storage import Repository, SCHEMA


class SubmissionTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "test.db"

    def test_migration_preserves_unknown_time(self):
        with sqlite3.connect(self.path) as db:
            db.executescript(SCHEMA)
            db.execute("INSERT INTO retros VALUES ('old')")
            db.execute("INSERT INTO feedback VALUES ('old','FB01','key','a','b')")
        db.close()
        repo = Repository(self.path)
        repo.save_feedback("old", "a", "b", "key")
        repo.save_feedback("old", "c", "d", "next")
        old, new = Repository(self.path).list_submission_records("old")
        self.assertIsNone(old["submitted_time"])
        self.assertTrue(new["submitted_time"])
        self.assertEqual(new["feedback_id"], "FB02")

    def test_fields_and_isolation(self):
        repo = Repository(self.path)
        record = repo.save_feedback("A", "a", "b", "k")
        self.assertEqual(record, {"id":"FB01","observation":"a","impact":"b"})
        self.assertEqual(repo.list_feedback("A"), [record])
        self.assertEqual(repo.list_submission_records("B"), [])
        row, = repo.list_submission_records("A")
        stamp = datetime.fromisoformat(row.pop("submitted_time"))
        self.assertEqual(stamp.tzinfo, timezone.utc)
        self.assertEqual(row, {"feedback_id":"FB01","what_happened":"a","impact":"b"})

    def test_retry_keeps_first_time(self):
        repo = Repository(self.path)
        repo.save_feedback("A", "a", "b", "k")
        with repo.connection() as db:
            db.execute("UPDATE feedback SET submitted_time='2001-01-01T00:00:00Z'")
        repo.save_feedback("A", "a", "b", "k")
        row, = repo.list_submission_records("A")
        self.assertEqual(row["submitted_time"], "2001-01-01T00:00:00Z")
