"""M1 action board for Retro Without Blame.

Demo: python -m streamlit run m1_action_board.py
Integration: call render_action_board with this round's M4 results and M5
callbacks. The upsert callback should raise if persistence fails.
"""

from collections.abc import Callable, Mapping, Sequence
from datetime import date, datetime, timezone
from uuid import uuid4

import streamlit as st


STATUSES = {"待开始": "To do · 待开始", "进行中": "In progress · 进行中", "已完成": "Done · 已完成"}
DONE = "已完成"
SAMPLE_THEMES = (
    {"id": "T01", "title": "Changes after kickoff", "summary": "Late scope changes caused rework.",
     "feedback_ids": ["FB01", "FB02"], "status": "accepted"},
    {"id": "T02", "title": "Handoff expectations", "summary": "Handoffs need a shared checklist.",
     "feedback_ids": ["FB03", "FB04"], "status": "accepted"},
    {"id": "T03", "title": "Meeting length", "summary": "The facilitator is still reviewing this.",
     "feedback_ids": ["FB05"], "status": "pending"},
)


def render_action_board(
    review_results: Sequence[Mapping],
    load_actions: Callable[[], Sequence[Mapping]],
    upsert_action: Callable[[dict], None],
) -> None:
    """Display accepted themes and saved actions.

    Review results use the demo schema above; map M4 fields at the call site.
    The M5 loader supplies actions visible in this retrospective. Saving
    inserts or updates by action ID and should preserve the original source.
    """
    cleanup = st.session_state.pop("m1_clear_prefix", None)
    if cleanup:
        for widget_key in list(st.session_state):
            if widget_key.startswith(cleanup):
                del st.session_state[widget_key]

    st.html("""<style>
    .stApp {background:#FAFAF6;color:#183B33}
    h1 {font-size:40px!important;color:#183B33}
    [data-testid="stBaseButton-primary"] {background:#166552;border-color:#166552}
    [data-testid="stVerticalBlockBorderWrapper"] {border-color:#DCE6DC}
    input,textarea {background:#FFFEFA}
    </style>""")
    st.title("Next Sprint Action Board")
    st.caption("行动看板 · 第三步 形成行动")
    try:
        actions = list(load_actions())
    except Exception:
        st.error("Could not load saved actions. Please reopen the board and retry.")
        return

    state = st.session_state
    if state.pop("m1_saved", False):
        st.success("Action saved · 已保存")

    st.subheader("Saved actions · 已保存的行动与进度")
    for column, (status, label) in zip(st.columns(3), STATUSES.items()):
        column.metric(label, sum(action.get("status") == status for action in actions))
    if not actions:
        st.info("No saved actions yet. Create one from a confirmed theme below.")

    for action in actions:
        with st.container(border=True):
            st.text(action["task"])
            st.text(f"{action['owner']} · {action['due']} · {STATUSES.get(action['status'], action['status'])}")
            st.text(f"Success criterion · {action['criteria']}")
            st.text("Source · " + " / ".join(filter(None, (
                action.get("source_theme_id"),
                action.get("source_theme_title"),
                ", ".join(action.get("source_feedback_ids") or []),
            ))))
            if action["status"] == DONE and action.get("evidence"):
                st.text(f"Evidence · {action['evidence']}")
            if st.button("Edit action", key=f"m1_edit_{action['id']}"):
                state["m1_editor"] = ("edit", action["id"])

    st.subheader("Confirmed themes · 主持人已确认的主题")
    themes = {
        theme["id"]: theme for theme in review_results
        if theme.get("status") == "accepted" and theme.get("id") and theme.get("feedback_ids")
    }
    if not themes:
        st.info("Waiting for the facilitator to confirm a theme.")
    for theme in themes.values():
        with st.container(border=True):
            st.text(f"{theme['id']} · {theme['title']}")
            if theme.get("summary"):
                st.text(theme["summary"])
            st.text("Source feedback · " + ", ".join(theme["feedback_ids"]))
            if st.button(f"Create action for {theme['id']}", key=f"m1_add_{theme['id']}"):
                state["m1_editor"] = ("new", theme["id"])

    selection = state.get("m1_editor")
    if selection:
        mode, identifier = selection
        existing = next((action for action in actions if action["id"] == identifier), None) if mode == "edit" else None
        theme = themes.get(identifier) if mode == "new" else None
        if existing is None and theme is None:
            st.warning("The selected action or confirmed theme is no longer available.")
            state.pop("m1_editor", None)
            return
        render_editor(identifier, existing, theme, upsert_action)


