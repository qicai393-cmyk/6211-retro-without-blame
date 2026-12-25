# M3 反馈提交页

M3 检查「发生了什么」和「有什么影响」，再通过 M5 的共享 SQLite 数据库保存。保存成功后页面显示反馈编号并清空表单。原型请使用模拟反馈。

## 本地启动

在共享项目根目录（同时有 `M3_feedback_page` 和 `M5_backend` 的目录）运行：

```bash
python -m pip install -r M3_feedback_page/requirements.txt
python -m streamlit run M3_feedback_page/m3_feedback_app.py
```

安装一次依赖后，日常只运行第二行。在本机已有 M3 虚拟环境时，可以直接运行：

```bash
../M3_feedback_page/.venv/bin/python -m streamlit run M3_feedback_page/m3_feedback_app.py
```

独立开发默认使用项目内的 `data/retro.db` 和 `R01`。联调时把 `RETRO_DB_PATH` 和 `RETRO_ID` 设成组内约定的数据库路径和轮次编号。把终端显示的网址复制到浏览器即可打开。

## 和其他页面接起来

统一入口可以把已经打开的 M5 存储和当前轮次传给 M3：

```python
from M3_feedback_page.m3_feedback_app import render_feedback_page

render_feedback_page(repository, current_retro_id)
```

M3 把「发生了什么」传入 M5 的 `observation`，使用返回的 `id` 显示反馈编号。主持人页用同一个数据库和轮次，通过 `repository.list_submission_records(current_retro_id)` 核对原文和编号。

同一个页面会话里，失败后保持原文再次提交时会沿用原 `request_id`。一条反馈保存成功后，下一次提交会产生新的请求编号。修改正文后重新提交也按新反馈处理。

独立入口打开待升级的旧库时，会先在同一目录生成 `*.pre-upgrade-*.db` 备份。团队统一入口也应先备份旧库再打开。旧记录的 `submitted_time` 保留为 `NULL`，新记录由 M5 写入 UTC 时间。数据库和备份留在本地。

## 这几个文件分别做什么

| 文件 | 通俗解释 |
| --- | --- |
| `m3_feedback_app.py` | 页面的主体：显示文字和输入框，检查必填内容，调用 M5 保存并显示结果。 |
| `requirements.txt` | 依赖清单：告诉 Python 需要安装哪个版本的 Streamlit。 |
| `README_M3.md` | 使用说明：记录如何安装、启动、打开页面和停止程序。 |
| `M3页面说明.md` | 已确认的中英文页面设计说明，供对照参考。 |
| `M3_UI样式规范.md` | 可直接发给组员的颜色、字体、字号和圆角规范，末尾附可复制的简短说明。 |
| `assets/m3_styles.css` | 桌面网页的外观：双栏表单、圆角、细边框、间距和浏览器窗口适配。 |
| `assets/team_discussion.svg` | 三位团队成员围桌讨论的细线插图，放大后仍然清楚。 |
| `assets/conversation_mark.svg`、`assets/growth_sprout.svg` | 顶部的对话标记和表单里的小叶子装饰。 |
| `assets/M3_Desktop_Web.svg` | 当前桌面网页的矢量源文件，画板尺寸为 1440 × 1100px。 |
| `assets/M3_English_Primary.svg` | 上一版英文优先的纵向排版矢量源文件，保留作对照。 |
| `assets/fonts/InterVariable.woff2` | 随项目保存的 Inter 英文字体，运行页无需联网下载字体。 |

`.venv` 是 Python 的项目独立环境文件夹。

## 本次视觉优化与 Pixso 设计稿

当前以桌面网页画板 **M3 Feedback - Desktop Web** 为准，尺寸为 **1440 × 1100px**，位于同一个 Pixso 文件中较早版本的右侧。网页高度随内容自然延伸：

[打开桌面网页版 Pixso 设计稿](https://pixso.net/app/design/csUCaLj10wp761vg55CIrA?showQuickFrame=true&new=1&icon_type=1&page-id=0%3A1&item-id=2%3A321)

运行页使用同一视觉方向：保留深绿色 `#166552`，搭配奶白背景、浅鼠尾草绿和少量暖黄色；加入围桌讨论线稿、对话标记和叶子装饰。表单卡片为 26px 圆角，输入框为 16px 圆角，按钮为 15px 圆角。

已在 1440px 和 1280px 宽的桌面浏览器视口中检查实际页面：两个输入框左右并排，无横向溢出。内容区最大 1120px，提交按钮为 240px 宽并靠右。

英文主标题为 40px，中文副标题为 16px；英文标签为 18px，中文标签为 13px。按钮、示例、必填提醒、保存结果和底部注释均为英文在前、中文在后。英文字体为 Inter，中文在 Mac 上回退为苹方，在 Windows 上回退为微软雅黑。

初版 Pixso 方案由已登录的 Pixso 网页 AI 生成。本次桌面网页画板通过矢量导入和普通字体替换完成，无需使用 AI 生成额度。电脑里已配置并启用了 `pixso_mcp`，但当前会话没有加载其工具，直接连接返回未授权（HTTP 401），因此本次没有通过 MCP 操作设计稿。

如果后续要使用 MCP：在 Codex 的设置中打开“插件 / MCP”，找到已有的 Pixso 服务，点击“连接 / 认证”，完成 Pixso 授权，再刷新连接。之后可用上面的画板链接继续编辑。无需在聊天中提供密码或访问令牌。接入步骤参考 [Pixso 官方说明](https://pixso.net/help/en/guide/104/1760931769946614/)。

表单与状态处理参考：[Streamlit 表单文档](https://docs.streamlit.io/develop/api-reference/execution-flow/st.form)、[会话状态文档](https://docs.streamlit.io/develop/api-reference/caching-and-state/st.session_state)。
