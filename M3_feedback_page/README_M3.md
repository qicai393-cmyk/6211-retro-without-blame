# M3 反馈提交页：启动说明

这是 Retro Without Blame 的中英文反馈提交演示页，使用 Python 和 Streamlit。当前版本面向电脑浏览器中的桌面网页，采用英文优先：英文在前、字号较大，中文在后作为辅助说明。

页面明确显示“演示模式，尚未写入数据库”。填写内容只暂存在当前浏览器会话对应的程序内存中，不写入数据库或数据文件。刷新页面、关闭会话或停止程序后，内容可能丢失，请使用虚构的演示内容。

## 在你的 Mac 上启动

电脑已检查：macOS 14.5、Apple Silicon、Python 3.12.4。Streamlit 1.68.0 已安装到项目独立环境 `.venv`，依赖未安装到系统 Python 中。

打开 Mac 的“终端”，依次复制下面两行，每行粘贴后按回车：

```bash
cd "/Users/cassssssssie/Desktop/6211/6211小组/M3_feedback_page"
.venv/bin/python -m streamlit run m3_feedback_app.py --server.address 127.0.0.1 --server.port 8501 --server.headless true --browser.gatherUsageStats false
```

看到终端打印访问地址后，保持终端窗口打开，在浏览器地址栏输入：

