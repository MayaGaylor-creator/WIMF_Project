
@echo off
title What's in My Fridge? (WIMF GUI)
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo.
    echo ERROR: Python virtual environment not found.
    echo Please follow the setup instructions in README.md.
    echo.
    pause
    exit /b 1
)

".venv\Scripts\python.exe" -m wimf.gui

if errorlevel 1 (
    echo.
    echo ERROR: WIMF GUI encountered a problem.
    echo.
    pause
    exit /b 1
)

exit /b 0
