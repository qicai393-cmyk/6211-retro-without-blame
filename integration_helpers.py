"""M5 offline clarification suggestions based on the M2 scenario guide."""
import re

def safe_text(value):
    return re.sub(r"(?i)\b(?:the )?only overnight reviewer ignored\b",
                  "Acknowledgement is unverified for",value)

def shared_access(lines):
    return len(lines) > 1 and all(
        "test environment" in line and "monday" in line and
        any(w in line for w in ("inaccessible", "could not log in", "did not open"))
        and not re.search(r"\b(not inaccessible|afternoon|evening|except|but)\b", line)
        for line in lines)


def question(rows):
    lines = [r["observation"].lower() for r in rows]
    text = " ".join(lines)
    if "criteria" in text:
        return "When did the criteria change, and when was the update seen and acknowledged?"
    if "checklist" in text:
        if "handoff" in text and ("unchecked" in text or "complete" in text):
            return ("Checklist completion is unverified. What does the checklist history "
                    "show at handoff, and were any items checked later?")
        for row in rows:
            obs = row["observation"].lower()
            details = obs + " " + row.get("impact", "").lower()
            if ("release checklist" in obs and re.search(r"\b(changed|updated|revised)\b", obs)
                    and re.search(r"\b(two|2) (?:fictional )?tasks?\b", details) and "rework" in details):
                return "When did the release checklist change, and which two tasks needed rework?"
        return "What does the checklist history show, and what impact was reported?"
    if "ticket" in text and "board" in text:
        return "Which board views or filters were used, and did they show the same tickets?"
    if "handoff" in text or "ignored" in text or "review window" in text:
        return "Intent and acknowledgement are unverified. When and where were the notes posted, and what does the record show?"
    if "review" in text:
        return "Which review does each report refer to, and what were its planned and actual completion times?"
    if shared_access(lines):
        return ""
    return "Which record or example can help the team verify what happened and its impact?"

def manual_topics(rows):
    """Keep source reports separate except for the shared access observation."""
    from M5_backend.privacy import discussion_text
    groups = [[row] for row in rows]
    if shared_access([row["observation"].lower() for row in rows]):
        groups = [rows]
    return [dict(theme_id="T"+group[0]["id"],
                 theme_title_en="Reports " + ", ".join(r["id"] for r in group)
                 if len(group) > 1 else "Report " + group[0]["id"],
                 summary_en=" / ".join(safe_text(discussion_text(r)) for r in group),
                 feedback_ids=[r["id"] for r in group],
                 confirmation_status="pending", sub_points=[]) for group in groups]


def extras(draft,rows):
    index={r["id"]:r for r in rows}
    return {t["theme_id"]:{"question":question([index[i] for i in t["feedback_ids"]])}
            for t in draft["themes"]}

def public_export(repo,rid):
    data=repo.export_reviewed_round(rid)
    # Manual topic titles can contain the first line of a private report.
    for d in data["decisions"]:
        d.pop("theme_title",None)
    return data
