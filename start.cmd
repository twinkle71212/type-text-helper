@echo off
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 goto use_python
py -3 "%~dp0app.py"
if errorlevel 1 pause
exit /b
:use_python
where python >nul 2>nul
if errorlevel 1 goto missing
python "%~dp0app.py"
if errorlevel 1 pause
exit /b
:missing
echo Python 3.10+ is required. Install Python from https://www.python.org/downloads/windows/
echo Or use the portable Windows release of TypeTextHelper.exe.
pause
