import os
from pathlib import Path
from M5_backend.ai import AIError, OpenAICompatible, group_feedback
from M3_feedback_page.m3_feedback_app import render_feedback_page
import streamlit as st
from M5_backend.workflow import WorkflowRepository
from M4_review.m4_review_app import render_page
from M1_action_board.m1_action_board import render_action_board

st.set_page_config(page_title="Retro Without Blame", layout="wide")
repo = WorkflowRepository(Path(os.getenv("PE6211_DB_PATH", str(Path.home()/".pe6211-integration.db"))))
rid = os.getenv("PE6211_RETRO_ID", "R01")
st.sidebar.caption("Synthetic data only · " + rid)
page = st.sidebar.radio("Page", ["Feedback", "Discussion", "Actions"])
if page == "Feedback":
    render_feedback_page(repo, rid)
elif page == "Discussion":
    rows = repo.list_feedback(rid)
    for row in rows:
        st.text(row["id"] + " · " + row["observation"] + " / " + row["impact"])
    if rows and not repo.get_review_context(rid):
        st.title("Group feedback · 整理反馈")
        if os.getenv("M5_GOOGLE_FREE_TIER_CONFIRMED") == "YES":
            confirmed = st.checkbox("I verified this round is synthetic and the key has free quota with billing disabled.")
            if st.button("Group once with Gemini", disabled=not confirmed) and confirmed:
                try:
                    group_feedback(repo, rid, OpenAICompatible.from_env(), synthetic_data_confirmed=True)
                except (AIError, ValueError):
                    st.error("Grouping failed. Feedback retained. Check quota or use manual grouping.")
                else:
                    st.rerun()
        st.caption("Manual fallback · Each report starts as a separate topic.")
        if st.button("Prepare topics"):
            themes = [dict(theme_id="T"+x["id"], theme_title_en=x["observation"][:60],
                summary_en=x["observation"]+" / "+x["impact"], feedback_ids=[x["id"]],
                confirmation_status="pending", sub_points=[]) for x in rows]
            repo.save_grouping_draft(rid, rows, dict(themes=themes,warnings=[]))
            st.rerun()
    elif rows:
        for warning in repo.get_review_context(rid)["draft"].get("warnings", []):
            st.warning(str(warning))
        render_page(repo, rid)
    else:
        st.info("Submit feedback first.")
else:
    render_action_board(*repo.action_board_inputs(rid), retro_id=rid)

