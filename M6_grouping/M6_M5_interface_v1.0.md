# M6 → M5 接口约定（草案 v1.0）

用途：明确 M6（AI 归类）交给 M5（保存/读取、接通网页与 AI）的输入输出契约，便于把归类功能接到主持人确认页（第二页）。本文件是草案，需与 M5 当面确认后才能定稿；M6 只提供归类能力与结构约定，不负责网页集成与部署。

## 1. 职责边界

- M6 负责：prompt（当前待测 `prompt_grouping_v1.1.txt`）、输出结构、标注指南、validator、测试证据。
- M5 负责：从页面读取本轮反馈、保存/读取、调用 AI、把结果交给主持人确认页、统一运行入口。
- M6 不负责：数据库、页面、AI 服务的部署与密钥。

## 2. 输入契约

```json
{
  "prompt_version": "v1.1",
  "feedback_items": [
    {"id": "FB01", "observation": "...", "impact": "..."}
  ]
}
```

- `feedback_items` 为本轮反馈，`id` 必须唯一（格式 FB01、FB02…）。
- 传入 AI 时只给 prompt 文本 + `feedback_items`；盲测不得附带标签、预期分组或调优输出。
- M5 从保存功能读取本轮反馈，按此结构组装后调用 AI。

## 3. 输出契约（AI 返回，必须是纯 JSON）

```json
{
  "themes": [
    {
      "theme_id": "T01",
      "theme_title_en": "...",
      "theme_title_zh": "...",
      "summary_en": "...",
      "feedback_ids": ["FB01"],
      "confirmation_status": "pending",
      "sub_points": [
        {"point_en": "...", "feedback_ids": ["FB01"], "status_tag": "factual_observation"}
      ]
    }
  ]
}
```

字段约束：
- `theme_title_en`：2–5 个词；`theme_title_zh`：中文标题。
- `feedback_ids`：每个输入 ID 在主题层恰好出现一次。
- `confirmation_status`：固定为 `pending`，由主持人确认页（M4）改为最终状态。
- `status_tag` 三选一：`factual_observation`、`coexisting_view_not_adjudicated`、`opinion_or_incomplete_info`。
- 冲突用 `coexisting_view_not_adjudicated`，相似/近重复保留各自 sub-point，信息不全用 `opinion_or_incomplete_info`。

## 4. 校验契约

M5 在把结果送进确认页之前，用 `validate_grouping_v1.0.py` 的 `validate_and_repair_grouping(feedback_items, llm_output)` 做结构修复：

- 返回 `{warnings, themes, m1_dropdown_preview}`。
- `warnings` 非空时把警告显示给主持人，不要静默吞掉。
- `m1_dropdown_preview` 是给行动看板（M1）用的主题下拉预览结构。
- validator 只检查结构（ID 覆盖、重复、状态值、sub-point 归属），不判语义；语义仍需人工确认。

## 5. 状态与人工确认

- AI 输出的状态一律 `pending`；主持人（M4）确认/修改/拒绝后再由 M5 保存最终结果。
- 不要把 AI 建议直接写成已确认结论。

## 6. 待与 M5 确认的问题

1. AI 调用方式：由 M5 统一封装，还是 M6 提供一个可复用函数？当前 M6 只提供 prompt 与结构约定，没有可运行脚本。
2. 调用失败/超时/返回非 JSON 时的处理责任归谁。
3. v1.1 是否通过验证、何时可替换 v1.0：见 `README_v1.0.md` 与 error log C03–C10；在重测完成前不要切换到 v1.1。
4. 是否需要把 `latency_ms` 写入反馈记录；目前该字段在 error log 中为空。
