"""M5 offline clarification suggestions based on the M2 scenario guide."""
import re

def safe_text(value):
    return re.sub(r"(?i)\b(?:the )?only overnight reviewer ignored\b",
                  "Acknowledgement is unverified for",value)

def question(rows):
    lines = [r["observation"].lower() for r in rows]
    text = " ".join(lines)
    if "criteria" in text:
        return "When did the criteria change, and when was the update seen and acknowledged?"
    if "checklist" in text:
        return "What does the checklist history show at handoff and which items changed afterward?"
    if "ticket" in text and "board" in text:
        return "Which board views or filters were used, and did they show the same tickets?"
    if "handoff" in text or "ignored" in text:
        return "Acknowledgement is unverified. When and where were the notes posted, and what does the record show?"
    if "review" in text:
        return "Which review does each report refer to, and what were its planned and actual completion times?"
    if len(rows)>1 and all("test environment" in l and "monday" in l and
            any(w in l for w in ("inaccessible","could not log in","did not open")) for l in lines):
        return ""
    return "Which record or example can help the team verify what happened and its impact?"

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
