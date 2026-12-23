@echo off
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" -B src\anotasi.py
) else (
    python -B src\anotasi.py
)
if errorlevel 1 pause
