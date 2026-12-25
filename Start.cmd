@echo off
cd /d "%~dp0"
setlocal
set "M5_GOOGLE_FREE_TIER_CONFIRMED=NO"
set "PE6211_DB_PATH=%LOCALAPPDATA%\PE6211\retro.db"
set "PE6211_RETRO_ID=DEMO"
if not exist ".venv\Scripts\python.exe" (
    python -m venv .venv || goto failed
)
".venv\Scripts\python.exe" -c "import streamlit; assert streamlit.__version__=='1.63.0'" >nul 2>&1
if errorlevel 1 (
    ".venv\Scripts\python.exe" -m pip install -r requirements.txt || goto failed
)
".venv\Scripts\python.exe" -m streamlit run app.py --global.developmentMode=false --server.address=127.0.0.1 --server.port=8621 --browser.gatherUsageStats=false
if errorlevel 1 goto failed
exit /b
:failed
echo Check Python 3.13, the dependency installation and port 8621.
pause
