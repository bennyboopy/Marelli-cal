@echo off
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\doctor-windows.ps1"
pause
exit /b %errorlevel%
