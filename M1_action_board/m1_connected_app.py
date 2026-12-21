"""Local M1 entry point using the shared M5 SQLite backend."""

import os
from pathlib import Path
import sys

import streamlit as st


# Streamlit executes a file by path; expose the team repository for imports.
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from M1_action_board.m1_action_board import render_action_board


def main():
    st.set_page_config(page_title="Action Board | Retro Without Blame", layout="wide")
    try:
        from M5_backend.workflow import WorkflowRepository
    except ImportError:
        st.error("M5 backend is required. Open the team checkout containing M5_backend · 请在包含 M5_backend 的小组项目中运行。")
        return

    db_path = os.environ.get("PE6211_DB_PATH", "").strip()
    retro_id = os.environ.get("PE6211_RETRO_ID", "").strip()
    if not db_path or not retro_id:
        st.info("Set PE6211_DB_PATH and PE6211_RETRO_ID before starting this local integration page.")
        return
    if not Path(db_path).is_file():
        st.error("The shared database does not exist. Check the path with M5 · 请与 M5 确认共用数据库路径。")
        return
    try:
        repository = WorkflowRepository(db_path)
        decisions, load_actions, upsert_action = repository.action_board_inputs(retro_id)
    except Exception:
        st.error("Could not open the shared records · 无法读取共用记录，请与 M5 检查数据库。")
        return
    st.caption("Local integration · 本机数据库联调")
    render_action_board(decisions, load_actions, upsert_action, retro_id=retro_id)


if __name__ == "__main__":
    main()
