# 🚀 JeevanDhara-Main Project - Quick Start Summary

## 🎯 One-Command Startup

### Option 1: Python Script (Cross-Platform)
```bash
python start_all_services.py
```

### Option 2: Windows Batch File
```bash
start_all_services.bat
```

### Option 3: macOS/Linux Shell Script
```bash
./start_all_services.sh
```

## 📋 What Gets Started

| Service | Port | URL | Purpose |
|---------|------|-----|---------|
| **ML API** | 8000 | http://localhost:8000 | Advanced ML predictions |
| **ML Docs** | 8000 | http://localhost:8000/docs | Interactive API docs |
| **Backend API** | 8001 | http://localhost:8001 | Simple data access |
| **Frontend** | 5173 | http://localhost:5173 | Web interface |

## 🔧 Manual Startup (If Needed)

### Terminal 1: ML System
```bash
cd blood-prediction-system
python start_api_server.py
```

### Terminal 2: Backend
```bash
cd backend
venv\Scripts\activate  # Windows
# OR
source venv/bin/activate  # macOS/Linux
uvicorn app:app --reload --host 0.0.0.0 --port 8001
```

### Terminal 3: Frontend
```bash
cd frontend
npm run dev
```

## ✅ Prerequisites

- Python 3.8+ with virtual environment
- Node.js 18+ with npm
- All dependencies installed
- `.env` file configured

## 🧪 Testing

### Quick System Test
```bash
cd blood-prediction-system
python test_complete_pipeline.py
```

### API Health Checks
```bash
curl http://localhost:8000/health    # ML API
curl http://localhost:8001/          # Backend
curl http://localhost:5173/          # Frontend
```

## 📚 Full Documentation

For complete setup and troubleshooting instructions, see:
- **`COMPLETE_RUNNING_GUIDE.md`** - Comprehensive running guide
- **`USAGE_GUIDE.md`** - ML system usage guide

## 🆘 Troubleshooting

1. **Port conflicts**: Kill processes using ports 8000, 8001, 5173
2. **Import errors**: Ensure virtual environment is activated
3. **Missing dependencies**: Run `pip install -r requirements.txt`
4. **Frontend issues**: Run `npm install` in frontend directory

## 🎉 Success Indicators

- All 3 services start without errors
- Health endpoints return success
- Frontend loads in browser
- No console errors

---

**🚀 Ready to run! Choose your startup method above.**
