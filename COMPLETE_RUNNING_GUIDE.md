# 🚀 JeevanDhara-Main Project - Complete Running Guide

## 📋 Table of Contents
1. [Project Overview](#project-overview)
2. [Environment Setup](#environment-setup)
3. [Project Structure Verification](#project-structure-verification)
4. [Database/Data Setup](#databasedata-setup)
5. [Step-by-Step Startup Sequence](#step-by-step-startup-sequence)
6. [Testing Commands](#testing-commands)
7. [Common Issues & Solutions](#common-issues--solutions)
8. [Verification Checklist](#verification-checklist)
9. [Development Workflow](#development-workflow)

---

## 🎯 Project Overview

JeevanDhara-Main is a comprehensive blood donation prediction system with three main components:

- **🔬 ML System** (`blood-prediction-system/`): Advanced ML pipeline for donor prediction
- **🌐 Backend API** (`backend/`): FastAPI server for data access and analysis
- **⚛️ Frontend** (`frontend/`): React-based web interface with Tailwind CSS

---

## 🛠️ Environment Setup

### Prerequisites
- **Python**: 3.8+ (3.13 recommended)
- **Node.js**: 18+ (for frontend)
- **Git**: Latest version
- **Operating System**: Windows 10/11, macOS 10.15+, or Ubuntu 18.04+

### 1. Clone the Repository
```bash
git clone <repository-url>
cd JeevanDhara-main
```

### 2. Python Environment Setup

#### Create Virtual Environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

#### Install Python Dependencies
```bash
# Install ML system dependencies
cd blood-prediction-system
pip install -r requirements.txt

# Install backend dependencies
cd ../backend
pip install -r requirements.txt

# Return to root
cd ..
```

### 3. Node.js Environment Setup
```bash
cd frontend
npm install
cd ..
```

### 4. Environment Variables Setup

Create `.env` file in the root directory:
```bash
# Create .env file
touch .env  # Linux/macOS
# OR
echo. > .env  # Windows
```

Add the following content to `.env`:
```env
# Google Maps API Configuration
GOOGLE_MAPS_API_KEY=your_google_maps_api_key_here

# Database Configuration (if using)
DATABASE_URL=postgresql://user:password@localhost:5432/blood_donation

# Redis Configuration (if using)
REDIS_URL=redis://localhost:6379

# Environment
ENVIRONMENT=development
ALLOW_ALL_ORIGINS=0

# API Configuration
API_HOST=0.0.0.0
API_PORT=8000
FRONTEND_PORT=5173
```

### 5. Google Maps API Key Setup

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing one
3. Enable Maps JavaScript API and Geocoding API
4. Create credentials (API Key)
5. Add the key to your `.env` file
6. Restrict the key to your domain for security

---

## 📁 Project Structure Verification

### Current Project Structure
```
JeevanDhara-main/
├── blood-prediction-system/     # 🧠 ML System (Main Component)
│   ├── api/                     # FastAPI endpoints
│   ├── config/                  # Configuration files
│   ├── data/                    # Data storage
│   ├── logs/                    # System logs
│   ├── models/                  # ML models
│   ├── preprocessing/           # Data processing
│   ├── reports/                 # Generated reports
│   ├── main.py                  # Main pipeline
│   ├── quick_start.py           # Quick demo
│   ├── test_complete_pipeline.py # System tests
│   └── start_api_server.py      # API server startup
├── backend/                     # 🔧 Simple Backend API
│   ├── app.py                   # FastAPI application
│   ├── requirements.txt         # Python dependencies
│   └── venv/                    # Virtual environment
├── frontend/                    # ⚛️ React Frontend
│   ├── src/                     # Source code
│   ├── public/                  # Static assets
│   ├── package.json             # Node dependencies
│   └── vite.config.js           # Vite configuration
├── ml/                          # 📊 ML Models & Data
│   ├── model.py                 # ML model implementation
│   └── Hackathon Data.csv       # Dataset (7,033 records)
├── docs/                        # 📚 Documentation
├── infra/                       # 🏗️ Infrastructure
└── .env                         # Environment variables
```

### Verify Critical Files
```bash
# Check if all critical files exist
ls -la blood-prediction-system/main.py
ls -la blood-prediction-system/api/prediction_api.py
ls -la backend/app.py
ls -la frontend/package.json
ls -la ml/Hackathon\ Data.csv
ls -la .env
```

### Expected Output
```
-rw-r--r-- 1 user user 25K Aug 24 08:00 blood-prediction-system/main.py
-rw-r--r-- 1 user user 27K Aug 24 08:00 blood-prediction-system/api/prediction_api.py
-rw-r--r-- 1 user user 4.7K Aug 24 08:00 backend/app.py
-rw-r--r-- 1 user user 505B Aug 24 08:00 frontend/package.json
-rw-r--r-- 1 user user 1.6M Aug 24 08:00 ml/Hackathon Data.csv
-rw-r--r-- 1 user user 200B Aug 24 08:00 .env
```

---

## 🗄️ Database/Data Setup

### 1. Dataset Verification
The system uses the Hackathon Data.csv file located in the `ml/` directory.

```bash
# Verify dataset exists and is readable
cd ml
python -c "import pandas as pd; df = pd.read_csv('Hackathon Data.csv'); print(f'Dataset loaded: {df.shape[0]} rows, {df.shape[1]} columns')"
```

**Expected Output:**
```
Dataset loaded: 7033 rows, 31 columns
```

### 2. Data Preprocessing (Optional)
The ML system automatically handles data preprocessing, but you can run it manually:

```bash
cd blood-prediction-system
python quick_start.py
```

**Expected Output:**
```
🚀 Blood Donation Prediction System - Quick Start
============================================================
✅ Dataset found at: ../ml/Hackathon Data.csv
📊 Dataset preview:
   Shape: (5, 31)
   Columns: ['user_id', 'bridge_id', 'role', ...]
🎉 All demonstrations completed successfully!
```

---

## 🚀 Step-by-Step Startup Sequence

### Phase 1: ML System Startup

#### 1.1 Verify ML System Health
```bash
cd blood-prediction-system

# Run comprehensive system test
python test_complete_pipeline.py
```

**Expected Output:**
```
🧪 Starting Complete Pipeline Test
==================================================
✅ PASSED Data Loading
✅ PASSED Data Cleaning
✅ PASSED Feature Engineering
✅ PASSED Model Prediction
✅ PASSED API Endpoints
✅ PASSED Main Pipeline

Overall: 6/6 tests passed
🎉 All tests passed! The system is ready to use.
```

#### 1.2 Start ML API Server
```bash
# Start the advanced ML API server
python start_api_server.py
```

**Expected Output:**
```
🚀 Starting Blood Donation Prediction API Server...
✅ Changed to API directory
✅ API app imported successfully
🌐 Starting server on http://localhost:8000
📚 API documentation: http://localhost:8000/docs
INFO: Uvicorn running on http://0.0.0.0:8000
```

**Keep this terminal running!** The ML API server will be available at:
- **API**: http://localhost:8000
- **Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

### Phase 2: Backend API Startup

#### 2.1 Start Simple Backend API (New Terminal)
```bash
# Open new terminal
cd JeevanDhara-main/backend

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Start backend server
uvicorn app:app --reload --host 0.0.0.0 --port 8001
```

**Expected Output:**
```
INFO:     Uvicorn running on http://0.0.0.0:8001
INFO:     Started reloader process [12345]
INFO:     Started server process [12346]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

**Keep this terminal running!** The backend API will be available at:
- **API**: http://localhost:8001
- **Health Check**: http://localhost:8001/
- **Data Endpoint**: http://localhost:8001/data

### Phase 3: Frontend Startup

#### 3.1 Start React Frontend (New Terminal)
```bash
# Open new terminal
cd JeevanDhara-main/frontend

# Install dependencies (if not done)
npm install

# Start development server
npm run dev
```

**Expected Output:**
```
  VITE v5.4.19  ready in 234 ms

  ➜  Local:   http://localhost:5173/
  ➜  Network: use --host to expose
  ➜  press h + enter to show help
```

**Keep this terminal running!** The frontend will be available at:
- **Web Interface**: http://localhost:5173/

---

## 🧪 Testing Commands

### 1. Test ML API Endpoints

#### Health Check
```bash
curl http://localhost:8000/health
```

**Expected Output:**
```json
{
  "status": "healthy",
  "timestamp": "2025-08-24T08:30:00Z",
  "version": "1.0.0"
}
```

#### Test Donor Prediction
```bash
curl -X POST "http://localhost:8000/predict/donor-availability" \
  -H "Content-Type: application/json" \
  -d '{
    "donor_id": "test_user_123",
    "blood_type": "A+",
    "gender": "Male",
    "latitude": 17.3922792,
    "longitude": 78.4602749,
    "total_donations": 5,
    "last_donation_date": "2024-01-15"
  }'
```

**Expected Output:**
```json
{
  "prediction": 0.85,
  "confidence": 0.92,
  "donor_id": "test_user_123",
  "recommendation": "High likelihood of donation"
}
```

### 2. Test Backend API Endpoints

#### Health Check
```bash
curl http://localhost:8001/
```

**Expected Output:**
```json
{
  "status": "Backend running"
}
```

#### Get Dataset
```bash
curl http://localhost:8001/data | head -c 200
```

**Expected Output:**
```json
[
  {
    "user_id": "\\x27682386ac7702a7155dc39f85533066c003b37527689da0b4f6a450366f1ba4",
    "bridge_id": null,
    "role": "Emergency Donor",
    "blood_group": "A Positive",
    "gender": "Male",
    ...
  }
```

### 3. Test Frontend

#### Open in Browser
Navigate to http://localhost:5173/ in your web browser.

**Expected Result:**
- React application loads successfully
- No console errors in browser developer tools
- UI components render properly

### 4. Test End-to-End Integration

#### Complete Workflow Test
```bash
# Test ML system
cd blood-prediction-system
python quick_start.py

# Test API connectivity
curl http://localhost:8000/health
curl http://localhost:8001/

# Test frontend connectivity
curl http://localhost:5173/
```

---

## ❌ Common Issues & Solutions

### 1. Port Conflicts

#### Issue: Port 8000 already in use
```bash
# Check what's using port 8000
# Windows:
netstat -ano | findstr :8000

# macOS/Linux:
lsof -i :8000

# Kill the process
# Windows (replace PID with actual process ID):
taskkill /PID <PID> /F

# macOS/Linux:
kill -9 <PID>
```

#### Alternative: Use Different Ports
```bash
# ML API on port 8000
python start_api_server.py

# Backend on port 8001
uvicorn app:app --reload --host 0.0.0.0 --port 8001

# Frontend on port 5173
npm run dev
```

### 2. Import Errors

#### Issue: Module not found
```bash
# Ensure you're in the correct directory
cd blood-prediction-system

# Check Python path
python -c "import sys; print(sys.path)"

# Install missing dependencies
pip install -r requirements.txt
```

### 3. Environment Variable Issues

#### Issue: API keys not working
```bash
# Check if .env file exists
ls -la .env

# Verify environment variables are loaded
python -c "import os; print('GOOGLE_MAPS_API_KEY:', os.getenv('GOOGLE_MAPS_API_KEY', 'NOT_SET'))"
```

### 4. Frontend Build Issues

#### Issue: npm install fails
```bash
cd frontend

# Clear npm cache
npm cache clean --force

# Remove node_modules and reinstall
rm -rf node_modules package-lock.json
npm install
```

### 5. Python Virtual Environment Issues

#### Issue: Virtual environment not activated
```bash
# Windows:
venv\Scripts\activate

# macOS/Linux:
source venv/bin/activate

# Verify activation
which python  # Should show path to venv
```

---

## ✅ Verification Checklist

Use this checklist to confirm everything is working:

### Environment Setup
- [ ] Python 3.8+ installed and accessible
- [ ] Node.js 18+ installed and accessible
- [ ] Virtual environment created and activated
- [ ] All Python dependencies installed
- [ ] All Node.js dependencies installed
- [ ] `.env` file created with proper values
- [ ] Google Maps API key configured

### ML System
- [ ] `python test_complete_pipeline.py` passes all 6 tests
- [ ] `python quick_start.py` passes all 4 demonstrations
- [ ] ML API server starts without errors
- [ ] API accessible at http://localhost:8000
- [ ] Health endpoint returns success
- [ ] Prediction endpoints respond correctly

### Backend API
- [ ] Backend server starts without errors
- [ ] API accessible at http://localhost:8001
- [ ] Health endpoint returns success
- [ ] Data endpoint returns dataset
- [ ] No import or module errors

### Frontend
- [ ] React development server starts
- [ ] Frontend accessible at http://localhost:5173
- [ ] No console errors in browser
- [ ] UI components render properly
- [ ] Responsive design works

### Integration
- [ ] All three components running simultaneously
- [ ] No port conflicts
- [ ] Cross-component communication works
- [ ] End-to-end workflow functional
- [ ] Error handling works properly

---

## 🔄 Development Workflow

### 1. Making Changes

#### Backend Changes
```bash
cd backend
# Make changes to app.py
# Server auto-reloads due to --reload flag
```

#### ML System Changes
```bash
cd blood-prediction-system
# Make changes to any Python files
# Restart API server: Ctrl+C, then python start_api_server.py
```

#### Frontend Changes
```bash
cd frontend
# Make changes to React components
# Browser auto-reloads due to Vite hot reload
```

### 2. Hot Reload Capabilities

- **Backend**: Uvicorn `--reload` flag enables auto-restart
- **Frontend**: Vite provides instant hot module replacement
- **ML System**: Manual restart required for Python changes

### 3. Debugging Tips

#### Enable Debug Logging
```bash
# Set environment variable
export LOG_LEVEL=DEBUG

# Or modify .env file
echo "LOG_LEVEL=DEBUG" >> .env
```

#### Check Log Files
```bash
# ML system logs
tail -f blood-prediction-system/logs/pipeline.log

# Backend logs (console output)
# Frontend logs (browser console)
```

#### Python Debugging
```bash
# Add breakpoints in code
import pdb; pdb.set_trace()

# Or use Python debugger
python -m pdb your_script.py
```

### 4. Restarting Services

#### Quick Restart Sequence
```bash
# 1. Stop all services (Ctrl+C in each terminal)
# 2. Start ML API
cd blood-prediction-system
python start_api_server.py

# 3. Start Backend (new terminal)
cd backend
uvicorn app:app --reload --host 0.0.0.0 --port 8001

# 4. Start Frontend (new terminal)
cd frontend
npm run dev
```

---

## 🌐 Access Points Summary

Once all services are running, you can access:

| Service | URL | Purpose |
|---------|-----|---------|
| **ML API** | http://localhost:8000 | Advanced ML predictions |
| **ML Docs** | http://localhost:8000/docs | Interactive API documentation |
| **Backend API** | http://localhost:8001 | Simple data access |
| **Frontend** | http://localhost:5173 | Web interface |

---

## 🎯 Quick Start Commands

For experienced users, here's the quick startup sequence:

```bash
# Terminal 1: ML System
cd blood-prediction-system
python start_api_server.py

# Terminal 2: Backend
cd backend
uvicorn app:app --reload --host 0.0.0.0 --port 8001

# Terminal 3: Frontend
cd frontend
npm run dev
```

---

## 🆘 Getting Help

If you encounter issues:

1. **Check the logs** in each terminal for error messages
2. **Verify all dependencies** are installed correctly
3. **Ensure ports** are not in use by other services
4. **Check environment variables** are set correctly
5. **Run the test suite** to identify specific issues:
   ```bash
   cd blood-prediction-system
   python test_complete_pipeline.py
   ```

---

## 🎉 Success!

Once you've completed all steps and the verification checklist, you'll have a fully functional blood donation prediction system running with:

- ✅ **ML Pipeline**: Advanced donor prediction models
- ✅ **API Services**: RESTful endpoints for data and predictions
- ✅ **Web Interface**: Modern React-based user interface
- ✅ **Real-time Processing**: Live predictions and analysis
- ✅ **Scalable Architecture**: Production-ready infrastructure

**Happy coding and blood donation prediction! 🩸✨**
