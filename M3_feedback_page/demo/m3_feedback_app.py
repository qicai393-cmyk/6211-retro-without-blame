"""M3 feedback submission demo, using Streamlit's native form components."""

from datetime import datetime, timezone
from uuid import uuid4

import streamlit as st


def initialize_state():
    defaults = {
        "m3_event": "",
        "m3_impact": "",
        "m3_errors": {},
        "m3_result": "",
        "m3_demo_feedbacks": [],
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def save_demo_feedback(event, impact):
    """Append a record to this session's memory, without database access."""
    record = {
        "id": str(uuid4()),
        "what_happened": event,
        "impact": impact,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    st.session_state["m3_demo_feedbacks"] = [
        *st.session_state["m3_demo_feedbacks"], record
    ]


def submit_feedback():
    event = st.session_state["m3_event"].strip()
    impact = st.session_state["m3_impact"].strip()
    errors = {}
    st.session_state["m3_result"] = ""
    if not event:
        errors["event"] = "请填写“发生了什么”，不能只输入空格。"
    if not impact:
        errors["impact"] = "请填写“有什么影响”，不能只输入空格。"
    st.session_state["m3_errors"] = errors
    if errors:
        return

    try:
        save_demo_feedback(event, impact)
    except Exception:
        st.session_state["m3_result"] = "failed"
        return

    st.session_state["m3_result"] = "success"
    st.session_state["m3_event"] = ""
    st.session_state["m3_impact"] = ""


def render_feedback_page():
    initialize_state()
    st.title("提交回顾反馈")
    st.info("演示模式，尚未写入数据库")
    st.caption("描述具体发生的事情及其影响，方便团队回顾和讨论。")

    with st.form("m3_feedback_form", clear_on_submit=False):
        st.text_area("发生了什么", key="m3_event", height=150)
        if message := st.session_state["m3_errors"].get("event"):
            st.error(message)
        st.text_area("有什么影响", key="m3_impact", height=150)
        if message := st.session_state["m3_errors"].get("impact"):
            st.error(message)
        st.form_submit_button(
            "暂存演示反馈", type="primary", on_click=submit_feedback
        )

    result = st.session_state["m3_result"]
    if result == "success":
        st.success("已暂存演示反馈")
    elif result == "failed":
        st.error("暂存失败，已保留填写的文字，请重试。")
    st.caption(
        f"本次会话已暂存 {len(st.session_state['m3_demo_feedbacks'])} 条反馈。"
        "演示记录仅在当前会话中临时保留，服务重启或会话结束后可能清空。"
    )


if __name__ == "__main__":
    st.set_page_config(page_title="M3 回顾反馈演示", layout="centered")
    render_feedback_page()