[http://127.0.0.1:8501](http://127.0.0.1:8501)

这是本机地址，只供这台电脑访问。启动命令不会自动打开浏览器，手动点击上面的链接即可。看到页面后，填写两个输入框，再点击“提交反馈 / Submit Feedback”。

不需要先激活环境，也不需要双击 Python 文件。启动命令中的 `.venv/bin/python` 已经指定了这个项目自己的 Python。

## 首次安装或重建环境

当前项目的环境已安装好，日常启动不必重复安装。如果以后换电脑，或 `.venv` 文件夹不存在，在终端依次执行：

```bash
cd "/Users/cassssssssie/Desktop/6211/6211小组/M3_feedback_page"
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run m3_feedback_app.py --server.address 127.0.0.1 --server.port 8501 --server.headless true --browser.gatherUsageStats false
```

安装依赖时需要联网。如果换了文件夹，请把第一行替换成新的文件夹地址。

## 停止程序或处理端口占用

- 停止：切回运行程序的终端，同时按 `Control + C`。
- 提示 `Port 8501 is already in use`：先尝试打开上面的地址。如果是这个页面，说明程序已经在运行。
- 如果该地址是其他程序，保持它运行，给本项目换一个端口：

```bash
.venv/bin/python -m streamlit run m3_feedback_app.py --server.address 127.0.0.1 --server.port 8502 --server.headless true --browser.gatherUsageStats false
```

此时打开 [http://127.0.0.1:8502](http://127.0.0.1:8502)。执行命令前，仍需先进入项目文件夹。

## 页面行为

- 使用 Streamlit 自带表单，只有两个多行输入框。
- 两个框都必填。空白、只有空格或换行都不能提交，提醒会显示在没填的框下方。
- 检查未通过或暂存失败时，当前页面里的文字会保留，可以继续修改、再次提交。
- 成功时只显示“已暂存演示反馈 / Demo feedback has been temporarily stored.”，随后清空输入框，方便填写下一条。
- 不连接数据库，不调用 AI，也不向其他人发送反馈。
- 表单最下方保留中英文注释：“请勿填入姓名或能识别同事的信息”。

“失败时保留文字”指当前页面内的重试，不代表已经保存了草稿；刷新或关闭页面前，请自行保留需要的演示文字。

## 本次运行与检查结果

- 已使用项目 `.venv` 启动，实际访问地址为 [http://127.0.0.1:8501](http://127.0.0.1:8501)。
- 已在浏览器打开页面，检查中英文显示、空白字段提醒、“已暂存演示反馈”提示及最下方注释。
- 已用 Streamlit 自带的 AppTest 检查：空白、只有空格或换行、单个字段漏填、成功暂存后清空输入框、不同会话之间的数据隔离。
- 已在测试中模拟暂存失败，确认两个输入框的原文保留，之后重试可以成功。

## 这几个文件分别做什么

| 文件 | 通俗解释 |
| --- | --- |
| `m3_feedback_app.py` | 页面的主体：显示文字和输入框，检查必填内容，暂存演示反馈，显示结果提示。 |
| `requirements.txt` | 依赖清单：告诉 Python 需要安装哪个版本的 Streamlit。 |
| `README_M3.md` | 使用说明：记录如何安装、启动、打开页面和停止程序。 |
| `M3页面说明.md` | 已确认的中英文页面设计说明，供对照参考；演示模式的成功提示以本次要求为准。 |
| `M3_UI样式规范.md` | 可直接发给组员的颜色、字体、字号和圆角规范，末尾附可复制的简短说明。 |
| `assets/m3_styles.css` | 桌面网页的外观：双栏表单、圆角、细边框、间距和浏览器窗口适配。 |
| `assets/team_discussion.svg` | 三位团队成员围桌讨论的细线插图，放大后仍然清楚。 |
| `assets/conversation_mark.svg`、`assets/growth_sprout.svg` | 顶部的对话标记和表单里的小叶子装饰。 |
| `assets/M3_Desktop_Web.svg` | 当前桌面网页的矢量源文件，画板尺寸为 1440 × 1100px。 |
| `assets/M3_English_Primary.svg` | 上一版英文优先的纵向排版矢量源文件，保留作对照。 |
| `assets/fonts/InterVariable.woff2` | 随项目保存的 Inter 英文字体，运行页无需联网下载字体。 |

`.venv` 是自动生成的项目独立环境文件夹；`.streamlit/config.toml` 设置奶白背景、深绿色按钮和基础圆角；`.gitignore` 用来避免把环境和临时文件加入 Git。

## 本次视觉优化与 Pixso 设计稿

当前以桌面网页画板 **M3 Feedback - Desktop Web** 为准，尺寸为 **1440 × 1100px**，位于同一个 Pixso 文件中较早版本的右侧。网页高度随内容自然延伸：

[打开桌面网页版 Pixso 设计稿](https://pixso.net/app/design/csUCaLj10wp761vg55CIrA?showQuickFrame=true&new=1&icon_type=1&page-id=0%3A1&item-id=2%3A321)

运行页使用同一视觉方向：保留深绿色 `#166552`，搭配奶白背景、浅鼠尾草绿和少量暖黄色；加入围桌讨论线稿、对话标记和叶子装饰。表单卡片为 26px 圆角，输入框为 16px 圆角，按钮为 15px 圆角。

已在 1440px 和 1280px 宽的桌面浏览器视口中检查实际页面：两个输入框左右并排，无横向溢出。内容区最大 1120px，提交按钮为 240px 宽并靠右。原有必填检查、失败保留原文和演示暂存检查均通过。启动命令和依赖不变。

英文主标题为 40px，中文副标题为 16px；英文标签为 18px，中文标签为 13px。按钮、示例、必填提醒、暂存结果和底部注释均为英文在前、中文在后。英文字体为 Inter，中文在 Mac 上回退为苹方，在 Windows 上回退为微软雅黑。完整规范见 [M3_UI样式规范.md](M3_UI样式规范.md)。

初版 Pixso 方案由已登录的 Pixso 网页 AI 生成。本次桌面网页画板通过矢量导入和普通字体替换完成，无需使用 AI 生成额度。电脑里已配置并启用了 `pixso_mcp`，但当前会话没有加载其工具，直接连接返回未授权（HTTP 401），因此本次没有通过 MCP 操作设计稿。

如果后续要使用 MCP：在 Codex 的设置中打开“插件 / MCP”，找到已有的 Pixso 服务，点击“连接 / 认证”，完成 Pixso 授权，再刷新连接。之后可用上面的画板链接继续编辑。无需在聊天中提供密码或访问令牌。接入步骤参考 [Pixso 官方说明](https://pixso.net/help/en/guide/104/1760931769946614/)。

表单与状态处理参考：[Streamlit 表单文档](https://docs.streamlit.io/develop/api-reference/execution-flow/st.form)、[会话状态文档](https://docs.streamlit.io/develop/api-reference/caching-and-state/st.session_state)。
