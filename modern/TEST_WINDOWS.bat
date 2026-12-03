@echo off
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\test-windows.ps1"
set RC=%errorlevel%
pause
exit /b %RC%
