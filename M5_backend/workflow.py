"""Draft Sprint 2 repository: human review, durable decisions, M1 actions.

No AI inference or authorization is performed here. Access control must be
provided by the future app; callers must be trusted local facilitators.
"""
import hashlib
import json
from datetime import date, datetime, timezone
from .storage import Repository

WORKFLOW_SCHEMA = """
CREATE TABLE IF NOT EXISTS theme_reviews (
    retro_id TEXT NOT NULL REFERENCES retros(retro_id),
    grouping_revision TEXT NOT NULL,
    theme_id TEXT NOT NULL,
    version INTEGER NOT NULL CHECK(version > 0),
    payload TEXT NOT NULL,
    PRIMARY KEY (retro_id, grouping_revision, theme_id)
);
CREATE TABLE IF NOT EXISTS team_decisions (
    retro_id TEXT NOT NULL REFERENCES retros(retro_id),
    decision_id TEXT NOT NULL,
    version INTEGER NOT NULL CHECK(version > 0),
    grouping_revision TEXT NOT NULL,
    theme_id TEXT NOT NULL,
    payload TEXT NOT NULL,
    PRIMARY KEY (retro_id, decision_id),
    FOREIGN KEY (retro_id, grouping_revision, theme_id)
        REFERENCES theme_reviews(retro_id, grouping_revision, theme_id)
);
CREATE TABLE IF NOT EXISTS action_cards (
    retro_id TEXT NOT NULL REFERENCES retros(retro_id),
    action_id TEXT NOT NULL,
    decision_id TEXT NOT NULL,
    version INTEGER NOT NULL CHECK(version > 0),
    payload TEXT NOT NULL,
    PRIMARY KEY (retro_id, action_id),
    FOREIGN KEY (retro_id, decision_id)
        REFERENCES team_decisions(retro_id, decision_id)
);
"""

REVIEW_STATES = {"pending", "confirmed", "rejected"}
DECISION_STATES = {"pending", "adopted", "trial", "deferred", "rejected"}
ACTION_STATES = {"todo", "in_progress", "done"}
ELIGIBLE = {"adopted", "trial"}

class ConflictError(RuntimeError):
    """Caller must reload and explicitly reconcile a stale edit."""

def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))

def grouping_revision(draft):
    return hashlib.sha256(canonical(draft).encode("utf-8")).hexdigest()

def decoded(row):
    return {**json.loads(row["payload"]), "version": row["version"]} if row else None

def expected(value):
    if type(value) is not int or value < 0:
        raise ValueError("expected_version must be a nonnegative integer")
    return value

def decide_version(old, payload, current_expected):
    """Exact retries are idempotent, conflicting stale changes fail."""
    current_expected = expected(current_expected)
    if old is None:
        if current_expected:
            raise ConflictError("Record no longer matches expected version")
        return 1
    old_version = old["version"]
    if {k: v for k, v in old.items() if k != "version"} == payload:
        return old_version
    if current_expected != old_version:
        raise ConflictError("Record changed; reload and reconcile")
    return old_version + 1

