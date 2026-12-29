"""Conservative extractive checks for qualified claims and checklist changes."""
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
        if any(_CLAIM.search(s) and s not in originals for s in sentences(text)):
            raise ValueError("Review added causal or evaluative wording against the source")

    for theme in output["themes"]:
        check(theme["summary_en"], theme["feedback_ids"])
        for point in theme.get("sub_points", []):
            check(point["point_en"], point["feedback_ids"])
