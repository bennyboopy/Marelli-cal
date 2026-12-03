@echo off
setlocal
echo MarelliCal
echo   1. Classic v1.8.2
echo   2. Modern v0.5.0
echo   Q. Quit
choice /c 12Q /n /m "Select a mode [1/2/Q]: "
if errorlevel 255 exit /b 1
if errorlevel 3 exit /b 0
if errorlevel 2 goto modern
if errorlevel 1 goto classic
exit /b 1

:classic
call "%~dp0classic\RUN_CLASSIC_WINDOWS.bat"
exit /b %errorlevel%

:modern
call "%~dp0modern\RUN_DEV_WINDOWS.bat"
exit /b %errorlevel%
