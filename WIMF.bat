@echo off
title What's in My Fridge? (WIMF)
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo.
    echo ERROR: Python virtual environment not found.
    echo Please follow the setup instructions in README.md.
    echo.
    pause
    exit /b 1
)

".venv\Scripts\python.exe" main.py

echo.
pause