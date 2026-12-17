# M1 行动看板

## 独立演示

安装依赖并启动。

    python -m pip install -r requirements.txt
    python -m streamlit run m1_action_board.py

演示使用模拟的主持人确认结果，记录暂存在当前 Streamlit 会话，重新连接或重启可能清空。正式持久化由 M5 接入。

## 给 M4 和 M5 的接入说明

将文件放入仓库的 M1_action_board 目录，在统一的第三页调用。

    from M1_action_board.m1_action_board import render_action_board
    render_action_board(review_results, load_actions, upsert_action)

- review_results 是 M4 提供的当前轮次结果列表，字段为 id、title、summary、feedback_ids、status。status 为 accepted 的主题可以创建行动。字段是此模块的接入约定，若 M4 名称不同，由调用处转换。
- load_actions 是 M5 的零参数函数，返回当前轮次及待跟进行动的列表。
- upsert_action(action) 由 M5 按 id 保存或更新行动，保存失败应抛出异常。重试同一 id 应更新同一条记录。
- 行动字段包括 id、task、owner、due、criteria、status、evidence、source_theme_id、source_theme_title、source_feedback_ids、confirmation_status、created_at、updated_at。due 为 YYYY-MM-DD，status 为待开始、进行中或已完成。
- 来源主题和原文编号随行动保留。用户手填行动、负责人、期限、完成标准，更新进度并在完成时填写证据。
- M5 在服务端按当前用户和回顾轮次限制访问，并处理并发编辑冲突。
- M7 从 M5 读取已确认主题和行动实现导出，默认排除原始私人反馈。

当前小组仓库尚无 M4 和 M5 的统一调用实现。本包预留了入口，实际字段和数据库联调仍需对齐。
