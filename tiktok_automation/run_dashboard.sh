#!/bin/bash

# ═══════════════════════════════════════════════════════════════════════════
# TikTok Automation Dashboard - Quick Start Script
# ═══════════════════════════════════════════════════════════════════════════

echo "╔══════════════════════════════════════════════════════════════════════════╗"
echo "║                                                                          ║"
echo "║              TikTok Automation System - Dashboard Launcher              ║"
echo "║                                                                          ║"
echo "╚══════════════════════════════════════════════════════════════════════════╝"
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "⚠️  Virtual environment not found. Creating..."
    python3 -m venv venv
    echo "✅ Virtual environment created"
fi

# Activate virtual environment
echo "🔄 Activating virtual environment..."
source venv/bin/activate

# Check if dependencies are installed
if ! python -c "import flask" 2>/dev/null; then
    echo "📦 Installing dependencies..."
    pip install -r requirements.txt
    echo "✅ Dependencies installed"
fi

# Create necessary directories
mkdir -p data logs videos static/css static/js templates

# Check if database exists
if [ ! -f "data/tiktok_automation.db" ]; then
    echo "🗄️  Initializing database..."
    python3 -c "from database import db; print('✅ Database initialized')"
fi

# Start the dashboard
echo ""
echo "🚀 Starting TikTok Automation Dashboard..."
echo "📍 Dashboard will be available at: http://localhost:5000"
echo ""
echo "Press Ctrl+C to stop"
echo ""

python3 dashboard.py
