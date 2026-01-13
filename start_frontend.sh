#!/bin/bash

echo "🎨 Starting Kleinanzeigen Lowball Bot Frontend..."

cd frontend

# Check if node_modules exists
if [ ! -d "node_modules" ]; then
    echo "📦 Installing npm dependencies..."
    npm install
fi

# Start the frontend
echo "✅ Starting Vite dev server..."
npm run dev
