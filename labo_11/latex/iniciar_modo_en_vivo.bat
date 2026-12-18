@echo off
cd /d "%~dp0"
if exist "..\.venv\Scripts\python.exe" (
    "..\.venv\Scripts\python.exe" watch_live.py
) else (
    python watch_live.py
)
pause
