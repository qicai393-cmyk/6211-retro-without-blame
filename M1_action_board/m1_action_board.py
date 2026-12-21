"""M1 page three: turn team decisions into actions and follow up.

Run the session-only demo with `python -m streamlit run m1_action_board.py`.
M5 integrates render_action_board with callbacks scoped to one retrospective.
"""

from collections.abc import Callable, Mapping, Sequence
from copy import deepcopy
from datetime import date, datetime, timezone
from uuid import uuid4

import streamlit as st


STATUSES = {"todo": "To do · 待开始", "in_progress": "In progress · 进行中", "done": "Done · 已完成"}
LEGACY_STATUSES = {"待开始": "todo", "进行中": "in_progress", "已完成": "done"}
DECISION_STATUSES = {"adopted": "Adopted · 已采纳", "trial": "Trial · 先试行"}
DEMO_DECISIONS = [
    {"decision_id": "D01", "theme_id": "T01", "theme_title": "Acceptance changes",
     "decision_status": "trial", "decision_text": "Record acceptance changes on the task card."},
    {"decision_id": "D02", "theme_id": "T02", "theme_title": "Handoffs",
     "decision_status": "adopted", "decision_text": "Use a shared handoff checklist."},
    {"decision_id": "D03", "theme_id": "T03", "theme_title": "Meeting length",
     "decision_status": "deferred", "decision_text": "Discuss meeting length next time."},
]


def normalize_action(record):
    """Read first-version actions while preserving stored IDs and metadata."""
    action = dict(record)
    action["action_id"] = record.get("action_id") or record.get("id")
    action["due_date"] = record.get("due_date", record.get("due", ""))
    action["success_criteria"] = record.get("success_criteria", record.get("criteria", ""))
    action["status"] = LEGACY_STATUSES.get(record.get("status"), record.get("status", "todo"))
    return action


