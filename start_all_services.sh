#!/bin/bash

echo "🚀 JeevanDhara-Main Project - All Services Startup"
echo "=================================================="

echo ""
echo "🔍 Checking prerequisites..."

# Check if we're in the right directory
if [ ! -d "blood-prediction-system" ]; then
    echo "❌ Please run this script from the JeevanDhara-main root directory"
    exit 1
fi

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo "⚠️ .env file not found. Creating basic .env file..."
    cat > .env << EOF
# JeevanDhara Environment Variables
ENVIRONMENT=development
ALLOW_ALL_ORIGINS=0
GOOGLE_MAPS_API_KEY=your_api_key_here
EOF
    echo "✅ Created .env file. Please configure your API keys."
fi

# Check if virtual environment exists
if [ ! -d "backend/venv" ]; then
    echo "⚠️ Backend virtual environment not found."
    echo "   Please run: cd backend && python3 -m venv venv"
    exit 1
fi

# Check if frontend dependencies are installed
if [ ! -d "frontend/node_modules" ]; then
    echo "⚠️ Frontend dependencies not installed."
    echo "   Please run: cd frontend && npm install"
    exit 1
fi

echo "✅ All prerequisites met!"
echo ""

echo "🎯 Starting All JeevanDhara Services..."
echo "========================================="

# Function to cleanup background processes
cleanup() {
    echo ""
    echo "🛑 Stopping all services..."
    kill $ML_PID $BACKEND_PID $FRONTEND_PID 2>/dev/null
    echo "🎯 All services stopped"
    exit 0
}

# Set up signal handlers
trap cleanup SIGINT SIGTERM

# Start ML API Server
echo "🚀 Starting ML API Server..."
cd blood-prediction-system
python3 start_api_server.py &
ML_PID=$!
cd ..
sleep 3

# Start Backend API Server
echo "🔧 Starting Backend API Server..."
cd backend
source venv/bin/activate
uvicorn app:app --reload --host 0.0.0.0 --port 8001 &
BACKEND_PID=$!
cd ..
sleep 3

# Start Frontend Development Server
echo "⚛️ Starting Frontend Development Server..."
cd frontend
npm run dev &
FRONTEND_PID=$!
cd ..
sleep 3

echo ""
echo "🎉 All Services Started Successfully!"
echo "========================================="
echo "📋 Service Status:"
echo "   🔬 ML API:        http://localhost:8000"
echo "   📚 ML Docs:       http://localhost:8000/docs"
echo "   🔧 Backend API:   http://localhost:8001"
echo "   ⚛️ Frontend:      http://localhost:5173"
echo ""
echo "🔴 Press Ctrl+C to stop all services"
echo "========================================="

# Wait for all processes
wait
