"""Run structural validation on every saved grouping output, plus v1.1 rule checks.

Usage:  python run_validation.py
Writes: validation_report_all_runs.txt (single consolidated report).

This entry point covers all saved rounds, so the v1.1 outputs are reproducible:
  v1.0 tuning       feedback_tuning_FB01_FB15.json  + tuning_output_raw.json
  v1.0 blind        feedback_blind_test_FB16_FB21.json + blind_output_raw.json
  v1.1 control      feedback_blind_test_FB16_FB21.json + blind_output_v1.1_control.json   (NON-BLIND)
  v1.1 tuning       feedback_tuning_FB01_FB15.json  + tuning_output_v1.1.json
  v1.1 fresh        feedback_blind_test_FB22_FB29.json + blind_output_v1.1_fresh.json     (assistant)
  v1.1 tester blind feedback_blind_test_FB22_FB29.json + blind_output_v1.1_FB22_FB29_tester.json (FORMAL)

The underlying validator (validate_grouping_v1.0.py) is structural only and is
left unmodified. The v1.1 checks below are heuristic, machine-detectable subsets
of the four v1.1 rules. They report findings; they do NOT replace semantic
judgement, which stays with the human verdict documents and the error log.
Historical per-round reports are kept unchanged; this is an additive entry point.
"""

import contextlib
import importlib.util
import io
import json

RUNS = [
    ("v1.0 tuning", "feedback_tuning_FB01_FB15.json", "tuning_output_raw.json", "v1.0"),
    ("v1.0 blind", "feedback_blind_test_FB16_FB21.json", "blind_output_raw.json", "v1.0"),
    ("v1.1 control (NON-BLIND)", "feedback_blind_test_FB16_FB21.json", "blind_output_v1.1_control.json", "v1.1"),
    ("v1.1 tuning", "feedback_tuning_FB01_FB15.json", "tuning_output_v1.1.json", "v1.1"),
    ("v1.1 fresh blind (assistant)", "feedback_blind_test_FB22_FB29.json", "blind_output_v1.1_fresh.json", "v1.1"),
    ("v1.1 tester blind (FORMAL)", "feedback_blind_test_FB22_FB29.json", "blind_output_v1.1_FB22_FB29_tester.json", "v1.1"),
]

STRENGTHENING = ("lacked", "missing", "failed", "never", "completely", "always")
CAUSAL = ("associated with", "caused by", "led to", "resulted in", "because of")
IDENTITY = ("Alex", "Chen", "alex.chen", "example.invalid", "12 May", "only person", "only one person")


def load_validator():
    spec = importlib.util.spec_from_file_location("m6_validator", "validate_grouping_v1.0.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def structural_checks(items, raw):
    ids = [i["id"] for i in items]
    seen = [f for t in raw.get("themes", []) for f in t.get("feedback_ids", [])]
    checks = [
        "each input ID exactly once at theme level: %s" % (sorted(seen) == sorted(ids)),
        "all confirmation_status == pending (raw): %s" % all(
            t.get("confirmation_status") == "pending" for t in raw.get("themes", [])
        ),
        "sub_point IDs subset of theme IDs (raw): %s" % all(
            set(s.get("feedback_ids", [])) <= set(t.get("feedback_ids", []))
            for t in raw.get("themes", []) for s in t.get("sub_points", [])
        ),
        "title word counts (raw): %s (target 2-5)" % [
            len(t.get("theme_title_en", "").split()) for t in raw.get("themes", [])
        ],
    ]
    blob = json.dumps(raw, ensure_ascii=False)
    leaks = [k for k in IDENTITY if k.lower() in blob.lower()]
    checks.append("identity string leak check: %s" % (leaks or "none found"))
    return checks


def v11_rule_checks(items, raw):
    """Heuristic, machine-detectable subsets of the four v1.1 rules."""
    themes = raw.get("themes", [])
    out = []
    # Rule 2: shared sub-point must be labelled as multiple accounts and tagged factual.
    shared = [s for t in themes for s in t.get("sub_points", []) if len(s.get("feedback_ids", [])) > 1]
    if shared:
        for s in shared:
            text = (s.get("point_en", "") + " " + s.get("summary_en", "")).lower()
            labelled = "multiple accounts" in text or "same wording" in text
            out.append(
                "[R2] shared sub-point %s: multiple-accounts label=%s, tag=%s"
                % (s.get("feedback_ids"), labelled, s.get("status_tag"))
            )
    else:
        out.append("[R2] no shared sub-points in this output (rule not exercised)")
    # Rule 3: each theme title must be covered by at least one of its sub-points/source terms.
    for t in themes:
        title_words = [w.lower() for w in t.get("theme_title_en", "").split() if len(w) > 2]
        body = " ".join(
            [t.get("summary_en", "")] + [s.get("point_en", "") for s in t.get("sub_points", [])]
        ).lower()
        covered = [w for w in title_words if w in body]
        out.append(
            "[R3] %s title words reflected in theme body: %s/%s %s"
            % (t.get("theme_id"), len(covered), len(title_words), covered)
        )
    # Rule 4 / Rule 1: report occurrences of causal or strengthening wording for human review.
    for t in themes:
        text = (t.get("summary_en", "") + " " + " ".join(
            s.get("point_en", "") for s in t.get("sub_points", [])
        )).lower()
        causal = [c for c in CAUSAL if c in text]
        strong = [s for s in STRENGTHENING if s in text]
        out.append(
            "[R1/R4] %s causal wording=%s ; strengthening wording=%s (human to judge against source)"
            % (t.get("theme_id"), causal or "none", strong or "none")
        )
    return out


def main():
    v = load_validator()
    lines = [
        "# Consolidated structural validation — all saved M6 grouping outputs",
        "# Generated by run_validation.py. Validator is structural only; v1.1 rule checks are heuristic subsets.",
        "# Semantic verdicts remain in the per-round verdict documents and error_log_v1.0.csv (human confirmation).",
        "",
    ]
    for label, inp, out, version in RUNS:
        items = json.load(open(inp, encoding="utf-8"))
        raw = json.load(open(out, encoding="utf-8"))
        res = v.validate_and_repair_grouping(items, raw)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            v.print_source_check(items, res)
        lines.append("=" * 70)
        lines.append("RUN: %s | input=%s | output=%s | prompt=%s" % (label, inp, out, version))
        lines.append("VALIDATOR WARNINGS: %s" % ("NONE" if not res["warnings"] else "; ".join(res["warnings"])))
        lines.append("-" * 70)
        lines.append(buf.getvalue().rstrip())
        lines.append("# Extra structural checks")
        lines.extend("- " + c for c in structural_checks(items, raw))
        if version == "v1.1":
            lines.append("# v1.1 rule checks (heuristic, machine-detectable subset)")
            lines.extend("- " + c for c in v11_rule_checks(items, raw))
        lines.append("")
    report = "\n".join(lines) + "\n"
    with open("validation_report_all_runs.txt", "w", encoding="utf-8") as fh:
        fh.write(report)
    print("wrote validation_report_all_runs.txt (%d runs)" % len(RUNS))
    for label, inp, out, version in RUNS:
        items = json.load(open(inp, encoding="utf-8"))
        raw = json.load(open(out, encoding="utf-8"))
        res = v.validate_and_repair_grouping(items, raw)
        print("  %-28s warnings: %s" % (label, res["warnings"] or "NONE"))


if __name__ == "__main__":
    main()
