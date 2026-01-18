#!/bin/bash

# AI Data Agent - Health Check Script (Local)

echo "🔍 Checking AI Data Agent health..."

# Check if services are running
echo "📊 Service Status:"

# Backend health
if curl -s http://localhost:8000/healthz > /dev/null 2>&1; then
    echo "✅ Backend: Running (http://localhost:8000)"
    
    # Get backend info
    if command -v jq &> /dev/null; then
        backend_info=$(curl -s http://localhost:8000/healthz | jq -r '.status // "healthy"')
        echo "   Status: $backend_info"
    fi
else
    echo "❌ Backend: Not responding"
    
    # Check if Python process is running
    if pgrep -f "uvicorn.*app.main:app" > /dev/null; then
        echo "   (Python process found but not responding)"
    else
        echo "   (No Python process found)"
    fi
fi

# Frontend health
if curl -s http://localhost:3000 > /dev/null 2>&1; then
    echo "✅ Frontend: Running (http://localhost:3000)"
else
    echo "❌ Frontend: Not responding"
    
    # Check if Node process is running
    if pgrep -f "vite.*dev" > /dev/null || pgrep -f "npm.*run.*dev" > /dev/null; then
        echo "   (Node process found but not responding)"
    else
        echo "   (No Node process found)"
    fi
fi

# Database health (SQLite)
if [ -f "./data/aidata.db" ]; then
    echo "✅ Database: SQLite file exists (./data/aidata.db)"
    
    # Check file size
    db_size=$(ls -lh ./data/aidata.db | awk '{print $5}')
    echo "   Size: $db_size"
else
    echo "⚠️  Database: SQLite file not found (will be created on first run)"
fi

# Check data directory
if [ -d "./data" ]; then
    echo "✅ Data Directory: Exists (./data)"
    file_count=$(ls -1 ./data 2>/dev/null | wc -l)
    echo "   Files: $file_count"
else
    echo "⚠️  Data Directory: Not found (will be created)"
fi

# Check environment
if [ -f ".env" ]; then
    echo "✅ Environment: .env file exists"
    
    if grep -q "your-openai-api-key-here" .env; then
        echo "   ⚠️  OpenAI API key not set"
    else
        echo "   OpenAI API key configured"
    fi
else
    echo "❌ Environment: .env file missing"
fi

echo ""
echo "🔗 Quick Links:"
echo "   Frontend:  http://localhost:3000"
echo "   Backend:   http://localhost:8000"
echo "   API Docs:  http://localhost:8000/docs"
echo ""

# Process information
echo "🔄 Running Processes:"
backend_pid=$(pgrep -f "uvicorn.*app.main:app" 2>/dev/null || echo "Not running")
frontend_pid=$(pgrep -f "vite.*dev\|npm.*run.*dev" 2>/dev/null || echo "Not running")

echo "   Backend PID:  $backend_pid"
echo "   Frontend PID: $frontend_pid"

echo ""
echo "💡 Troubleshooting:"
if [ "$backend_pid" = "Not running" ]; then
    echo "   To start backend: cd backend && source venv/bin/activate && uvicorn app.main:app --reload"
fi
if [ "$frontend_pid" = "Not running" ]; then
    echo "   To start frontend: cd frontend && npm run dev"
fi
echo "   To start both: ./start.sh"