class WorkflowRepository(Repository):
    """Additive schema; the existing P0 tables remain unchanged."""
    def __init__(self, path):
        super().__init__(path)
        with self.connection() as conn:
            conn.executescript(WORKFLOW_SCHEMA)
            conn.execute("""CREATE TABLE IF NOT EXISTS review_notes(
                retro TEXT, revision TEXT, theme TEXT, notes TEXT NOT NULL,
                verified INTEGER NOT NULL, version INTEGER NOT NULL,
                PRIMARY KEY(retro,revision,theme))""")

    def review_notes(self, retro, revision, theme, *, notes=None, verified=False, version=0):
        key = (retro, revision, theme)
        with self.connection() as conn:
            conn.execute("BEGIN IMMEDIATE" if notes is not None else "BEGIN")
            row = conn.execute("SELECT payload FROM grouping_drafts WHERE retro_id=?", (retro,)).fetchone()
            draft = json.loads(row[0]) if row else None
            if not draft or grouping_revision(draft) != revision or not any(
                    t["theme_id"] == theme for t in draft["themes"]):
                raise ConflictError("Reload the current topic")
            old = conn.execute("SELECT notes,verified,version FROM review_notes WHERE retro=? AND revision=? AND theme=?",key).fetchone()
            current = (old[0],bool(old[1]),old[2]) if old else ("",False,0)
            if notes is None:
                return current
            notes = self.required(notes,"notes")
            if type(verified) is not bool or type(version) is not int:
                raise ValueError("Invalid verification or version")
            if current[:2] == (notes,verified):
                return current
            if current[2] != version:
                raise ConflictError("Notes changed in another session")
            new = (notes,verified,version+1)
            conn.execute("INSERT OR REPLACE INTO review_notes VALUES (?,?,?,?,?,?)",key+new)
            return new

    def get_review_context(self, retro_id):
        """Return an immutable fingerprint and source-linked current draft."""
        draft = self.load_grouping_draft(retro_id)
        return {"grouping_revision": grouping_revision(draft), "draft": draft} if draft else None

    def list_reviews(self, retro_id, revision):
        retro_id = self.required(retro_id, "retro_id")
        revision = self.required(revision, "grouping_revision")
        with self.connection() as conn:
            return [decoded(row) for row in conn.execute(
                "SELECT payload,version FROM theme_reviews WHERE retro_id=? AND grouping_revision=?"
                " ORDER BY theme_id", (retro_id, revision))]

    def save_review(self, retro_id, theme_id, review, expected_version=0):
        retro_id = self.required(retro_id, "retro_id")
        theme_id = self.required(theme_id, "theme_id")
        rev = self.required(review.get("grouping_revision"), "grouping_revision")
        status = review.get("review_status")
        if status not in REVIEW_STATES:
            raise ValueError("Invalid review status")
        with self.connection() as conn:
            conn.execute("BEGIN IMMEDIATE")
            if "notes_version" in review:
                current_notes = conn.execute(
                    "SELECT version FROM review_notes WHERE retro=? AND revision=? AND theme=?",
                    (retro_id, review["grouping_revision"], theme_id)).fetchone()
                if (current_notes[0] if current_notes else 0) != review["notes_version"]:
                    raise ConflictError("Evidence changed. Reload before saving.")
            row = conn.execute("SELECT payload FROM grouping_drafts WHERE retro_id=?", (retro_id,)).fetchone()
            draft = json.loads(row["payload"]) if row else None
            if not draft or grouping_revision(draft) != rev:
                raise ConflictError("Grouping changed; review the current draft")
            theme = next((v for v in draft["themes"] if v["theme_id"] == theme_id), None)
            if theme is None:
                raise ValueError("Theme not in current round draft")
            payload = {
                "retro_id": retro_id, "grouping_revision": rev, "theme_id": theme_id,
                "review_status": status,
                "theme_title": self.required(review.get("theme_title", theme["theme_title_en"]), "theme_title"),
                "summary": self.required(review.get("summary", theme["summary_en"]), "summary"),
                # Immutable source IDs, never accepted from the caller.
                "feedback_ids": list(theme["feedback_ids"]),
            }
            key = (retro_id, rev, theme_id)
            old = decoded(conn.execute("SELECT payload,version FROM theme_reviews"
                    " WHERE retro_id=? AND grouping_revision=? AND theme_id=?", key).fetchone())
            version = decide_version(old, payload, expected_version)
            if old and version == old["version"]:
                return old
            conn.execute("INSERT INTO theme_reviews VALUES (?,?,?,?,?) ON CONFLICT"
                         "(retro_id,grouping_revision,theme_id) DO UPDATE SET version=excluded.version,payload=excluded.payload",
                         (*key, version, canonical(payload)))
            return {**payload, "version": version}

    def save_decision(self, retro_id, decision, expected_version=0):
        retro_id = self.required(retro_id, "retro_id")
        did = self.required(decision.get("decision_id"), "decision_id")
        rev = self.required(decision.get("grouping_revision"), "grouping_revision")
        tid = self.required(decision.get("theme_id"), "theme_id")
        text = self.required(decision.get("decision_text"), "decision_text")
        status = decision.get("decision_status")
        rv = expected(decision.get("review_version"))
        if status not in DECISION_STATES:
            raise ValueError("Invalid decision status")
        if status != "pending" and decision.get("team_confirmed") is not True:
            raise ValueError("A final team decision requires explicit team confirmation")
        with self.connection() as conn:
            conn.execute("BEGIN IMMEDIATE")
            if "notes_version" in decision:
                current_notes = conn.execute(
                    "SELECT version FROM review_notes WHERE retro=? AND revision=? AND theme=?",
                    (retro_id, decision["grouping_revision"], decision['theme_id'])).fetchone()
                if (current_notes[0] if current_notes else 0) != decision["notes_version"]:
                    raise ConflictError("Evidence changed. Reload before saving.")
            old = decoded(conn.execute("SELECT version,payload FROM team_decisions WHERE retro_id=? AND decision_id=?",
                                        (retro_id,did)).fetchone())
            if old is None:
                draft_row = conn.execute("SELECT payload FROM grouping_drafts WHERE retro_id=?", (retro_id,)).fetchone()
                if not draft_row or grouping_revision(json.loads(draft_row["payload"])) != rev:
                    raise ConflictError("New decision requires current reviewed grouping")
            if old and (old["grouping_revision"],old["theme_id"]) != (rev,tid):
                raise ValueError("Cannot relink existing decision to another theme")
            review = decoded(conn.execute("SELECT version,payload FROM theme_reviews "
                "WHERE retro_id=? AND grouping_revision=? AND theme_id=?", (retro_id,rev,tid)).fetchone())
            if not review or review["version"] != rv:
                raise ConflictError("Review missing or changed")
            if status in ELIGIBLE and review["review_status"] != "confirmed":
                raise ValueError("Adopted/trial decisions require a confirmed human review")
            payload = {"retro_id":retro_id, "decision_id":did, "theme_id":tid,
                       "theme_title":review["theme_title"], "grouping_revision":rev,
                       "review_version":rv, "decision_status":status, "decision_text":text,
                       "team_confirmed": decision.get("team_confirmed") is True}
            version = decide_version(old,payload,expected_version)
            if old and version == old["version"]:
                return old
            conn.execute("INSERT INTO team_decisions VALUES (?,?,?,?,?,?) ON CONFLICT"
                         "(retro_id,decision_id) DO UPDATE SET version=excluded.version,payload=excluded.payload",
                         (retro_id,did,version,rev,tid,canonical(payload)))
            return {**payload,"version":version}

    @staticmethod
    def _eligible(conn, decision):
        if not decision or decision["decision_status"] not in ELIGIBLE or not decision["team_confirmed"]:
            return False
        review = decoded(conn.execute("SELECT payload,version FROM theme_reviews "
            "WHERE retro_id=? AND grouping_revision=? AND theme_id=?",
            (decision["retro_id"],decision["grouping_revision"],decision["theme_id"])).fetchone())
        return bool(review and review["version"] == decision["review_version"] and
                    review["review_status"] == "confirmed")

    def list_decisions(self, retro_id, *, eligible_only=False):
        retro_id = self.required(retro_id,"retro_id")
        with self.connection() as conn:
            rows = [decoded(row) for row in conn.execute(
                "SELECT payload,version FROM team_decisions WHERE retro_id=? ORDER BY decision_id",(retro_id,))]
            return [v for v in rows if self._eligible(conn,v)] if eligible_only else rows

    def load_actions(self, retro_id):
        retro_id=self.required(retro_id,"retro_id")
        with self.connection() as conn:
            return [decoded(row) for row in conn.execute(
                "SELECT payload,version FROM action_cards WHERE retro_id=? ORDER BY action_id",(retro_id,))]

    def upsert_action(self, retro_id, action):
        retro_id=self.required(retro_id,"retro_id")
        if action.get("retro_id",retro_id) != retro_id:
            raise ValueError("Action belongs to another round")
        fields = ("action_id","decision_id","task","owner","due_date","success_criteria")
        payload={k:self.required(action.get(k),k) for k in fields}
        due=payload["due_date"]
        if date.fromisoformat(due).isoformat() != due:
            raise ValueError("due_date must be YYYY-MM-DD")
        status=action.get("status")
        if status not in ACTION_STATES:
            raise ValueError("Invalid action status")
        evidence=action.get("evidence","")
        if not isinstance(evidence,str):
            raise ValueError("evidence must be text")
        if status == "done" and not evidence.strip():
            raise ValueError("Completed action requires evidence")
        payload.update(retro_id=retro_id,status=status,evidence=evidence.strip())
        aid,did=payload["action_id"],payload["decision_id"]
        with self.connection() as conn:
            conn.execute("BEGIN IMMEDIATE")
            old=decoded(conn.execute("SELECT payload,version FROM action_cards WHERE retro_id=? AND action_id=?",
                                     (retro_id,aid)).fetchone())
            if old and old["decision_id"] != did:
                raise ValueError("Cannot relink existing action")
            if old is None:
                decision=decoded(conn.execute("SELECT payload,version FROM team_decisions WHERE retro_id=? AND decision_id=?",
                                    (retro_id,did)).fetchone())
                if not self._eligible(conn,decision):
                    raise ValueError("New action requires an adopted/trial decision with confirmed review")
            same = old and all(old.get(k)==v for k,v in payload.items())
            ev=expected(action.get("version",0))
            if same:
                return old
            if old and ev != old["version"] or not old and ev != 0:
                raise ConflictError("Action changed; reload and reconcile")
            now=datetime.now(timezone.utc).isoformat()
            payload.update(created_at=old["created_at"] if old else now, updated_at=now)
            version=old["version"]+1 if old else 1
            conn.execute("INSERT INTO action_cards VALUES (?,?,?,?,?) ON CONFLICT(retro_id,action_id)"
                         " DO UPDATE SET version=excluded.version,payload=excluded.payload",
                         (retro_id,aid,did,version,canonical(payload)))
            return {**payload,"version":version}

    def action_board_inputs(self, retro_id):
        """M1's exact callback shape; already scoped to one trusted round."""
        retro_id=self.required(retro_id,"retro_id")
        return (self.list_decisions(retro_id,eligible_only=True),
                lambda: self.load_actions(retro_id),
                lambda action: self.upsert_action(retro_id,action))

    def export_reviewed_round(self,retro_id):
        """Draft M7 data contract; never exports feedback IDs/evidence/timestamps."""
        retro_id=self.required(retro_id,"retro_id")
        with self.connection() as conn:
            conn.execute("BEGIN")
            decisions=[decoded(row) for row in conn.execute(
                "SELECT payload,version FROM team_decisions WHERE retro_id=? ORDER BY decision_id",(retro_id,))]
            decisions=[d for d in decisions if self._eligible(conn,d)]
            ids={d["decision_id"] for d in decisions}
            actions=[decoded(row) for row in conn.execute(
                "SELECT payload,version FROM action_cards WHERE retro_id=? ORDER BY action_id",(retro_id,))]
            df=("decision_id","theme_id","theme_title","decision_status","decision_text")
            af=("action_id","decision_id","task","owner","due_date","status","success_criteria")
            return {"retro_id":retro_id,"decisions":[{k:d[k] for k in df} for d in decisions],
                    "actions":[{k:a[k] for k in af} for a in actions if a["decision_id"] in ids]}

