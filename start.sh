#!/bin/bash

# AI Data Agent - Local Start Script (No Docker Required)

set -e

echo "🚀 Starting AI Data Agent locally..."

# Check if .env exists
if [ ! -f .env ]; then
    echo "📝 Creating .env file from template..."
    cp .env.example .env
    echo "⚠️  Please edit .env file with your OpenAI API key before continuing"
    echo "   You can get an API key from: https://platform.openai.com/api-keys"
    echo ""
    read -p "Press Enter after you've added your OpenAI API key to .env..."
fi

# Check if OpenAI API key is set
if grep -q "your-openai-api-key-here" .env; then
    echo "❌ Please set your OpenAI API key in .env file"
    echo "   Edit the OPENAI_API_KEY line with your actual API key"
    exit 1
fi

# Create data directory
mkdir -p data

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is required but not installed."
    exit 1
fi

# Check Node.js
if ! command -v node &> /dev/null; then
    echo "❌ Node.js is required but not installed."
    exit 1
fi

# Setup backend if needed
if [ ! -d "backend/venv" ]; then
    echo "🐍 Setting up Python backend..."
    cd backend
    python3 -m venv venv
    source venv/bin/activate
    pip install -e ".[dev]"
    cd ..
fi

# Setup frontend if needed
if [ ! -d "frontend/node_modules" ]; then
    echo "📦 Setting up Node.js frontend..."
    cd frontend
    npm install --legacy-peer-deps
    cd ..
fi

echo "🚀 Starting backend server..."
# Use the virtual environment python directly
backend/venv/bin/python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload --app-dir backend &
BACKEND_PID=$!

echo "⏳ Waiting for backend to start..."
sleep 5

# Check if backend is ready
echo "� Checkoing backend health..."
for i in {1..30}; do
    if curl -s http://localhost:8000/healthz > /dev/null 2>&1; then
        echo "✅ Backend is ready!"
        break
    fi
    if [ $i -eq 30 ]; then
        echo "❌ Backend failed to start."
        kill $BACKEND_PID 2>/dev/null || true
        exit 1
    fi
    sleep 2
done

echo "🚀 Starting frontend server..."
cd frontend
npm run dev &
FRONTEND_PID=$!
cd ..

echo "⏳ Waiting for frontend to start..."
sleep 5

echo ""
echo "🎉 AI Data Agent is now running locally!"
echo ""
echo "📱 Frontend:  http://localhost:3000"
echo "🔧 Backend:   http://localhost:8000"
echo "📚 API Docs:  http://localhost:8000/docs"
echo ""
echo "🧪 To test the system:"
echo "   python test_system.py"
echo ""
echo "🛑 To stop, press Ctrl+C or run:"
echo "   kill $BACKEND_PID $FRONTEND_PID"
echo ""

# Function to cleanup on exit
cleanup() {
    echo ""
    echo "🛑 Stopping servers..."
    kill $BACKEND_PID 2>/dev/null || true
    kill $FRONTEND_PID 2>/dev/null || true
    exit 0
}

# Trap Ctrl+C
trap cleanup INT

# Wait for user to stop
echo "Press Ctrl+C to stop the servers..."
wait