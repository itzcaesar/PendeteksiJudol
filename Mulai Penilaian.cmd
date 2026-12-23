@echo off
cd /d "%~dp0"
python -B src\anotasi.py
if errorlevel 1 pause
