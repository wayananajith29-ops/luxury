@echo off
cd /d "%~dp0"
echo Downloading Creative Commons destination photographs into assets\images...
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0download-photos.ps1"
echo.
echo Reload the website after the downloads finish.
pause
