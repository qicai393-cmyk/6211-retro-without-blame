# M1 行动看板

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

## 当前交付范围

已提供可独立运行的第三页和回调入口。M4、M5 的实际接口尚未进入小组仓库，需确认此约定并联调。当前无法验证真实数据库下的跨会话读取、权限控制或并发更新。

产品价值在于将小组讨论落到具体负责人、期限和可检查的完成标准，方便下一轮按行动和证据跟进。
