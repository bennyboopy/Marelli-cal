@echo off
cd /d "%~dp0"
if "%~1"=="" (
  echo Drag a 2 MiB MM8GMC BIN onto this file, or pass the BIN path as argument 1.
  pause
  exit /b 2
)
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\probe-mm8gmc-windows.ps1" -Bin "%~1"
set RC=%errorlevel%
pause
exit /b %RC%
