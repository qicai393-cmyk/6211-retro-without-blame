"""M3 提交页：通过 M5 的共享存储保存本轮反馈。"""

import base64
import os
import sqlite3
from contextlib import closing
from pathlib import Path
from tempfile import NamedTemporaryFile
from uuid import uuid4

import streamlit as st

from M5_backend.workflow import WorkflowRepository


ASSETS_DIR = Path(__file__).resolve().parent / "assets"
DEFAULT_DB_PATH = ASSETS_DIR.parents[1] / "data" / "retro.db"
DEFAULT_RETRO_ID = "R01"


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


@st.cache_resource
def open_repository(path: Path) -> WorkflowRepository:
    """在本地打开 M5 数据库，先为待升级的旧库保留快照。"""
    if path.exists():
        with closing(sqlite3.connect(f"{path.as_uri()}?mode=ro", uri=True)) as source:
            columns = {row[1] for row in source.execute("PRAGMA table_info(feedback)")}
            tables = {row[0] for row in source.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table'"
            )}
            if "submitted_time" not in columns or not {
                "theme_reviews", "team_decisions", "action_cards"
            }.issubset(tables):
                # SQLite 的备份接口也会纳入已提交到 WAL 的记录。
                with NamedTemporaryFile(
                    dir=path.parent, prefix=f"{path.stem}.pre-upgrade-",
                    suffix=".db", delete=False,
                ) as file:
                    backup_path = Path(file.name)
                try:
                    with closing(sqlite3.connect(backup_path)) as backup:
                        source.backup(backup)
                except sqlite3.Error:
                    backup_path.unlink(missing_ok=True)
                    raise
    return WorkflowRepository(path)


def submit_feedback(repository, retro_id, observation_key, impact_key, state):
    """用同一请求编号重试相同反馈，保存成功后才清空输入。"""
    what_happened = st.session_state[observation_key].strip()
    impact = st.session_state[impact_key].strip()
    errors = {}
    state.pop("saved_id", None)
    state.pop("save_failed", None)

    if not what_happened:
        errors["what_happened"] = (
            "**Please describe what happened.**  \n请填写发生了什么。"
        )
    if not impact:
        errors["impact"] = "**Please describe the impact.**  \n请填写有什么影响。"

    state["field_errors"] = errors
    if errors:
        return

    payload = (what_happened, impact)
    pending = state.get("pending_submission")
    if pending is None or pending["payload"] != payload:
        pending = {"payload": payload, "request_id": uuid4().hex}
        state["pending_submission"] = pending

    try:
        saved = repository.save_feedback(
            retro_id, observation=what_happened, impact=impact,
            request_id=pending["request_id"],
        )
    except (sqlite3.Error, ValueError):
        state["save_failed"] = True
        return

    state["saved_id"] = saved["id"]
    state.pop("pending_submission", None)
    # 在按钮回调里清空，避免在输入框绘制后修改它的值。
    st.session_state[observation_key] = ""
    st.session_state[impact_key] = ""


def render_feedback_page(repository, retro_id):
    """使用统一入口传入的存储和轮次渲染提交页。"""
    retro_id = WorkflowRepository.required(retro_id, "retro_id")
    state = st.session_state.setdefault("m3_feedback", {}).setdefault(retro_id, {})
    observation_key = f"m3_what_happened_{retro_id}"
    impact_key = f"m3_impact_{retro_id}"

    render_page_header()
    with st.container(key="m3_demo_notice"):
        st.info(
            f"**Retrospective round `{retro_id}`**  \n"
            f"当前回顾轮次 `{retro_id}`"
        )

    with st.form(
        f"m3_feedback_form_{retro_id}", clear_on_submit=False, enter_to_submit=False
    ):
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
                    key=observation_key,
                    height=160,
                    label_visibility="collapsed",
                    placeholder=(
                        "For example, two acceptance criteria were added after development "
                        "began.\n"
                        "例如，开发开始后，验收条件增加了两项。"
                    ),
                )
                if "what_happened" in state.get("field_errors", {}):
                    st.error(state["field_errors"]["what_happened"])

            with impact_column:
                render_field_heading("02", "What was the impact?", "有什么影响？")
                st.text_area(
                    "What was the impact? (Required) / 有什么影响？（必填）",
                    key=impact_key,
                    height=160,
                    label_visibility="collapsed",
                    placeholder=(
                        "For example, more testing was needed, delaying the review by one day.\n"
                        "例如，需要补充测试，验收推迟一天。"
                    ),
                )
                if "impact" in state.get("field_errors", {}):
                    st.error(state["field_errors"]["impact"])

        st.form_submit_button(
            "**Submit Feedback**  \n提交反馈",
            type="primary",
            width="stretch",
            on_click=submit_feedback,
            args=(repository, retro_id, observation_key, impact_key, state),
        )

        if feedback_id := state.get("saved_id"):
            st.success(
                f"**Feedback saved. Your reference is `{feedback_id}`.**  \n"
                f"反馈已保存，编号 `{feedback_id}`。"
            )
        elif state.get("save_failed"):
            st.error(
                "**We couldn't confirm that your feedback was saved. "
                "Your text is still here. Please submit again to retry.**  \n"
                "暂时无法确认反馈已保存。你填写的内容已保留，可以再次提交重试。"
            )

        st.caption(
            "**Please do not include names or information that could identify your colleagues.**  \n"
            "请勿填入姓名或能识别同事的信息"
        )


def main():
    st.set_page_config(
        page_title="Submit Feedback | Retro Without Blame",
        page_icon="💬",
        layout="wide",
    )
    path = Path(os.environ.get("RETRO_DB_PATH", str(DEFAULT_DB_PATH))).expanduser().resolve()
    retro_id = os.environ.get("RETRO_ID", DEFAULT_RETRO_ID).strip()
    if not retro_id:
        st.error("Set the retrospective round before starting. / 请先设置回顾轮次。")
        return
    try:
        repository = open_repository(path)
    except (OSError, sqlite3.Error):
        st.error(
            "**Could not open or back up the feedback database.**  \n"
            "暂时无法打开或备份反馈数据库，请检查数据库文件和目录权限。"
        )
        return
    render_feedback_page(repository, retro_id)


if __name__ == "__main__":
    main()
