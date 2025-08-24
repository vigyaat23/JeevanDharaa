@echo off
echo 🚀 JeevanDhara-Main Project - All Services Startup
echo ==================================================

echo.
echo 🔍 Checking prerequisites...

REM Check if we're in the right directory
if not exist "blood-prediction-system" (
    echo ❌ Please run this script from the JeevanDhara-main root directory
    pause
    exit /b 1
)

REM Check if .env file exists
if not exist ".env" (
    echo ⚠️ .env file not found. Creating basic .env file...
    echo # JeevanDhara Environment Variables > .env
    echo ENVIRONMENT=development >> .env
    echo ALLOW_ALL_ORIGINS=0 >> .env
    echo GOOGLE_MAPS_API_KEY=your_api_key_here >> .env
    echo ✅ Created .env file. Please configure your API keys.
)

REM Check if virtual environment exists
if not exist "backend\venv" (
    echo ⚠️ Backend virtual environment not found.
    echo    Please run: cd backend ^&^& python -m venv venv
    pause
    exit /b 1
)

REM Check if frontend dependencies are installed
if not exist "frontend\node_modules" (
    echo ⚠️ Frontend dependencies not installed.
    echo    Please run: cd frontend ^&^& npm install
    pause
    exit /b 1
)

echo ✅ All prerequisites met!
echo.

echo 🎯 Starting All JeevanDhara Services...
echo ==========================================

REM Start ML API Server
echo 🚀 Starting ML API Server...
start "ML API Server" cmd /k "cd blood-prediction-system && python start_api_server.py"
timeout /t 3 /nobreak >nul

REM Start Backend API Server
echo 🔧 Starting Backend API Server...
start "Backend API Server" cmd /k "cd backend && venv\Scripts\activate && uvicorn app:app --reload --host 0.0.0.0 --port 8001"
timeout /t 3 /nobreak >nul

REM Start Frontend Development Server
echo ⚛️ Starting Frontend Development Server...
start "Frontend Dev Server" cmd /k "cd frontend && npm run dev"
timeout /t 3 /nobreak >nul

echo.
echo 🎉 All Services Started Successfully!
echo ==========================================
echo 📋 Service Status:
echo    🔬 ML API:        http://localhost:8000
echo    📚 ML Docs:       http://localhost:8000/docs
echo    🔧 Backend API:   http://localhost:8001
echo    ⚛️ Frontend:      http://localhost:5173
echo.
echo 🔴 Close the individual terminal windows to stop services
echo ==========================================
echo.
pause
