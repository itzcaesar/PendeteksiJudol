@echo off
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" -B menu.py
) else (
    python -B menu.py
)
if errorlevel 1 pause
