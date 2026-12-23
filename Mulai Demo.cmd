@echo off
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" -B src\pratinjau.py
) else (
    python -B src\pratinjau.py
)
if errorlevel 1 pause
