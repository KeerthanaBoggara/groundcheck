@echo off
setlocal
cd /d "%~dp0"
set "PY=.venv\Scripts\python.exe"
if not exist "%PY%" (
    py -3.11 -m venv .venv || exit /b 1
)
"%PY%" -m pip install --disable-pip-version-check --quiet -r requirements.txt || exit /b 1
"%PY%" -m streamlit run app.py --server.address localhost --browser.gatherUsageStats false %*
