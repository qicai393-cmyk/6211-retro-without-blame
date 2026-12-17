# M6 AI 对话截图清单

用途：分工要求“各自保存关键 AI 对话截图”，并在 2 月 11 日前随“AI 使用证据”提交。本目录只放截图与说明，不放原始输出（原始输出仍在包根目录）。

## 必存截图（至少 3 张）

| 文件名 | 截图内容 | 证明什么 |
|---|---|---|
| `M6_tuning_input_v1.0.png` | 调优轮开始：`prompt_grouping_v1.0.txt` + `feedback_tuning_FB01_FB15.json` 的对话输入画面，能看到模型名/版本与时间 | 用了哪个 prompt、哪个数据集、哪个模型 |
| `M6_tuning_output_v1.0.png` | 同一对话的模型 JSON 回答（对应 `tuning_output_raw.json`） | 原始输出确实由该模型产生，未被改写 |
| `M6_blind_fresh_conversation.png` | 盲测对话的起始画面：全新对话、只给同一 prompt + `feedback_blind_test_FB16_FB21.json`，看不到任何调优输出/标签/预期分组，能看到模型名/版本与时间 | 盲测是在全新对话中进行，且未混入调优材料（对应 error log C11） |

## 建议补充（如条件允许）

- `M6_blind_output_v1.0.png`：盲测模型回答，对应 `blind_output_raw.json`。
- `M6_validator_run_2026-12-17.png`：运行 `run_validation.py` 的终端输出，对应两份 validation report 与 C02。
- v1.1 重测后：重复以上命名，把版本段改为 `v1.1`，并额外准备新盲测集（不要复用 FB16–FB21）。

## 截图注意点

1. 截图里要能读出模型名称/版本和日期时间；这是目前 `test_run_metadata_v1.0.md` 中标【待填】的字段的唯一可靠来源。
2. 对话起始画面要显示完整输入，不要只截回答，否则无法证明盲测没有调优材料。
3. 文件命名用上表格式；同一轮的输入与输出用相同版本段，便于配对核验。
4. 目前目录为空：上述截图尚未采集，不能声称已保存。

## 与元数据文件的对应

截图到位后，把模型/版本与日期回填到：
- `../test_run_metadata_v1.0.md`（两轮基本信息）
- `../M6_test_summary_v1.0.md` 第 1 节
- `../error_log_v1.0.csv` 的 C11（盲测是否全新对话）与 C12（运行元数据缺失）
