@echo off
echo ============================================================
echo    SentimentScope - NLP Sentiment Analysis Tool
echo    One-Click Setup and Run Script
echo ============================================================
echo.

:: Check if venv exists
if exist "venv\Scripts\python.exe" (
    echo [OK] Virtual environment found.
    goto :run
)

:: Check for Python 3.10+
where python3 >nul 2>&1
if %errorlevel% equ 0 (
    set PYTHON_CMD=python3
    goto :setup
)

where python >nul 2>&1
if %errorlevel% equ 0 (
    python --version 2>&1 | findstr /R "3\." >nul
    if %errorlevel% equ 0 (
        set PYTHON_CMD=python
        goto :setup
    )
)

echo [ERROR] Python 3.10+ is not installed or not in PATH.
echo Please install Python 3.10+ from https://python.org
echo Make sure to check "Add Python to PATH" during installation.
pause
exit /b 1

:setup
echo [1/3] Creating virtual environment...
%PYTHON_CMD% -m venv venv
echo       Virtual environment created.

echo.
echo [2/3] Installing dependencies...
.\venv\Scripts\pip.exe install -r requirements.txt
echo       Dependencies installed.

:run
echo.
echo [3/3] Launching SentimentScope...
echo.
.\venv\Scripts\python.exe main.py

pause
