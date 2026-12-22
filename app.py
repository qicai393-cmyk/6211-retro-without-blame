import os
from pathlib import Path
from uuid import uuid4
import streamlit as st
from M5_backend.workflow import WorkflowRepository
from M4_review.m4_review_app import render_page
from M1_action_board.m1_action_board import render_action_board

st.set_page_config(page_title="Retro Without Blame", layout="wide")
repo = WorkflowRepository(Path(os.getenv("PE6211_DB_PATH", str(Path.home()/".pe6211-integration.db"))))
rid = os.getenv("PE6211_RETRO_ID", "R01")
st.sidebar.caption("Offline · Synthetic data only · " + rid)
page = st.sidebar.radio("Page", ["Feedback", "Discussion", "Actions"])
if page == "Feedback":
    st.title("Submit feedback")
    with st.form("feedback", clear_on_submit=True):
        obs = st.text_area("What happened?")
        impact = st.text_area("Impact")
        token = st.session_state.setdefault("request", str(uuid4()))
        if st.form_submit_button("Submit"):
            if obs.strip() and impact.strip():
                item = repo.save_feedback(rid, obs, impact, token)
                st.session_state.request = str(uuid4())
                st.success(item["id"])
            else:
                st.warning("Both fields are required.")
    rows = repo.list_feedback(rid)
    for row in rows:
        st.text(row["id"] + " · " + row["observation"] + " / " + row["impact"])
    if rows and not repo.get_review_context(rid):
        st.caption("Manual fallback · Each report starts as a separate topic.")
        if st.button("Prepare topics"):
            themes = [dict(theme_id="T"+x["id"], theme_title_en=x["observation"][:60],
                summary_en=x["observation"]+" / "+x["impact"], feedback_ids=[x["id"]],
                confirmation_status="pending", sub_points=[]) for x in rows]
            repo.save_grouping_draft(rid, rows, dict(themes=themes,warnings=[]))
            st.success("Open Discussion to review.")
elif page == "Discussion":
    render_page(repo, rid)
else:
    render_action_board(*repo.action_board_inputs(rid), retro_id=rid)
