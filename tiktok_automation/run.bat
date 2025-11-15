@echo off
REM TikTok Automation System - Windows Quick Launcher
REM ==================================================

echo ========================================
echo TikTok Upload Automation
echo ========================================
echo.

REM Check if virtual environment exists
if exist venv\Scripts\activate.bat (
    echo Activating virtual environment...
    call venv\Scripts\activate.bat
) else (
    echo No virtual environment found.
    echo Run this to create one:
    echo   python -m venv venv
    echo   venv\Scripts\activate.bat
    echo   pip install -r requirements.txt
    echo.
)

REM Run main script
echo Starting automation...
echo.
python main.py %*

REM Keep window open if there was an error
if errorlevel 1 (
    echo.
    echo Press any key to exit...
    pause >nul
)