def render_action_board(
    decisions: Sequence[Mapping],
    load_actions: Callable[[], Sequence[Mapping]],
    upsert_action: Callable[[dict], None],
    *,
    retro_id: str,
    demo_mode: bool = False,
) -> None:
    """Read this round's saved decisions, then create or edit linked actions.

    M5 supplies callbacks restricted to the selected round and authorised user.
    The upsert callback raises on failure and updates by action_id. See README.
    """
    if not isinstance(retro_id, str) or not retro_id.strip():
        st.error("Select a retrospective before opening the action board.")
        return
    state = st.session_state
    prefix = f"m1_{retro_id}_"
    cleanup = state.pop(prefix + "clear", None)
    if cleanup:
        for key in list(state):
            if key.startswith(cleanup):
                del state[key]

    st.html("""<style>
    .stApp {background:#FAFAF6;color:#183B33}
    h1 {color:#183B33;font-size:40px!important}
    [data-testid="stBaseButton-primary"] {background:#166552;border-color:#166552}
    textarea,input {background:#FFFEFA}
    @media(max-width:640px){h1{font-size:30px!important}}
    </style>""")
    st.title("Next Sprint Action Board")
    st.caption("行动看板 · 第三步 形成行动")
    st.caption(f"Retrospective · {retro_id}")
    if demo_mode:
        st.info("Demo mode · 演示模式，尚未写入数据库。记录仅暂存在本次会话。")

    try:
        actions = [normalize_action(item) for item in load_actions()]
        # M5 must scope legacy records with no retro_id before returning them.
        actions = [item for item in actions if item.get("retro_id", retro_id) == retro_id]
        if any(not item["action_id"] for item in actions):
            raise ValueError("Missing action ID")
        if len({item["action_id"] for item in actions}) != len(actions):
            raise ValueError("Duplicate action IDs")
    except Exception:
        st.error("Could not read actions. Please retry · 读取行动失败，请重试。")
        return

    eligible = {}
    for item in decisions:
        if item.get("retro_id", retro_id) != retro_id:
            continue
        if item.get("decision_status") not in DECISION_STATUSES:
            continue
        if not all(isinstance(item.get(field), str) and item[field].strip()
                   for field in ("decision_id", "theme_id", "theme_title", "decision_text")):
            st.warning("A decision is missing required fields. Ask the facilitator to check it.")
            continue
        if item["decision_id"] in eligible:
            st.error("Duplicate decision IDs. Please check the saved decisions.")
            return
        eligible[item["decision_id"]] = dict(item)

    if state.pop(prefix + "saved", False):
        st.success("Demo action stored · 已暂存演示行动" if demo_mode else "Action saved · 行动已保存")
    st.subheader("Saved actions · 已有行动与进度")
    for column, (status, label) in zip(st.columns(3), STATUSES.items()):
        column.metric(label, sum(item.get("status") == status for item in actions))
    if not actions:
        st.info("No actions yet. Choose a team decision below · 从下方小组决定创建行动。")
    for action in actions:
        with st.container(border=True):
            st.text(action.get("task", "Untitled action"))
            st.text(f"{action.get('owner', '—')} · {action['due_date']} · {STATUSES.get(action['status'], action['status'])}")
            st.text("Success criterion · " + action["success_criteria"])
            st.caption("Decision · " + (action.get("decision_id") or "Needs linking · 待关联决定"))
            if action.get("evidence"):
                st.text("Completion evidence · " + action["evidence"])
            if st.button("Edit action · 编辑行动", key=prefix + "edit_" + action["action_id"]):
                field_prefix = prefix + "edit_" + action["action_id"] + "_field_"
                for widget_key in list(state):
                    if widget_key.startswith(field_prefix):
                        del state[widget_key]
                state[prefix + "editor"] = ("edit", action["action_id"])
                state[prefix + "snapshot"] = deepcopy(action)

    st.subheader("Team decisions · 小组决定")
    if not eligible:
        st.info("Waiting for an adopted or trial decision · 等待已采纳或先试行的决定。")
    for decision in eligible.values():
        with st.container(border=True):
            st.text(f"{decision['decision_id']} · {decision['theme_title']}")
            st.caption(DECISION_STATUSES[decision["decision_status"]])
            st.text(decision["decision_text"])
            if st.button("Create action · 创建行动", key=prefix + "new_" + decision["decision_id"]):
                state[prefix + "editor"] = ("new", decision["decision_id"])
                state.pop(prefix + "snapshot", None)

    selection = state.get(prefix + "editor")
    if selection:
        mode, identifier = selection
        current = next((item for item in actions if item["action_id"] == identifier), None) if mode == "edit" else None
        existing = state.get(prefix + "snapshot") if mode == "edit" else None
        decision = eligible.get(identifier) if mode == "new" else None
        if (mode == "edit" and current is None) or (existing is None and decision is None):
            st.warning("The selected record is no longer available · 所选记录已变更，请重新选择。")
            state.pop(prefix + "editor", None)
            return
        render_editor(prefix, retro_id, identifier, existing, decision, eligible, upsert_action, current)


