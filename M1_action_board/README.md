# M1 行动看板

2026-12-24：已在 M5 整合预览与 M4 分支的独立组合中完成跨页验证，6 项已有测试及 1 项新增交接测试通过。M1 页面代码无需修改。具体版本、结果和仍待全组验证的范围见 [联调记录](INTEGRATION_STATUS.md)。

按《第二页的想法》衔接第三页。第二页保存小组决定，M5 按轮次读回，用户选择已采纳或先试行的决定创建行动，手填任务、负责人组内代号、期限和完成标准，并更新进度。

## 独立运行

在本文件夹安装依赖并运行。

    python -m pip install -r requirements.txt
    python -m streamlit run m1_action_board.py

在陈秋阳当前电脑的 PowerShell 中可直接使用已有项目独立环境。

    Set-Location 'C:\Users\lenovo\Documents\Codex\2026-11-10\ntulearn-pe6211-agile-ai-product-development'
    .\.venv_m3\Scripts\python.exe -m streamlit run .\M1_action_board\m1_action_board.py --server.address 127.0.0.1 --server.port 8502 --server.headless true --browser.gatherUsageStats false

运行后在本机打开 http://127.0.0.1:8502 。Ctrl+C 停止。

演示使用模拟决定，数据仅在当前会话中临时保留，页面会明确提示演示模式。数据库持久化和统一部署由 M5 接入。

## M4、M5 的接入约定

在第三页调用以下函数。新增的 retro_id 参数指定本轮，demo_mode 在真实存储接入后设为 False。

    from M1_action_board.m1_action_board import render_action_board
    render_action_board(decisions, load_actions, upsert_action, retro_id=current_retro_id)

- decisions 由 M5 读取本轮第二页已保存的小组决定，字段为 decision_id、theme_id、theme_title、decision_status、decision_text。可附 retro_id，若附上必须匹配当前轮次。
- decision_status 仅 adopted、trial 可创建行动。pending、deferred、rejected 不显示在创建入口。AI 主题和备选方案需要先由团队形成决定。
- load_actions() 返回已授权用户在当前轮次可见的行动。若旧数据没有 retro_id，M5 必须先确认其所属轮次再返回。页面会排除明确属于其他轮次的记录。
- upsert_action(action) 按 action_id 新增或更新，失败必须抛异常，按同一 ID 重试须幂等。M5 应使用事务或版本校验处理并发编辑，不能只按 ID 覆盖他人同时修改的数据。
- 保存字段为 retro_id、action_id、decision_id、task、owner、due_date、status、success_criteria、evidence、created_at、updated_at。日期为 YYYY-MM-DD，状态为 todo、in_progress、done。
- 旧版 id、due、criteria 和中文状态可以读取。缺少 decision_id 的旧行动需要用户手动选定小组决定，保存时保留其 ID 和原有来源信息。
- 现有行动可继续跟进，即使原决定已暂缓或不再出现在本轮创建列表。新的行动只能从本轮有效决定创建。
- 表单保留保存失败时的输入，并复用 action_id，避免重试生成重复行动。成功后可继续创建下一张空白行动卡。

## M7 导出对齐

本模块提供行动数据，M7 负责导出。每个文件一轮，顶层字段为 retro_id、decisions、actions。decisions 仅包含 adopted 或 trial 决定，actions 按 decision_id 关联这些决定。没有行动时使用空列表。负责人填写组内代号。

导出的每条行动只取 action_id、decision_id、task、owner、due_date、status、success_criteria。原始反馈、原文编号、未选方案、追问、完成证据和内部时间戳留在网页及存储中。

## M5 数据库接入与多人编辑

M5 的实现位于小组仓库 `m5/shared-backend` 分支，接口为 WorkflowRepository.action_board_inputs(retro_id)。在同一个本地检出中具备 M1_action_board 和 M5_backend 时，可以直接运行本目录的 m1_connected_app.py。

首次打开既有数据库可能执行 M5 的表结构迁移，请先备份数据库，并与 M5 确认路径和轮次。PowerShell 示例中的路径应替换为真实共用数据库位置。

    $env:PE6211_DB_PATH = 'C:\path\to\shared-retro.db'
    $env:PE6211_RETRO_ID = 'R01'
    .\.venv_m3\Scripts\python.exe -m streamlit run .\M1_action_board\m1_connected_app.py --server.address 127.0.0.1 --server.port 8502 --server.headless true --browser.gatherUsageStats false

该入口只读取已有数据库，通过 M5 保存与读取已确认决定及行动。创建反馈、生成 AI 主题、主持人确认和团队决定仍由前两页提供。未配置数据库、后端缺失或没有决定时会提示当前状态。

编辑时保存打开表单时的完整记录和 version。其他成员修改后，保留本人的草稿并阻止直接覆盖，点击“放弃草稿并读取最新记录”后再重新填写。即使其他修改发生在点击保存的瞬间，M5 仍使用原 version 拒绝冲突，页面保留输入。

本机入口用于可信任成员联调。公开部署、用户认证和服务端访问控制由整合层继续完成。

## 已执行的离线联调

使用 M5 分支提交 7414ca9b73ea0c4548669d154fe706b6d88427de 的实际 SQLite 实现，在独立临时数据库上验证，未使用 AI API 或真实团队记录。

    python -m unittest M1_action_board.test_m5_integration -v

3 项 Streamlit 联调测试覆盖数据库重新打开后读取、行动进度更新、决定关联与导出字段、其他轮次隔离，以及多人编辑时保留草稿和显式读取最新版本。另运行 M5 的 test_sprint2_workflow.py，24 项测试通过。

这些测试使用合成反馈和人工构造的已确认决定。实际 M4 页面操作、用户权限与整合部署仍需全组验证。

## 当前交付范围

已提供独立演示、第三页回调入口和 M5 本机接入入口。M5 的分支尚需整合到小组统一入口。实际 M4 页面流、最终用户权限和部署仍待全组联调。

产品价值在于将小组讨论落到具体负责人、期限和可检查的完成标准，方便下一轮按行动和证据跟进。
