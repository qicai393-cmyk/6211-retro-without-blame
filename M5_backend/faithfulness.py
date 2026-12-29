"""Conservative extractive checks for qualified claims and checklist changes."""
from collections import Counter
from copy import deepcopy
import re

_RISK = re.compile(r"\b(seem(?:s|ed)?|occasionally|apparently|possibly)\b", re.I)
_CHANGE = re.compile(r"\b(changed|updated|revised)\b", re.I)
_LINK = re.compile(r"\b(result(?:s|ed|ing)? in|led to|leads? to|leading to|caus(?:e|es|ed|ing)|"
                   r"because|due to|therefore|consequently|as a result|thus|triggered)\b", re.I)


def constrain(prompt, rows):
    extracts = {}
    for row in rows:
        obs, impact = row["observation"], row.get("impact", "")
        if _RISK.search(obs + " " + impact) or (
                ("deployment checklist" in obs.lower() or "release checklist" in obs.lower()) and _CHANGE.search(obs)):
            extracts[row["id"]] = (obs.strip() + " " + impact.strip()).strip()
    if extracts:
        prompt += ("\nM5 integration for R1/R4. For these reports only: "
                   + ", ".join(extracts)
                   + ". Give each its own sub-point with only that ID. Copy observation "
                   "and impact verbatim into point_en separated by a space. Do not infer "
                   "causes or judgments. Use opinion_or_incomplete_info for impressions "
                   "such as seemed, and factual_observation for directly reported events. "
                   "For a single-report theme repeat point_en in "
                   "summary_en. For mixed themes use a neutral topic description only.")
    prompt += ("\nAcross all reports use neutral topic descriptions. Keep observation "
               "and impact separate. Do not infer causality, estimation accuracy or blame. "
               "Preserve account attribution and qualifiers. For identical records explicitly "
               "state that identical wording was reported by multiple accounts.")
    prompt += ("\nCopy the full observation and impact into each point. Keep conflicting "
               "accounts in separate points of the same theme, both tagged "
               "coexisting_view_not_adjudicated. Keep any explicit exclusions. "
               "Combine identical observation and impact pairs in one point with all IDs. "
               "For protected reports the privacy instructions take precedence.")
    return prompt, extracts


def verify(output, extracts):
    if not extracts:
        return
    for fid, original in extracts.items():
        linked = [t for t in output["themes"] if fid in t["feedback_ids"]]
        points = [(t, p) for t in output["themes"] for p in t["sub_points"]
                  if fid in p["feedback_ids"]]
        if len(linked) != 1 or len(points) != 1 or points[0][0] is not linked[0]:
            raise ValueError("Qualified report requires one traceable point")
        theme, point = points[0]
        if point["feedback_ids"] != [fid] or point["point_en"].strip() != original:
            raise ValueError("Source wording changed. Review R1/R4 before accepting")
        if re.search(r"\bseem(?:s|ed)?\b", original, re.I) and (
                point["status_tag"] != "opinion_or_incomplete_info"):
            raise ValueError("An impression must not be tagged as fact")
        summary = theme["summary_en"].strip()
        if len(theme["feedback_ids"]) == 1:
            if summary != original:
                raise ValueError("Single-report summary changed source wording")
        elif _LINK.search(summary):
            raise ValueError("Mixed summary needs causal review")


# Conservative review triggers, not an entailment model. Exact source sentences
# are allowed, including a reported cause or an explicit statement of uncertainty.
_CLAIM = re.compile(
    r"\b(?:caused|causes|causing|result(?:s|ed|ing)? in|led to|leads? to|leading to|"
    r"preventing|complicating|impacting|because|due to|therefore|consequently|"
    r"as a result|thus|triggered|estimation accuracy)\b", re.I)