def render_editor(prefix, retro_id, identifier, existing, decision, eligible, upsert_action, current=None):
    state = st.session_state
    original = existing or {}
    key = prefix + ("edit_" if existing else "new_") + identifier + "_field_"
    st.subheader("Edit action · 编辑行动" if existing else "Create action · 创建行动")
    if st.button("Close editor · 收起", key=key + "cancel"):
        state.pop(prefix + "editor", None)
        state.pop(prefix + "snapshot", None)
        st.rerun()

    stale = bool(existing is not None and current != existing)
    if stale:
        st.warning("This action changed after you opened it. Your draft is retained · 其他成员已更新此行动，当前草稿已保留。")
    if existing and st.button("Reload saved action · 放弃草稿并读取最新记录", key=key + "reload"):
        state[prefix + "snapshot"] = deepcopy(current)
        for widget_key in list(state):
            if widget_key.startswith(key):
                del state[widget_key]
        st.rerun()

    decision_id = original.get("decision_id") if existing else decision["decision_id"]
    if existing and not decision_id:
        st.warning("This older action needs a team decision · 请为旧版行动手动关联小组决定。")
        decision_id = st.selectbox(
            "Link decision · 关联决定", list(eligible), index=None,
            format_func=lambda value: f"{value} · {eligible[value]['decision_text']}", key=key + "decision",
        )
    linked = eligible.get(decision_id)
    st.caption("Decision · " + (decision_id or "请选择小组决定"))
    if linked:
        st.text(linked["decision_text"])

    status = st.selectbox(
        "Status · 进度", list(STATUSES), format_func=STATUSES.get,
        index=list(STATUSES).index(original.get("status", "todo")) if original.get("status", "todo") in STATUSES else 0,
        key=key + "status",
    )
    task = st.text_input("Action · 行动", value=original.get("task", ""), key=key + "task").strip()
    owner = st.text_input("Owner code · 负责人组内代号", value=original.get("owner", ""), key=key + "owner").strip()
    due = original.get("due_date")
    try:
        initial_date = date.fromisoformat(due) if due else None
    except (TypeError, ValueError):
        initial_date = None
        st.warning("Please correct the stored due date · 请重新填写截止日期。")
    due_date = st.date_input("Due date · 截止日期", value=initial_date, key=key + "due_date")
    criteria = st.text_area("Success criterion · 完成标准", value=original.get("success_criteria", ""), key=key + "criteria").strip()
    evidence = original.get("evidence", "")
    if status == "done":
        evidence = st.text_area("Completion evidence · 完成证据", value=evidence, key=key + "evidence").strip()
    if not st.button("Save action · 保存行动", type="primary", key=key + "save", disabled=stale):
        return
    if not decision_id:
        st.error("Choose a team decision first · 请先关联小组决定。")
        return
    if not all((task, owner, due_date, criteria)):
        st.error("Fill in action, owner, due date and success criterion · 请完整填写四个必填项。")
        return
    if status == "done" and not evidence:
        st.error("Add completion evidence · 标记完成前请填写证据。")
        return

    now = datetime.now(timezone.utc).isoformat()
    action_id = original.get("action_id") or state.setdefault(key + "action_id", "A-" + uuid4().hex)
    action = {
        **original, "retro_id": retro_id, "action_id": action_id,
        "decision_id": decision_id, "task": task, "owner": owner,
        "due_date": due_date.isoformat(), "status": status,
        "success_criteria": criteria, "evidence": evidence,
        "created_at": original.get("created_at") or now, "updated_at": now,
    }
    # Older clients can still read their original field names after an edit.
    for old, current in (("id", "action_id"), ("due", "due_date"), ("criteria", "success_criteria")):
        if old in original:
            action[old] = action[current]
    try:
        upsert_action(action)
    except Exception:
        st.error("Could not save. Entries retained; reload if another editor changed this action · 保存失败，输入已保留。如有编辑冲突，请核对后读取最新记录。")
        return
    state.pop(prefix + "editor", None)
    state.pop(prefix + "snapshot", None)
    state[prefix + "saved"] = True
    state[prefix + "clear"] = key
    st.rerun()


def load_demo_actions():
    return st.session_state.get("m1_demo_actions", [])


def upsert_demo_action(action):
    actions = {item.get("action_id", item.get("id")): item for item in load_demo_actions()}
    actions[action["action_id"]] = action
    st.session_state["m1_demo_actions"] = list(actions.values())


if __name__ == "__main__":
    st.set_page_config(page_title="Action Board | Retro Without Blame", layout="wide")
    render_action_board(DEMO_DECISIONS, load_demo_actions, upsert_demo_action, retro_id="R01", demo_mode=True)
