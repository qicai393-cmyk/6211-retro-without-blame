# Retro Without Blame · M4 Team Discussion

## Windows 演示

先解压整个文件夹。推荐使用 Python 3.12。双击 Start_M4.cmd，首次运行会在当前文件夹创建独立的 .venv 并联网安装 Streamlit。保持黑色窗口打开，结束时按 Ctrl+C。若浏览器没有自动打开，使用窗口中显示的本地网址。脚本固定使用模拟模式。

也可以在 M4_review 目录内用 PowerShell 运行以下命令。

    python -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt
    .\.venv\Scripts\python.exe -m streamlit run m4_review_app.py --server.address=127.0.0.1

## Demo walkthrough

1. Select T01. Expand Compare originals. 两位成员说的是记录和看到变更的不同时间。
2. Use sample details → Save details locally. 证据只在本次会话保存。可只填写部分内容，不勾选核实，测试暂存。
3. Edit the summary, e.g. “The change was logged Monday at 17:00 and seen Tuesday at 10:00.” Confirm. 主持人也可暂存或拒绝。
4. Pick an option, choose Trial, check team confirmation, then Record decision. 更改决定后需要重新确认。暂缓可在保存待审结果后记录，暂缓不进入行动看板。
5. Switch to T02 to test a case with sufficient information. 切换主题前保存编辑。演示审核和决定保存在用户目录 .retro_m4/demo.sqlite3，使用模拟信息即可。刷新会清除未保存编辑和会话补充信息。
6. M4 shows eligible decision counts. It does not create M1 cards. The header shows stage labels only.

## M5 integration draft

Demo uses four synthetic reports and two fixed themes. No keys or Gemini calls. Keep M4_review and M5_backend as siblings. From the group launcher use:

    from M4_review.m4_review_app import render_page
    render_page(repo, retro_id)

Pass an initialized M5_backend.workflow.WorkflowRepository and the same retro_id as M3. For a separate process set M4_MODE=m5, M5_DB_PATH to an existing absolute path to a test copy of the shared database, and RETRO_ID to a populated round. Launch with python -m streamlit run m4_review_app.py from this directory. Do not use the demo launcher for shared mode. M5 dependencies must already be installed. Test on a copy first. This mode writes reviews and decisions. No automatic fallback to demo.

Read get_review_context, list_feedback, list_reviews and list_decisions. Store revisions and expected versions on writes. Refresh after conflicts. The source feedback IDs come from the theme. Only confirmed reviews with explicit team approval qualify for trial/adopted. Deferred stays in discussion. Editing a review may invalidate eligibility of an earlier decision. Reconfirm if appropriate.

Optional render_page keywords for the group launcher:

- analyze is a callable taking retro_id and saving a fresh grouping before returning. Without it M4 reads existing themes.
- extras is keyed by theme ID. Example: {"T01":{"question":"When was it posted?","question_zh":"何时发布？","options":["Record the timestamp.","Request acknowledgement."]}}. Supply an empty question string for a verified no-question case. Absent data defaults to manual verification. Options are plain strings. Connect M2/M6 here.
- Notes are session-only, never silently added to shared summary. Confirm the verified conclusion in the editable summary. The additional evidence gate is an M4 proposal. M5 does not persist a dedicated evidence field in the reviewed contract.
- This module does not implement permissions or deployment. Embedded mode uses some page-wide CSS. Verify styling with M3 during integration.

## Checks

From this folder run python test_m4.py -v with the installed environment. Tests use temporary databases. See TEST_RESULTS.txt for the local run. Live M5, Gemini, Windows launcher and cross-page integration were not tested.

Inter font distributed under SIL OFL 1.1. See assets/OFL.txt.

### Verification prompt

Pass optional verification_en and verification_zh strings per theme in extras or the theme itself. A nonempty point or question triggers verification. For sufficient evidence pass an empty question with no point. If the integration supplies no context the UI requests manual verification. The prompt follows saved evidence in this session. Editing evidence or unchecking verification restores it. No individual report is flagged.
