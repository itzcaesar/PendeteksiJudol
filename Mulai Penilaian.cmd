@echo off
cd /d "%~dp0"
set "daftar=review"
if not exist "data\review.csv" set "daftar=test"
if exist "data\review.csv" if exist "data\test.csv" (
    choice /C 12 /M "Pilih 1 untuk data pengembangan atau 2 untuk data uji"
    if errorlevel 2 set "daftar=test"
)
if exist ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" -B penilaian\anotasi.py %daftar%
) else (
    python -B penilaian\anotasi.py %daftar%
)
if errorlevel 1 pause
