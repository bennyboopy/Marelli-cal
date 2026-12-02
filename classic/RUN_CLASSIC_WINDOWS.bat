@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>nul && (py -3 classic_app.py & goto :eof)
where python >nul 2>nul && (python classic_app.py & goto :eof)
echo Python 3 was not found. Install Python 3 from python.org with Tcl/Tk enabled.
pause
