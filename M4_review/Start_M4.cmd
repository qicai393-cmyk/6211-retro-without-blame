@echo off
setlocal
cd /d "%~dp0"
set "M4_MODE=demo"
set "M4_DEMO_DB="
if exist ".venv\Scripts\python.exe" goto install
where py >nul 2>&1
if errorlevel 1 (
  python -m venv .venv
) else (
  py -3 -m venv .venv
)
if errorlevel 1 goto failed
:install
".venv\Scripts\python.exe" -c "import streamlit; assert streamlit.__version__=='1.51.0'" >nul 2>&1
if not errorlevel 1 goto launch
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto failed
:launch
".venv\Scripts\python.exe" -m streamlit run m4_review_app.py --server.address=127.0.0.1 --server.headless=false --browser.gatherUsageStats=false
if not errorlevel 1 exit /b 0
:failed
echo Please check Python 3.12 and your connection. See README.md.
pause
exit /b 1
