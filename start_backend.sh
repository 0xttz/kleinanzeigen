#!/bin/bash

echo "🚀 Starting Kleinanzeigen Lowball Bot Backend..."

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies
echo "📥 Installing Python dependencies..."
pip install -r requirements.txt

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "⚠️  .env file not found! Copying from .env.example..."
    cp .env.example .env
    echo "⚠️  Please edit .env and add your Anthropic API key!"
    exit 1
fi

# Start the backend
echo "✅ Starting FastAPI backend..."
python -m uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
