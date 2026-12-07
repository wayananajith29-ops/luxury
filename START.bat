@echo off
cd /d "%~dp0"
where py >nul 2>nul
if not errorlevel 1 (
  start "King's Way Server" cmd /k py -3 server.py
  timeout /t 2 /nobreak >nul
  start "" http://127.0.0.1:8000
  exit /b
)
where python >nul 2>nul
if not errorlevel 1 (
  start "King's Way Server" cmd /k python server.py
  timeout /t 2 /nobreak >nul
  start "" http://127.0.0.1:8000
  exit /b
)
echo Python is not installed. Opening static preview instead.
start "" index.html
