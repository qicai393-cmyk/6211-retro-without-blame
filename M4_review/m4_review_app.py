"""M4 • Streamlit standalone demo or embedded M5 discussion page."""

from base64 import b64encode
from html import escape
import os
from pathlib import Path
import sqlite3
import sys
from uuid import uuid4
import streamlit as st

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
if __package__:
    from .demo_store import Demo
else:
    from demo_store import Demo

STATUS = {
    "pending": "Pending review",
    "confirmed": "Confirmed",
    "rejected": "Rejected",
}
OUT = {"deferred": "Defer", "trial": "Trial", "adopted": "Adopt"}
S = st.session_state


def html(content, cls=""):
    st.html(f'<div class="m4 {cls}">{content}</div>')


def heading(en):
    html(f"{en}", "m4head")


def header(rid, demo):
    css = (ASSETS / "m4.css").read_text(encoding="utf8")
    st.html(
        "<style>"
        + css.replace(
            "FONTDATA", b64encode((ASSETS / "Inter.woff2").read_bytes()).decode()
        )
        + "</style>"
    )

    def illustration(name, width):
        data = b64encode((ASSETS / name).read_bytes()).decode()
        return f'<img alt="" width="{width}" src="data:image/svg+xml;base64,{data}">'

    logo = illustration("mark.svg", 39)
    team = illustration("team.svg", 220)
    mode = "Local demo" if demo else "M5 shared"
    html(
        f"""<div class="m4brand">{logo}Retro Without Blame</div>
    <div class="m4steps">1  Submit feedback     <b>2  Team discussion</b>     3  Action board</div>
    <small>{mode}  /  {escape(rid)}</small>""",
        "m4bar",
    )
    html(
        f"""<div><div class="m4tag">02  /  FACILITATOR WORKSPACE</div>
    <div class="m4title" role="heading" aria-level="1">Team Discussion</div></div>{team}""",
        "m4hero",
    )


