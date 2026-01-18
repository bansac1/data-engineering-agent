#!/bin/bash
# Test script to verify the running system works.

echo "🧪 Testing running AI Data Agent system..."
echo

# Test backend
echo "Testing backend..."
if curl -s -f http://localhost:8000/docs > /dev/null; then
    echo "✅ Backend is running and responding"
    backend_ok=true
else
    echo "❌ Backend is not responding"
    backend_ok=false
fi

# Test frontend
echo "Testing frontend..."
if curl -s -f http://localhost:3000 > /dev/null; then
    echo "✅ Frontend is running and responding"
    frontend_ok=true
else
    echo "❌ Frontend is not responding"
    frontend_ok=false
fi

echo

if [ "$backend_ok" = true ] && [ "$frontend_ok" = true ]; then
    echo "🎉 System is running successfully!"
    echo
    echo "📱 Frontend:  http://localhost:3000"
    echo "🔧 Backend:   http://localhost:8000"
    echo "📚 API Docs:  http://localhost:8000/docs"
    echo
    echo "✨ You can now use the AI Data Agent!"
    exit 0
else
    echo "💥 Some services are not working properly."
    exit 1
fi