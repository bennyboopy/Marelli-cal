@echo off
setlocal
cd /d "%~dp0"
echo MarelliCal 8GM - MPPS V18 installed-software / device discovery
echo.
echo This is READ-ONLY. It does not send commands to the MPPS interface or ECU.
echo.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\mpps-discovery-windows.ps1" -CollectAnalysisFiles
echo.
echo Upload dist\diagnostics\MPPS_V18_DISCOVERY_REPORT.json and, if created,
echo dist\diagnostics\MPPS_V18_ANALYSIS_FILES.zip for Step 4.5B transport analysis.
echo.
pause