def render_page(repo, retro_id, *, analyze=None, extras=None):
    """Pass a WorkflowRepository, a round ID and optional team-owned callbacks."""
    rid = retro_id
    demo = isinstance(repo, Demo)
    header(rid, demo)
    if S.get("m4_notice"):
        st.success(S.pop("m4_notice"))
    if S.get("m4_error"):
        st.error(S.pop("m4_error"))
    context = repo.get_review_context(rid)
    rows = {x["id"]: x for x in repo.list_feedback(rid)}
    if demo:
        with st.expander("Round analysis  /  4 reports → 2 themes"):
            st.write("FB01 + FB02 → Changes to acceptance criteria")
            st.write("FB03 + FB04 → A shared handover checklist")
            st.caption("Precomputed examples; no live AI calls.")
    elif analyze and st.button("Analyze feedback"):
        analyze(rid)
        st.rerun()
    if not context or not context["draft"].get("themes"):
        st.info("No analysis yet. Generate this round's themes first.")
        return
    revision = context["grouping_revision"]
    themes = {x["theme_id"]: x for x in context["draft"]["themes"]}
    tid = st.selectbox(
        "Discussion topic",
        list(themes),
        format_func=lambda i: i + "  " + themes[i]["theme_title_en"],
        key=f"m4_topic_{rid}_{revision}",
        label_visibility="collapsed",
    )
    t = themes[tid]
    extra = t if demo else (extras or {}).get(tid, {})
    prefix = f"m4:{demo}:{rid}:{revision}:{tid}:"

    def key(name):
        return prefix + name

    review = next(
        (x for x in repo.list_reviews(rid, revision) if x["theme_id"] == tid), {}
    )
    decisions = [
        x
        for x in repo.list_decisions(rid)
        if x["grouping_revision"] == revision and x["theme_id"] == tid
    ]
    # Keep versions from the editor's first read, never silently overwrite a newer save.
    version = review.get("version", 0)
    snapshot = (
        version,
        tuple(sorted((d["decision_id"], d["version"]) for d in decisions)),
    )

    def refresh():
        for n in list(S):
            if n.startswith(prefix):
                del S[n]
        st.rerun()

    if S.setdefault(key("snapshot"), snapshot) != snapshot:
        st.warning("Updated elsewhere. Reload before editing.")
        if st.button("Reload latest"):
            refresh()
        return
    if key("after_save") in S:
        S[key("select")] = S.pop(key("after_save"))
        S[key("team")] = False
    status = review.get("review_status", "pending")
    refs = t["feedback_ids"]
    missing = not refs or any(i not in rows for i in refs)
    with st.container(key="m4card"):
        html(
            f'<div><strong>{escape(t["theme_title_en"])}</strong></div><span class="m4pill">{STATUS[status]}</span>',
            "m4row m4topic",
        )
        heading("Theme Analysis")
        if missing:
            st.error("Source missing. Re-run the analysis.")
            return
        cols = st.columns(2)
        for j, i in enumerate(refs):
            r = rows[i]
            with cols[j % 2].container(
                key=["m4left", "m4right"][j] if j < 2 else f"m4ref{j}"
            ):
                html(
                    f'<strong>Perspective {j+1}</strong><span class="m4pill m4green">{escape(i)}</span>',
                    "m4row",
                )
                html(escape(r["observation"]))
        with st.expander("Compare originals"):
            for i in refs:
                st.text(
                    f'{i}  ·  {rows[i]["observation"]}\nImpact  ·  {rows[i]["impact"]}'
                )
        st.caption("AI draft")
        html(escape(t["summary_en"]))
        verification = st.empty()

    def notice(msg):
        S.pop(key("snapshot"), None)
        S["m4_notice"] = msg
        st.rerun()

    def uncheck():
        S[key("team")] = False

    def sample():
        S[key("details")] = extra["example"]
        S[key("enough")] = True
        uncheck()

    question = extra.get("question", "")
    # M2/M6 can provide a short, neutral verification point per theme.
    point = extra.get("verification_en") or t.get("verification_en")
    requires = bool(point or question) or (not demo and "question" not in extra)
    saved = review.get("summary", t["summary_en"])
    persistent = requires and hasattr(repo, "review_notes")
    if persistent:
        try:
            text, checked, ver = repo.review_notes(rid, revision, tid)
        except (RuntimeError, sqlite3.Error):
            st.error("Reload the discussion to read current notes.")
            return
        if S.setdefault(key("nv"), ver) != ver:
            st.warning("Notes updated elsewhere. Copy your draft before reloading.")
            st.text(S.get(key("details"), ""))
            if st.button("Reload saved notes"):
                for field in ("notes", "details", "enough", "nv", "team"):
                    S.pop(key(field), None)
                st.rerun()
            return
        if ver:
            S[key("notes")] = (text, checked)
    if key("notes") in S and key("details") not in S:
        S[key("details")], S[key("enough")] = S[key("notes")]
    with st.container(key="m4follow" if requires else "m4clear"):
        heading("AI Follow-up" if demo else "Suggested question · Offline rules")
        if requires:
            if not demo and question:
                choice = st.radio("Follow-up", ["Use suggestion", "Edit", "Reject"], horizontal=True, key=key("follow"))
                if choice == "Edit":
                    st.text_area("Edit question",question,key=key("edited_question"))
                elif choice == "Use suggestion":
                    st.write(question)
                else:
                    st.caption("Suggestion rejected. Verify the evidence independently.")
            else:
                html(escape(question or "Verify the original reports."))
            if demo:
                st.button("Use sample details", on_click=sample)
            details = st.text_area(
                "Supporting notes", key=key("details"), on_change=uncheck
            )
            enough = st.checkbox(
                "Information verified",
                key=key("enough"),
                on_change=uncheck,
            )
            if st.button(
                "Save supporting notes" if persistent else "Save details locally", disabled=not details.strip()
            ):
                if persistent:
                    try:
                        details, enough, S[key("nv")] = repo.review_notes(
                            rid, revision, tid, notes=details, verified=enough, version=ver)
                    except (ValueError, RuntimeError, sqlite3.Error):
                        st.error("Save failed. Copy your draft and reload.")
                        return
                S[key("notes")] = (details, enough)
                uncheck()
                st.success("Saved to shared database" if persistent else "Saved for this session")
            st.caption(
                "Shared notes excluded from export" if persistent else "Session only · Write the verified conclusion into the summary below."
            )
            ready = bool(
                enough and details.strip() and S.get(key("notes")) == (details.strip() if persistent else details, True)
            )
            if ready:
                st.success("Verified")
            else:
                st.caption("Needs clarification · You may save a pending review and complete verification later.")
        else:
            ready = True
            st.success("No follow-up needed · Information is sufficient")
    if not ready:
        line = point or ("Check the details raised in the follow-up below." if question else "Check the available evidence with the team.")
        with verification.container():
            html(
                '<div style="border-left:4px solid #d4a44b;border-radius:10px;background:#fcf7eb;padding:12px 18px">'
                '<b style="color:#76500e">Needs Verification</b><br>'
                + escape(str(line)) + '</div>'
            )
    else:
        verification.empty()
    with st.container(key="m4review"):
        heading("Facilitator Review")
        summary = st.text_area(
            "Review summary",
            saved,
            key=key("summary"),
            on_change=uncheck,
            height=110,
        ).strip()
        a, b, c = st.columns([1.3, 1.3, 1])
        for col, label, action in [
            (a, "Confirm", "confirmed"),
            (b, "Save pending", "pending"),
            (c, "Reject", "rejected"),
        ]:
            if col.button(
                label,
                width="stretch",
                type="primary" if action == "confirmed" else "secondary",
                disabled=not summary or (action == "confirmed" and not ready),
            ):
                repo.save_review(
                    rid,
                    tid,
                    dict(
                        grouping_revision=revision,
                        review_status=action,
                        **({"notes_version": S[key("nv")]} if persistent else {}),
                        summary=summary,
                    ),
                    expected_version=version,
                )
                uncheck()
                notice("Review saved · " + STATUS[action])
    with st.container(key="m4decision"):
        options = extra.get("options", [])
        if options:
            heading("Suggested Options")

            def choose():
                S[key("text")] = S[key("plan")]
                uncheck()

            st.radio(
                "Starting point · Selecting an option replaces the decision draft below",
                options,
                index=None,
                key=key("plan"),
                on_change=choose,
            )
        heading("Team Decision")
        if decisions:
            st.caption("Saved decisions")
            for d in decisions:
                st.text(
                    d["decision_id"]
                    + " · "
                    + d["decision_status"]
                    + " · "
                    + d["decision_text"]
                )
        ids = [""] + [d["decision_id"] for d in decisions]
        if S.get(key("select")) not in ids:
            S[key("select")] = ids[-1]
        selected = st.selectbox(
            "Decision record",
            ids,
            index=None,
            format_func=lambda x: x or "New decision",
            key=key("select"),
            on_change=lambda: reset_fields(),
        )
        old = next((x for x in decisions if x["decision_id"] == selected), {})

        def reset_fields():
            for k in ["text", "out", "plan", "team"]:
                S.pop(key(k), None)

        text = st.text_area(
            "Decision or reason to defer",
            old.get("decision_text", ""),
            key=key("text"),
            on_change=uncheck,
        ).strip()
        status_options = list(OUT)
        outcome = st.selectbox(
            "Outcome",
            status_options,
            format_func=OUT.get,
            index=(
                status_options.index(old["decision_status"])
                if old.get("decision_status") in OUT
                else 0
            ),
            key=key("out"),
            on_change=uncheck,
        )
        team = st.checkbox(
            "The team confirmed this decision", key=key("team")
        )
        reason = ""
        if not version or summary != saved:
            reason = "Save your review first"
        elif outcome != "deferred" and (status != "confirmed" or not ready):
            reason = "Verify details and confirm the review before adopting or trialling"
        elif not text or not team:
            reason = "Enter a decision and confirm it with the team"
        if reason:
            st.caption(reason)

        def record():
            if (
                not S.get(key("team"))
                or S.get(key("out")) != outcome
                or S.get(key("text"), "").strip() != text
                or S.get(key("summary"), "").strip() != summary
            ):
                return
            if reason:
                return
            payload = dict(
                decision_id=selected or "D-" + uuid4().hex[:12],
                theme_id=tid,
                grouping_revision=revision,
                review_version=version,
                decision_status=outcome,
                decision_text=text,
                team_confirmed=team,
                **({"notes_version": S[key("nv")]} if persistent else {}),
            )
            try:
                repo.save_decision(rid, payload, expected_version=old.get("version", 0))
            except (ValueError, RuntimeError, sqlite3.Error) as error:
                S["m4_error"] = str(error)
                return
            S.pop(key("snapshot"), None)
            S["m4_notice"] = "Decision saved · " + OUT[outcome]
            S[key("after_save")] = payload["decision_id"]

        st.button(
            "Record decision",
            type="primary",
            disabled=bool(reason),
            on_click=record,
        )
        eligible = [
            d
            for d in repo.list_decisions(rid, eligible_only=True)
            if d["theme_id"] == tid and d["grouping_revision"] == revision
        ]
        st.caption(
            f"Action board eligible: {len(eligible)}  /  Deferred items stay in discussion"
        )
    st.caption(
        "Local demo · Synthetic data only; do not enter personal information."
        if demo
        else "Shared M5 repository"
    )


def main():
    st.set_page_config(
        page_title="Team Discussion · Retro Without Blame", layout="wide"
    )
    live = os.getenv("M4_MODE", "demo")
    try:
        if live == "m5":
            path = Path(os.environ["M5_DB_PATH"])
            if not path.is_file() or not path.is_absolute():
                raise ValueError("Provide an existing absolute database path.")
            rid = os.environ["RETRO_ID"]
            sys.path.insert(0, str(ROOT.parent))
            from M5_backend.workflow import WorkflowRepository

            repo = WorkflowRepository(path)
        elif live == "demo":
            rid = "R01"
            repo = Demo(
                os.getenv("M4_DEMO_DB", Path.home() / ".retro_m4" / "demo.sqlite3")
            )
        else:
            raise ValueError("Unknown M4_MODE")
        render_page(repo, rid)
    except (
        RuntimeError,
        ValueError,
        ImportError,
        KeyError,
        sqlite3.Error,
        OSError,
    ) as err:
        st.error(
            f"{type(err).__name__} · Could not complete this operation. Check the database, round and version, then refresh and retry."
        )
        st.text(str(err))


if __name__ == "__main__":
    main()
