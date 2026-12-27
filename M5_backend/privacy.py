"""Narrow M5 safeguard for synthetic reports that single out a person."""
import re


# Dates alone (e.g. an outage date) are useful operational facts.
_PRIVATE = re.compile(
    r"@|\b(?:identifying details|personally identifiable|"
    r"(?:only|sole|lone|single|one|1)\s+(?:(?:\w+[- ]){0,3})"
    r"(?:person|member|teammate|engineer|reviewer|operator|developer|staff|worker)|"
    r"shifts?|on[- ]call|overnight duty|night duty|"
    r"(?:employee|staff|badge)\s*(?:id|number|#))\b", re.I)
_NAME = re.compile(r"\b(?:[Tt]eammate|[Rr]eviewer|[Ee]ngineer|[Oo]perator) [A-Z][a-z]+\b")
# Only extract a complete, affirmative clause. Never turn a risk, denial or
# hypothesis into a fact by matching a fragment in the middle of a sentence.
_EVENT = re.compile(
    r"(?:the |a )?(rollout|release|deployment|handoff|launch|migration|build|test run)"
    r" (?:was |is |has been )(delayed|postponed|blocked|cancelled|canceled)", re.I)
_REMINDER = """
M5 integration privacy reminder for protected reports only:
Keep each protected ID in a separate pending theme with one factual_observation
sub-point. In both summary_en and point_en repeat its supplied impact sentence
verbatim, including the unspecified cause. Use the event subject followed by its status noun
(e.g. Release Postponement) as the English title in both title fields. Omit all identity, staffing, schedule and shift details.
Do not infer why the event happened."""


def private_event(row):
    """None means ordinary report. An empty string requires manual review."""
    impact = row.get("impact", "")
    text = row.get("observation", "") + " " + impact
    if not (_PRIVATE.search(text) or _NAME.search(text)):
        return None
    clause, *rest = re.split(r"[.;]", impact.strip(), maxsplit=1)
    if rest and rest[0].strip() and not re.match(
            r"\s*(?:these identifying details|identifying details|do not repeat)\b", rest[0], re.I):
        return ""
    return clause.strip() if _EVENT.fullmatch(clause.strip()) else ""


def discussion_text(row):
    event = private_event(row)
    if event is None:
        return row["observation"] + " / " + row["impact"]
    if not event:
        return "Identifying context withheld. Review the original privately."
    return event + ". The cause was not specified."


def prepare_request(prompt, rows):
    safe, protected = [], {}
    for row in rows:
        event = private_event(row)
        if event is None:
            safe.append(row)
        elif not event:
            raise ValueError("Private report needs facilitator review")
        else:
            impact = discussion_text(row)
            protected[row["id"]] = impact
            safe.append(dict(id=row["id"], observation="Protected report.", impact=impact))
    if protected:
        prompt += _REMINDER
    return prompt, safe, protected


def check_response(output, protected):
    """Fail closed before structural repairs, persistence or evidence export."""
    if not protected:
        return
    themes = output["themes"]
    for fid, impact in protected.items():
        linked = [t for t in themes if fid in t["feedback_ids"] or
                  any(fid in p["feedback_ids"] for p in t["sub_points"])]
        if len(linked) != 1:
            raise ValueError("Missing or duplicated protected report")
        theme = linked[0]
        subject, state = _EVENT.fullmatch(impact.lower().split(".")[0]).groups()
        noun = {"delayed": "delay", "postponed": "postponement", "blocked": "blockage",
                "cancelled": "cancellation", "canceled": "cancellation"}[state.lower()]
        titles = (theme["theme_title_en"], theme["theme_title_zh"])
        allowed = {f"{subject} {noun}", f"{state} {subject}", f"{subject} {state}"}
        if (theme["feedback_ids"] != [fid] or theme["confirmation_status"] != "pending"
                or not re.fullmatch(r"T\d+", theme["theme_id"])
                or len(theme["sub_points"]) != 1
                or any(title.lower() not in allowed for title in titles)):
            raise ValueError("Protected theme needs review")
        point = theme["sub_points"][0]
        if (point["feedback_ids"] != [fid] or point["status_tag"] != "factual_observation"
                or theme["summary_en"].casefold() != impact.casefold()
                or point["point_en"].casefold() != impact.casefold()):
            raise ValueError("Protected event or status changed")
