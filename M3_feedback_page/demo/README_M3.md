# M3 回顾反馈提交页

本页面使用 Python 和 Streamlit，自带两个多行输入框、表单提交按钮及逐字段提示。空字符串、空格和换行组成的空白内容均不能提交。校验失败或暂存失败会保留输入文字。成功时提示“已暂存演示反馈”，随后清空输入框，方便填写下一条。

页面始终显示“演示模式，尚未写入数据库”。演示数据保存在当前 Streamlit 会话的内存中，会话结束或程序重启后可能清空。

## 本机启动

在 Windows PowerShell 中逐行运行以下命令。独立环境位于本项目的 `.venv_m3` 文件夹，直接调用它的 Python，不需要激活环境。

```powershell
Set-Location 'C:\Users\lenovo\Documents\Codex\2026-11-10\ntulearn-pe6211-agile-ai-product-development'
.\.venv_m3\Scripts\python.exe -m streamlit run .\m3_feedback_app.py --server.address 127.0.0.1 --server.port 8501 --server.headless true --browser.gatherUsageStats false
```

在浏览器打开 http://127.0.0.1:8501 。该地址用于本机访问。运行期间保持终端打开，按 Ctrl+C 停止。若提示端口被占用，可将命令中的 8501 改为 8502，并打开 http://127.0.0.1:8502 。

## 换电脑或重建独立环境

先安装 Python，再打开 PowerShell，进入存放这三个文件的文件夹，执行以下命令。

```powershell
python -m venv .venv_m3
.\.venv_m3\Scripts\python.exe -m pip install -r requirements.txt
.\.venv_m3\Scripts\python.exe -m streamlit run .\m3_feedback_app.py --server.address 127.0.0.1 --server.port 8501 --server.headless true --browser.gatherUsageStats false
```

## 三个文件的作用

- `m3_feedback_app.py` 是页面程序，负责显示表单、检查输入并临时记录反馈。
- `requirements.txt` 是依赖清单，安装它即可准备所需的 Streamlit 版本。
- `README_M3.md` 是本说明，记录启动、停止方法和演示数据的保存范围。

## 后续接入

统一 Streamlit 项目可以导入并调用 `render_feedback_page()`。正式数据保存时由 M5 对接 `save_demo_feedback` 的调用位置，保存成功后才清空输入框。当前版本使用会话内演示数据。
