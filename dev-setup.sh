#!/bin/bash

# AI Data Agent - Development Setup Script (Local, No Docker)

set -e

echo "🛠️  Setting up AI Data Agent for local development..."

# Check if required tools are installed
echo "🔍 Checking prerequisites..."

# Check Python version
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is required but not installed."
    echo "   Please install Python 3.11+ from https://python.org"
    exit 1
fi

if ! python3 --version | grep -q "3.1[1-9]\|3.[2-9]"; then
    echo "⚠️  Python 3.11+ recommended. Current version:"
    python3 --version
    echo "   Consider upgrading for best compatibility"
fi

# Check Node.js version
if ! command -v node &> /dev/null; then
    echo "❌ Node.js is required but not installed."
    echo "   Please install Node.js 18+ from https://nodejs.org"
    exit 1
fi

if ! node --version | grep -q "v1[8-9]\|v[2-9][0-9]"; then
    echo "⚠️  Node.js 18+ recommended. Current version:"
    node --version
    echo "   Consider upgrading for best compatibility"
fi

# Check npm
if ! command -v npm &> /dev/null; then
    echo "❌ npm is required but not installed."
    echo "   Please install npm (usually comes with Node.js)"
    exit 1
fi

echo "✅ Prerequisites check passed!"

# Setup backend
echo "🐍 Setting up Python backend..."
cd backend

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "   Creating Python virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "   Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "   Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo "   Installing Python dependencies..."
pip install -e ".[dev]"

echo "✅ Backend setup complete!"
cd ..

# Setup frontend
echo "📦 Setting up Node.js frontend..."
cd frontend

# Install dependencies
echo "   Installing Node.js dependencies..."
npm install --legacy-peer-deps

echo "✅ Frontend setup complete!"
cd ..

# Setup environment
if [ ! -f .env ]; then
    echo "📝 Creating .env file..."
    cp .env.example .env
    echo "⚠️  Please edit .env with your OpenAI API key"
    echo "   Get your API key from: https://platform.openai.com/api-keys"
fi

# Create data directory
echo "📁 Creating data directory..."
mkdir -p data

# Create logs directory
mkdir -p logs

echo ""
echo "🎉 Development setup complete!"
echo ""
echo "📝 Next steps:"
echo "   1. Edit .env file with your OpenAI API key"
echo "   2. Run: ./start.sh (or make dev for manual control)"
echo ""
echo "🚀 Available commands:"
echo "   ./start.sh       - Start both servers automatically"
echo "   make dev         - Start servers in separate terminals"
echo "   make dev-backend - Start only backend"
echo "   make dev-frontend- Start only frontend"
echo "   make test        - Run tests"
echo "   make lint        - Lint code"
echo ""
echo "🔗 URLs (after starting):"
echo "   Frontend:  http://localhost:3000"
echo "   Backend:   http://localhost:8000"
echo "   API Docs:  http://localhost:8000/docs"
echo ""