def render_editor(identifier, existing, theme, upsert_action):
    original = existing or {}
    key = f"m1_form_{'edit' if existing else 'new'}_{identifier}"
    st.subheader("Edit action · 编辑行动" if existing else "Create action · 新建行动")
    if st.button("Close editor · 收起表单", key=f"{key}_cancel"):
        st.session_state.pop("m1_editor", None)
        st.rerun()

    source = original if existing else {
        "source_theme_id": theme["id"], "source_theme_title": theme["title"],
        "source_feedback_ids": theme["feedback_ids"], "confirmation_status": theme["status"],
    }
    st.text("Source · " + " / ".join(filter(None, (
        source.get("source_theme_id"), source.get("source_theme_title"),
        ", ".join(source.get("source_feedback_ids") or []),
    ))))
    status_choices = list(STATUSES)
    initial_status = original.get("status", status_choices[0])
    status = st.selectbox(
        "Status · 进度", status_choices, format_func=STATUSES.get,
        index=status_choices.index(initial_status) if initial_status in STATUSES else 0,
        key=f"{key}_status",
    )
    task = st.text_input("Action · 行动", value=original.get("task", ""), key=f"{key}_task").strip()
    owner = st.text_input("Owner · 负责人", value=original.get("owner", ""), key=f"{key}_owner").strip()
    due = st.date_input(
        "Due date · 截止日期",
        value=date.fromisoformat(original["due"]) if original.get("due") else None,
        key=f"{key}_due",
    )
    criteria = st.text_area("Success criterion · 完成标准", value=original.get("criteria", ""), key=f"{key}_criteria").strip()
    evidence = original.get("evidence", "")
    if status == DONE:
        evidence = st.text_area("Completion evidence · 完成证据", value=evidence, key=f"{key}_evidence").strip()

    if not st.button("Save action · 保存行动", type="primary", key=f"{key}_save"):
        return
    if not all((task, owner, due, criteria)):
        st.error("Fill in action, owner, due date and success criterion.")
        return
    if status == DONE and not evidence:
        st.error("Add completion evidence before marking the action done.")
        return
    action_id = original.get("id") or st.session_state.setdefault(f"{key}_action_id", str(uuid4()))
    now = datetime.now(timezone.utc).isoformat()
    action = {
        **source,
        "id": action_id,
        "created_at": original.get("created_at") or now,
        "updated_at": now,
        "task": task,
        "owner": owner,
        "due": due.isoformat(),
        "criteria": criteria,
        "status": status,
        "evidence": evidence,
    }
    try:
        upsert_action(action)
    except Exception:
        st.error("Could not save the action. Your entries are still in the form.")
        return

    st.session_state.pop("m1_editor", None)
    st.session_state["m1_saved"] = True
    st.session_state["m1_clear_prefix"] = key + "_"
    st.rerun()


def load_demo_actions():
    return st.session_state.get("m1_demo_actions", [])


def upsert_demo_action(action):
    by_id = {item["id"]: item for item in load_demo_actions()}
    by_id[action["id"]] = action
    st.session_state["m1_demo_actions"] = list(by_id.values())


if __name__ == "__main__":
    st.set_page_config(page_title="Action Board | Retro Without Blame", layout="wide")
    st.caption("Demo uses sample themes. Records are kept for this session only.")
    render_action_board(SAMPLE_THEMES, load_demo_actions, upsert_demo_action)