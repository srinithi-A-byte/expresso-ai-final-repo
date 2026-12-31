@echo off
setlocal
cd /d "%~dp0"
echo.
echo =============================================
echo          ESPRESSO AI WEBSITE SETUP
echo =============================================
echo.
where py >nul 2>nul
if errorlevel 1 (
  echo Python was not found. Install Python 3.11 or newer from https://www.python.org/downloads/windows/
  echo During installation, enable the option to add Python to PATH.
  pause
  exit /b 1
)
if not exist ".venv\Scripts\python.exe" (
  echo [1/4] Creating Python virtual environment...
  py -3 -m venv .venv
  if errorlevel 1 goto failed
)
echo [2/4] Installing required packages...
.venv\Scripts\python.exe -m pip install --upgrade pip
.venv\Scripts\python.exe -m pip install -r requirements.txt
if errorlevel 1 goto failed
echo [3/4] Preparing secure local admin login...
.venv\Scripts\python.exe setup_local.py
if errorlevel 1 goto failed
echo [4/4] Starting ESPRESSO AI website...
echo.
echo Website: http://127.0.0.1:5000
echo Admin:   http://127.0.0.1:5000/admin/login
echo Press Ctrl+C in this window to stop the server.
echo.
.venv\Scripts\python.exe run.py
pause
exit /b 0
:failed
echo.
echo Setup could not finish. Check the error above and try again.
pause
exit /b 1
