@echo off
cd /d "%~dp0"
python build_windows.py
if errorlevel 1 echo BUILD FAILED. See the error above.
pause
