"""SQLite persistence for synthetic retrospective feedback and review drafts."""
import json
import sqlite3
from pathlib import Path
from contextlib import contextmanager

SCHEMA = """
CREATE TABLE IF NOT EXISTS retros (
    retro_id TEXT PRIMARY KEY CHECK(length(trim(retro_id)) > 0)
);
CREATE TABLE IF NOT EXISTS feedback (
    retro_id TEXT NOT NULL REFERENCES retros(retro_id),
    id TEXT NOT NULL,
    request_id TEXT NOT NULL,
    observation TEXT NOT NULL CHECK(length(trim(observation)) > 0),
    impact TEXT NOT NULL CHECK(length(trim(impact)) > 0),
    PRIMARY KEY (retro_id,id),
    UNIQUE (retro_id,request_id)
);
CREATE TABLE IF NOT EXISTS grouping_drafts (
    retro_id TEXT PRIMARY KEY REFERENCES retros(retro_id),
    payload TEXT NOT NULL
);
"""


class Repository:
    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.connection() as conn:
            conn.executescript(SCHEMA)
            # Serialize startup migrations across simultaneous app sessions.
            conn.execute("BEGIN IMMEDIATE")
            columns = {r["name"] for r in conn.execute("PRAGMA table_info(feedback)")}
            if "submitted_time" not in columns:
                conn.execute("ALTER TABLE feedback ADD COLUMN submitted_time TEXT")

    @contextmanager
    def connection(self):
        conn = sqlite3.connect(self.path, timeout=5)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        try:
            with conn:
                yield conn
        finally:
            conn.close()

    @staticmethod
    def required(value, name):
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{name} must be non-empty text")
        return value.strip()

    def save_feedback(self, retro_id, observation, impact, request_id):
        retro_id, observation, impact, request_id = [
            self.required(value, name) for value, name in (
                (retro_id, "retro_id"), (observation, "observation"),
                (impact, "impact"), (request_id, "request_id")
            )
        ]
        with self.connection() as conn:
            conn.execute("BEGIN IMMEDIATE")
            conn.execute("INSERT OR IGNORE INTO retros VALUES (?)", (retro_id,))
            old = conn.execute(
                "SELECT id,observation,impact FROM feedback WHERE retro_id=? AND request_id=?",
                (retro_id, request_id)
            ).fetchone()
            if old:
                if (old["observation"], old["impact"]) != (observation, impact):
                    raise ValueError("request_id already used for different feedback")
                return dict(old)
            count = conn.execute("SELECT COUNT(*) FROM feedback WHERE retro_id=?", (retro_id,)).fetchone()[0]
            feedback_id = f"FB{count+1:02d}"
            conn.execute("INSERT INTO feedback (retro_id,id,request_id,observation,impact,submitted_time) "
                         "VALUES (?,?,?,?,?,strftime('%Y-%m-%dT%H:%M:%fZ','now'))",
                         (retro_id, feedback_id, request_id, observation, impact))
            # A new item invalidates a grouping draft based on older feedback.
            conn.execute("DELETE FROM grouping_drafts WHERE retro_id=?", (retro_id,))
            return {"id": feedback_id, "observation": observation, "impact": impact}

    def list_submission_records(self, retro_id):
        """Internal meeting fields. Legacy timestamps are unknown. Never send to AI."""
        retro_id = self.required(retro_id, "retro_id")
        with self.connection() as conn:
            return [dict(row) for row in conn.execute(
                "SELECT id AS feedback_id, observation AS what_happened, impact, "
                "submitted_time FROM feedback WHERE retro_id=? ORDER BY rowid",
                (retro_id,)
            )]

    def list_feedback(self, retro_id):
        retro_id = self.required(retro_id, "retro_id")
        with self.connection() as conn:
            return [dict(row) for row in conn.execute(
                "SELECT id,observation,impact FROM feedback WHERE retro_id=? ORDER BY rowid",
                (retro_id,)
            )]

    def save_grouping_draft(self, retro_id, expected_feedback, result):
        retro_id = self.required(retro_id, "retro_id")
        if any(theme.get("confirmation_status") != "pending" for theme in result["themes"]):
            raise ValueError("AI drafts must remain pending")
        with self.connection() as conn:
            conn.execute("BEGIN IMMEDIATE")
            actual = [dict(row) for row in conn.execute(
                "SELECT id,observation,impact FROM feedback WHERE retro_id=? ORDER BY rowid", (retro_id,))]
            if actual != expected_feedback or not actual:
                raise ValueError("Feedback changed; rerun grouping")
            conn.execute("INSERT INTO grouping_drafts VALUES (?,?) ON CONFLICT(retro_id) DO UPDATE SET payload=excluded.payload",
                         (retro_id, json.dumps(result, ensure_ascii=False)))

    def load_grouping_draft(self, retro_id):
        retro_id = self.required(retro_id, "retro_id")
        with self.connection() as conn:
            row = conn.execute("SELECT payload FROM grouping_drafts WHERE retro_id=?", (retro_id,)).fetchone()
            return json.loads(row["payload"]) if row else None
