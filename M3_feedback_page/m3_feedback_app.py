"""M3 提交页：反馈仅暂存在当前 Streamlit 会话中，不连接数据库。"""

import base64
from pathlib import Path

import streamlit as st


ASSETS_DIR = Path(__file__).resolve().parent / "assets"


def svg_image(filename, alt=""):
    """以图片方式展示本地 SVG，保留圆润细线和缩放清晰度。"""
    encoded = base64.b64encode((ASSETS_DIR / filename).read_bytes()).decode("ascii")
    return f'<img src="data:image/svg+xml;base64,{encoded}" alt="{alt}">'


def render_page_header():
    """静态装饰与插图，不接收或输出用户填写的反馈。"""
    font = base64.b64encode(
        (ASSETS_DIR / "fonts" / "InterVariable.woff2").read_bytes()
    ).decode("ascii")
    st.html(
        "<style>@font-face {font-family: 'Inter'; "
        f"src: url(data:font/woff2;base64,{font}) format('woff2'); "
        "font-style: normal; font-weight: 100 900; font-display: swap;}</style>"
    )
    st.html(ASSETS_DIR / "m3_styles.css")
    illustration = svg_image(
        "team_discussion.svg",
        "Three teammates sharing ideas around a table / 三位团队成员围桌讨论",
    )
    brand_mark = svg_image("conversation_mark.svg")
    st.html(
        '<div class="m3-brand">'
        f'{brand_mark}<span>Retro Without Blame</span></div>'
        '<header class="m3-hero">'
        '<div class="m3-hero-copy">'
        '<p class="m3-eyebrow">TOGETHER, WE GROW</p>'
        '<h1 lang="en">Submit Retrospective Feedback</h1>'
        '<p class="m3-title-secondary" lang="zh-CN">提交回顾反馈</p>'
        '<p class="m3-intro" lang="en">Describe a specific event and its impact '
        'to help the team improve together.</p>'
        '<p class="m3-intro-secondary" lang="zh-CN">'
        '描述具体事件及其影响，方便团队一起改进。</p></div>'
        f'<div class="m3-illustration">{illustration}</div>'
        '</header>'
    )


def render_field_heading(number, english, chinese):
    """为两个原生输入框添加轻量的步骤标记。"""
    st.html(
        '<div class="m3-field-heading">'
        f'<span class="m3-step" aria-hidden="true">{number}</span>'
        f'<div><p class="m3-field-title" lang="en">{english}</p>'
        f'<p class="m3-field-secondary" lang="zh-CN">{chinese}</p></div>'
        '<span class="m3-required"><span lang="en">Required</span>'
        '<span class="m3-required-secondary" lang="zh-CN">必填</span></span></div>'
    )


def initialize_state():
    """为当前浏览器会话准备输入内容、提示和临时反馈。"""
    defaults = {
        "what_happened": "",
        "impact": "",
        "field_errors": {},
        "submission_status": "",
        "demo_feedbacks": [],
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def save_demo_feedback(what_happened, impact):
    """只更新当前会话的内存列表，不写文件或数据库。"""
    feedback = {"what_happened": what_happened, "impact": impact}
    st.session_state["demo_feedbacks"] = [
        *st.session_state["demo_feedbacks"],
        feedback,
    ]


def submit_feedback():
    """提交按钮的回调：先检查，再暂存，成功后才清空输入框。"""
    what_happened = st.session_state["what_happened"].strip()
    impact = st.session_state["impact"].strip()
    errors = {}
    st.session_state["submission_status"] = ""

    if not what_happened:
        errors["what_happened"] = (
            "**Please describe what happened.**  \n请填写发生了什么。"
        )
    if not impact:
        errors["impact"] = "**Please describe the impact.**  \n请填写有什么影响。"

    st.session_state["field_errors"] = errors
    if errors:
        return

    try:
        save_demo_feedback(what_happened, impact)
    except Exception:
        # 暂存失败时保留两个输入框的原文，供用户重试。
        st.session_state["submission_status"] = "failed"
        return

    st.session_state["submission_status"] = "success"
    # 在按钮回调里清空，避免在输入框绘制后修改它的值。
    st.session_state["what_happened"] = ""
    st.session_state["impact"] = ""


def main():
    st.set_page_config(
        page_title="Submit Feedback | Retro Without Blame",
        page_icon="💬",
        layout="wide",
    )
    initialize_state()

    render_page_header()
    with st.container(key="m3_demo_notice"):
        st.info(
            "**Demo mode. Nothing has been written to a database.**  \n"
            "演示模式，尚未写入数据库"
        )
        st.caption(
            "**Feedback is temporary and may be lost when you refresh or stop the app.**  \n"
            "反馈仅暂存在当前会话中，刷新页面或停止程序后可能丢失。"
        )

    # 不自动清空表单；只有暂存成功后才在回调中清空。
    with st.form("m3_feedback_form", clear_on_submit=False, enter_to_submit=False):
        st.html(
            '<div class="m3-form-welcome"><p lang="en">Start with one specific moment.<br>'
            '<span lang="zh-CN">从一件具体的小事开始。</span></p>'
            f'{svg_image("growth_sprout.svg")}</div>'
        )
        with st.container(key="m3_fields"):
            event_column, impact_column = st.columns(2, gap="large")
            with event_column:
                render_field_heading("01", "What happened?", "发生了什么？")
                st.text_area(
                    "What happened? (Required) / 发生了什么？（必填）",
                    key="what_happened",
                    height=160,
                    label_visibility="collapsed",
                    placeholder=(
                        "For example, two acceptance criteria were added after development "
                        "began.\n"
                        "例如，开发开始后，验收条件增加了两项。"
                    ),
                )
                if "what_happened" in st.session_state["field_errors"]:
                    st.error(st.session_state["field_errors"]["what_happened"])

            with impact_column:
                render_field_heading("02", "What was the impact?", "有什么影响？")
                st.text_area(
                    "What was the impact? (Required) / 有什么影响？（必填）",
                    key="impact",
                    height=160,
                    label_visibility="collapsed",
                    placeholder=(
                        "For example, more testing was needed, delaying the review by one day.\n"
                        "例如，需要补充测试，验收推迟一天。"
                    ),
                )
                if "impact" in st.session_state["field_errors"]:
                    st.error(st.session_state["field_errors"]["impact"])

        st.form_submit_button(
            "**Submit Feedback**  \n提交反馈",
            type="primary",
            width="stretch",
            on_click=submit_feedback,
        )

        if st.session_state["submission_status"] == "success":
            st.success(
                "**Demo feedback has been temporarily stored.**  \n"
                "已暂存演示反馈"
            )
        elif st.session_state["submission_status"] == "failed":
            st.error(
                "**We couldn't temporarily store your feedback. "
                "Please try again. Your text is still here.**  \n"
                "暂存失败，请稍后再试。你填写的内容已保留。"
            )

        st.caption(
            "**Please do not include names or information that could identify your colleagues.**  \n"
            "请勿填入姓名或能识别同事的信息"
        )


if __name__ == "__main__":
    main()
