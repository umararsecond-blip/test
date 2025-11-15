@echo off
REM ═══════════════════════════════════════════════════════════════════════════
REM TikTok Automation Dashboard - Quick Start Script (Windows)
REM ═══════════════════════════════════════════════════════════════════════════

echo ╔══════════════════════════════════════════════════════════════════════════╗
echo ║                                                                          ║
echo ║              TikTok Automation System - Dashboard Launcher              ║
echo ║                                                                          ║
echo ╚══════════════════════════════════════════════════════════════════════════╝
echo.

REM Check if virtual environment exists
if not exist "venv" (
    echo ⚠️  Virtual environment not found. Creating...
    python -m venv venv
    echo ✅ Virtual environment created
)

REM Activate virtual environment
echo 🔄 Activating virtual environment...
call venv\Scripts\activate

REM Check if dependencies are installed
python -c "import flask" 2>nul
if errorlevel 1 (
    echo 📦 Installing dependencies...
    pip install -r requirements.txt
    echo ✅ Dependencies installed
)

REM Create necessary directories
if not exist "data" mkdir data
if not exist "logs" mkdir logs
if not exist "videos" mkdir videos
if not exist "static\css" mkdir static\css
if not exist "static\js" mkdir static\js
if not exist "templates" mkdir templates

REM Check if database exists
if not exist "data\tiktok_automation.db" (
    echo 🗄️  Initializing database...
    python -c "from database import db; print('✅ Database initialized')"
)

REM Start the dashboard
echo.
echo 🚀 Starting TikTok Automation Dashboard...
echo 📍 Dashboard will be available at: http://localhost:5000
echo.
echo Press Ctrl+C to stop
echo.

python dashboard.py
