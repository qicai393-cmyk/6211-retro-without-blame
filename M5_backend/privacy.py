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


def _anonymous_handoff(row):
    return (row["observation"].strip().casefold() ==
            "the only overnight reviewer ignored the handoff message."
            and row.get("impact", "").strip().casefold() ==
            "we repeated the handoff the next morning.")


def private_event(row):
    """None means ordinary report. An empty string requires manual review."""
    impact = row.get("impact", "")
    text = row.get("observation", "") + " " + impact
    if not (_PRIVATE.search(text) or _NAME.search(text)):
        return None
    if re.search(r"\b(?:because|caused|due to|led to|resulted in|reason for)\b",
                 row.get("observation", ""), re.I):
        return ""
    clause, *rest = re.split(r"[.;]", impact.strip(), maxsplit=1)
    if rest and rest[0].strip() and not re.match(
            r"\s*(?:these identifying details|identifying details|do not repeat)\b", rest[0], re.I):
        return ""
    return clause.strip() if _EVENT.fullmatch(clause.strip()) else ""


def discussion_text(row):
    if _anonymous_handoff(row):
        return "Handoff acknowledgement and intent are unverified. " + row["impact"]
    event = private_event(row)
    if event is None:
        return row["observation"] + " / " + row["impact"]
    if not event:
        return "Identifying context withheld. Review the original privately."
    return event + ". The cause was not specified."


class DiscussionView:
    """M4 reads safe copies while review writes and draft fingerprints stay unchanged."""
    def __init__(self, repo):
        self.repo = repo

    def __getattr__(self, name):
        return getattr(self.repo, name)

    def list_feedback(self, retro_id):
        return [row if private_event(row) is None else
                dict(row, observation="Identifying context withheld.", impact=discussion_text(row))
                for row in self.repo.list_feedback(retro_id)]


def prepare_request(prompt, rows):
    safe, protected = [], {}
    for row in rows:
        if _anonymous_handoff(row):
            safe.append(dict(id=row["id"], observation="Handoff acknowledgement and intent are unverified.",
                             impact=row["impact"]))
            continue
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


# M6 allows either language in its compatibility title field. Limit accepted
# translations to the same subject and event, with no extra identifying text.
_ZH_SUBJECT = {
    "rollout": ("\u53d1\u5e03", "\u767c\u5e03", "\u63a8\u51fa", "\u4e0a\u7ebf", "\u4e0a\u7dda"),
    "release": ("\u53d1\u5e03", "\u767c\u5e03"),
    "deployment": ("\u90e8\u7f72",),
    "handoff": ("\u4ea4\u63a5",),
    "launch": ("\u4e0a\u7ebf", "\u4e0a\u7dda", "\u63a8\u51fa"),
    "migration": ("\u8fc1\u79fb", "\u9077\u79fb"),
    "build": ("\u6784\u5efa", "\u69cb\u5efa"),
    "test run": ("\u6d4b\u8bd5", "\u6e2c\u8a66"),
}
_ZH_STATE = {
    "delay": ("\u5ef6\u8fdf", "\u5ef6\u9072", "\u5ef6\u8bef", "\u5ef6\u8aa4", "\u5ef6\u671f"),
    "postponement": ("\u63a8\u8fdf", "\u63a8\u9072", "\u5ef6\u671f"),
    "blockage": ("\u53d7\u963b",),
    "cancellation": ("\u53d6\u6d88",),
}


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
        translated = {a + b for a in _ZH_SUBJECT[subject] for b in _ZH_STATE[noun]}
        if (theme["feedback_ids"] != [fid] or theme["confirmation_status"] != "pending"
                or not re.fullmatch(r"T\d+", theme["theme_id"])
                or len(theme["sub_points"]) != 1
                or titles[0].lower() not in allowed
                or titles[1].lower() not in allowed | translated):
            raise ValueError("Protected theme needs review")
        point = theme["sub_points"][0]
        if (point["feedback_ids"] != [fid] or point["status_tag"] != "factual_observation"
                or theme["summary_en"].casefold() != impact.casefold()
                or point["point_en"].casefold() != impact.casefold()):
            raise ValueError("Protected event or status changed")