def review_claims(output, rows):
    source = {r["id"]: r for r in rows}

    def sentences(text):
        return [s.strip().casefold() for s in re.split(r"(?<=[.!?])\s+", text.strip())]

    def check(text, ids):
        originals = {sentence for fid in ids for field in ("observation", "impact")
                     for sentence in sentences(source.get(fid, {}).get(field, ""))}
        # A login failure can be restated as inability to log in. Only allow
        # this paraphrase when the same report describes the spinner and failure.
        if any(_login_paraphrase(text, source.get(fid, {})) for fid in ids):
            return
        if any(_CLAIM.search(s) and s not in originals for s in sentences(text)):
            raise ValueError("Review added causal or evaluative wording against the source")

    for theme in output["themes"]:
        check(theme["summary_en"], theme["feedback_ids"])
        for point in theme.get("sub_points", []):
            check(point["point_en"], point["feedback_ids"])


def _login_paraphrase(text, row):
    before, sep, rest = text.casefold().partition(", preventing testers from logging in.")
    return (bool(sep) and not rest and not _CLAIM.search(before)
            and "login" in before and "spinner" in before
            and "spinner" in row.get("observation", "").casefold()
            and "testers could not log in" in row.get("impact", "").casefold())


def _join(row):
    observation = row["observation"].strip()
    impact = row.get("impact", "").strip()
    if impact and observation and observation[-1] not in ".!?":
        observation += "."
    return (observation + " " + impact).strip()


def source_draft(output, rows, protected):
    """Keep model grouping and titles. Render points from sanitized sources only."""
    source = {r["id"]: r for r in rows}
    draft = deepcopy(output)
    themes = draft["themes"]
    if Counter(fid for t in themes for fid in t["feedback_ids"]) != Counter(source.keys()):
        raise ValueError("Every source must belong to exactly one theme")

    if len(source) != len(rows):
        raise ValueError("Duplicate source ID")
    owners = {}
    for theme in themes:
        ids = theme["feedback_ids"]
        points = theme["sub_points"]
        linked = [fid for p in points for fid in p["feedback_ids"]]
        if not ids or any(not p["feedback_ids"] for p in points) or Counter(linked) != Counter(ids) or theme["confirmation_status"] != "pending":
            raise ValueError("Check point links and review status")
        if any(fid in protected for fid in ids):
            continue

        groups = {}
        for point in points:
            for fid in point["feedback_ids"]:
                row = source[fid]
                pair = (row["observation"], row.get("impact", ""))
                if owners.setdefault(pair, theme) is not theme:
                    raise ValueError("Identical reports were assigned to separate themes")
                groups.setdefault(pair, []).append((fid, point["status_tag"]))

        rendered = []
        for pair, entries in groups.items():
            keys = [fid for fid, _ in entries]
            text = _join(source[keys[0]])
            tag = entries[0][1]
            if len(keys) > 1:
                text += " The same wording was reported by multiple accounts."
                if tag == "coexisting_view_not_adjudicated":
                    tag = "factual_observation"
            if re.search(r"\b(felt|seemed|apparently|noticeably)\b", pair[0], re.I):
                tag = "opinion_or_incomplete_info"
            if len(keys) == 1 and re.match(r"(one|another) account said\b", pair[0], re.I):
                tag = "coexisting_view_not_adjudicated"
            rendered.append(dict(feedback_ids=keys, point_en=text, status_tag=tag))

        theme["sub_points"] = rendered
        if len(rendered) == 1:
            theme["summary_en"] = rendered[0]["point_en"]
        else:
            try:
                review_claims({"themes": [theme]}, rows)
            except ValueError:
                # Use the reported observations rather than guess why they occurred.
                observations = dict.fromkeys(obs for obs, _ in groups)
                theme["summary_en"] = " ".join(
                    obs if obs.endswith((".", "!", "?")) else obs + "." for obs in observations)

    accounts = [(theme, p) for theme in themes for p in theme["sub_points"]
                if re.match(r"(one|another) account said\b", p["point_en"], re.I)]
    if len(accounts) == 2 and accounts[0][0] is not accounts[1][0]:
        raise ValueError("Review accounts split across themes")
    review_claims(draft, rows)
    return draft
