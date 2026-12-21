"""Small local repository for exercising the M5 call signatures offline."""

import json
import sqlite3
from contextlib import closing
from pathlib import Path

if __package__:
    from .mock_data import FEEDBACK, THEMES
else:
    from mock_data import FEEDBACK, THEMES


class ConflictError(RuntimeError):
    pass


class Demo:
    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with closing(sqlite3.connect(self.path)) as c:
            c.execute(
                "CREATE TABLE IF NOT EXISTS demo (rid TEXT, kind TEXT, k TEXT, data TEXT, PRIMARY KEY(rid,kind,k))"
            )

    def get_review_context(self, rid):
        return dict(grouping_revision="demo-v1", draft={"themes": THEMES})

    def list_feedback(self, rid):
        return FEEDBACK

    def rows(self, rid, kind):
        with closing(sqlite3.connect(self.path)) as c:
            return [
                json.loads(r[0])
                for r in c.execute(
                    "SELECT data FROM demo WHERE rid=? AND kind=?", (rid, kind)
                )
            ]

    def list_reviews(self, rid, revision):
        return [
            r for r in self.rows(rid, "review") if r["grouping_revision"] == revision
        ]

    def list_decisions(self, rid, *, eligible_only=False):
        rows = self.rows(rid, "decision")
        if not eligible_only:
            return rows
        return [
            d
            for d in rows
            if d["team_confirmed"]
            and d["decision_status"] in ("trial", "adopted")
            and any(
                r["theme_id"] == d["theme_id"]
                and r["version"] == d["review_version"]
                and r["review_status"] == "confirmed"
                for r in self.list_reviews(rid, d["grouping_revision"])
            )
        ]

    def save_review(self, rid, tid, review, expected_version=0):
        t = next(t for t in THEMES if t["theme_id"] == tid)
        if (
            review["review_status"] not in ("pending", "confirmed", "rejected")
            or not review["summary"].strip()
        ):
            raise ValueError("Invalid review")
        return self.write(
            rid,
            "review",
            tid,
            dict(review, theme_id=tid, feedback_ids=t["feedback_ids"]),
            expected_version,
        )

    def save_decision(self, rid, decision, expected_version=0):
        return self.write(
            rid, "decision", decision["decision_id"], decision, expected_version
        )

    def write(self, rid, kind, key, data, version):
        if (
            data["grouping_revision"]
            != self.get_review_context(rid)["grouping_revision"]
        ):
            raise ConflictError("Changed draft")
        with closing(sqlite3.connect(self.path)) as c, c:
            c.execute("BEGIN IMMEDIATE")

            def find(k, i):
                row = c.execute(
                    "SELECT data FROM demo WHERE rid=? AND kind=? AND k=?", (rid, k, i)
                ).fetchone()
                return json.loads(row[0]) if row else {}

            if kind == "decision":
                review = find("review", data["theme_id"])
                if not review or review["version"] != data["review_version"]:
                    raise ConflictError("Changed review")
                if not data["team_confirmed"] or not data["decision_text"].strip():
                    raise ValueError("Team confirmation and text required")
                if data["decision_status"] not in ("trial", "adopted", "deferred"):
                    raise ValueError("Unknown outcome")
                if (
                    data["decision_status"] != "deferred"
                    and review["review_status"] != "confirmed"
                ):
                    raise ValueError("Confirm review first")
            old = find(kind, key)
            current = old.get("version", 0)
            if old == dict(data, version=current):
                return old
            if version != current:
                raise ConflictError("Another editor saved changes")
            result = dict(data, version=current + 1)
            c.execute(
                "INSERT OR REPLACE INTO demo VALUES (?,?,?,?)",
                (rid, kind, key, json.dumps(result)),
            )
            return result
