# M6 测试运行记录 v1.0（两轮原始输出与元数据）

本文件记录两轮分组测试的可核查信息。测试日期与被测模型/版本未在运行当时留存，由测试者于 2026-12-17 复核时补填（日期 2026-12-17，模型 GPT-6 Luna），属事后补记、非运行当时自动记录。latency 与盲测对话状态仍未记录，不作推测。

## 两轮基本信息

| 项目 | 调优轮（tuning） | 盲测轮（blind） |
|---|---|---|
| Prompt 版本 | v1.0（`prompt_grouping_v1.0.txt`） | v1.0（与调优轮同一版本，未修改） |
| 数据集 | `feedback_tuning_FB01_FB15.json`（FB01–FB15，15 条） | `feedback_blind_test_FB16_FB21.json`（FB16–FB21，6 条） |
| 原始输出 | `tuning_output_raw.json` | `blind_output_raw.json`（单独另存） |
| 被测模型/版本 | GPT-6 Luna（测试者 2026-12-17 补填） | GPT-6 Luna（测试者 2026-12-17 补填） |
| 测试日期 | 2026-12-17（测试者补填） | 2026-12-17（测试者补填） |
| latency_ms | 未记录 | 未记录 |
| 是否全新对话 | 不适用 | 未记录（无法从材料验证，待测试者确认） |

## 原始输出文件校验（SHA-256）

| 文件 | SHA-256 |
|---|---|
| `prompt_grouping_v1.0.txt` | `baf001c929c3b49a787298b7175fa5de10345a281b0b9634435eabe89fae6fdf` |
| `feedback_tuning_FB01_FB15.json` | `0f17435a508e9d2b9d276a07bb5bb46cc8dd57fe03d69ef4cd2e99576cdfc80f` |
| `feedback_blind_test_FB16_FB21.json` | `7db4244490b579200b48323be26842b876899deb41e6546b7990bb1b0103cbcb` |
| `tuning_output_raw.json` | `59c5ad3bdb740e59e43e9166014ee977ba32cb556559a59aa06049626f93a7ee` |
| `blind_output_raw.json` | `84a049fa2ea56160435c7561ef20a3a3b7955fbdf28405c71c58ea8290ccecde` |
| `validate_grouping_v1.0.py` | `d70cbf997551ffe245e94e44949be56451426e0b1edfd566dc6ff1d17367302f` |
| `run_validation.py` | `774fda9039a3d18b9dbccb67e5dd23d34be72452600be0004eadffb35dbad81c` |

校验值于 2026-12-17 对当前归档文件计算，用于确认后续文件未被改动。

## v1.1 对照测试（2026-12-18，非盲测）

- 测试者用 `prompt_grouping_v1.1.txt` 在已消费的盲测集 FB16–FB21 上重跑，输出另存 `blind_output_v1.1_control.json`；v1.0 的 `blind_output_raw.json` 原样保留、未覆盖。
- 性质：**对照/回归测试，非盲测**。FB16–FB21 已被 v1.0 用于发现 C08/C09/C10，v1.1 规则依这三条而改；复用只能验证修复是否体现，不能证明泛化或充当盲测证据。
- 结构校验：warnings=NONE，6 个 ID 各一次、全 pending、sub_point ID 子集、标题词数 `[3,4,3,3,3]`、无身份串/调优 ID/调优特征语句混入；详见 `validation_report_v1.1_control.txt`。
- 逐条判定：C08/C09/C10 均判定已修复（待人工确认），证据与原文/两版摘要对照见 `v1.1_control_review_v1.0.md`；error log 对应 C08/C09/C10 状态更新与新增 C14。
- 未覆盖：C03–C07（调优集）未验证；C11 对话历史仍不可证；是否确用 v1.1 prompt、是否全新对话无法从文件本身证明。
- 模型/日期：沿用测试者补填的 GPT-6 Luna；对照文件由测试者于 2026-12-18 08:58（文件时间戳）保存。

新增文件 SHA-256（本地原始字节，含 CRLF 行尾）：

| 文件 | SHA-256（本地原始） | SHA-256（LF 归一化，等于 GitHub 副本） |
|---|---|---|
| `blind_output_v1.1_control.json` | `565e5c67fd395b34f477cd8910c6d0fe0b3fa03e92925263c86f71c41e3f1217` | `81926b55405a4507d93f9e4403eef08794c48ffb022dfbc440d34c84fdb7ffe0` |
| `validation_report_v1.1_control.txt` | `000330302714713298ea35c9e8a694398c845848e9bf0ce3dc3b24b14f1d7f66` | 见 GitHub 副本（git 提交时按 LF 归一化） |
| `v1.1_control_review_v1.0.md` | `bbf16468b97cb932f6fddfe602a1321bb3ef68b5426e382ac539adb6b588c4f0` | 见 GitHub 副本（git 提交时按 LF 归一化） |

说明：git 在提交时把 CRLF 归一化为 LF，因此 GitHub 上文本文件按原始字节算的 SHA-256 会与上表“本地原始”列不同；已核对 `blind_output_v1.1_control.json` 的 LF 归一化哈希与 GitHub 副本一致，内容无差异。上面“两轮基本信息”表的 7 个校验值同为本地原始字节，核验 GitHub 副本时请按 LF 归一化后比对。

## 盲测原始输出独立性与污染检查（2026-12-17）

- `blind_output_raw.json` 为单独文件，与 `tuning_output_raw.json` 分开保存。
- 出现的反馈 ID 仅为 FB16、FB17、FB18、FB19、FB20、FB21；与调优输出无任何重叠 ID。
- 未出现调优轮特征内容：`Missing or unclear setup information`、`coexisting_view_not_adjudicated`、`Staging Environment`、`scope realignment`、FB15 的 `Alex` / `12 May` 身份串，均未检出。
- 盲测是否在全新对话中完成、是否未提供调优输出/标签/预期分组：无法从文件内容验证，仍需测试者确认（见 M6_test_summary_v1.0.md 第 1 节与 error_log C11）。

## 校验器重跑（2026-12-17）

调用未改动的 `validate_grouping_v1.0.py`，由 `run_validation.py` 执行，结果写入 `validation_report_tuning_v1.0.txt` 与 `validation_report_blind_v1.0.txt`。两轮 warnings 均为 NONE，结构检查全部通过；详细数值见 `error_log_v1.0.csv` 的 C02。校验器仅做结构检查，不判语义正确性。

## 待测试者补全

1. ~~两轮的测试日期与被测模型/版本~~：已由测试者于 2026-12-17 补填（日期 2026-12-17，模型 GPT-6 Luna），见本表及 M6_test_summary_v1.0.md 第 1 节。
2. 盲测是否全新对话的确认（仍未补）。
3. 如需 latency_ms，补填运行耗时；未留存则保留空白。
