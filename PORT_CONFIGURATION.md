# Port Configuration Guide

## Overview
This document explains the port configuration for the JeevanDhara application and how to ensure proper communication between frontend and backend.

## Port Configuration

### Backend (FastAPI)
- **Port**: 8000 (default)
- **Host**: 0.0.0.0 (allows external connections)
- **Configuration**: Set in `backend/app.py` line 124
- **Environment Variable**: `PORT` (defaults to 8000 if not set)

### Frontend (React + Vite)
- **Port**: 5173 (Vite default)
- **Host**: localhost
- **Configuration**: Set in `frontend/vite.config.js`

## Communication Setup

### 1. Vite Proxy Configuration
The frontend uses Vite's proxy feature to route API calls to the backend:

```javascript
// frontend/vite.config.js
export default defineConfig({
  server: {
    port: 5173,
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true,
        rewrite: (path) => path.replace(/^\/api/, '')
      }
    }
  }
})
```

### 2. API Configuration
Frontend API calls use relative URLs that get proxied:

```javascript
// frontend/src/api.js
const BASE_URL = '/api';  // Gets proxied to http://localhost:8000

export async function fetchData() {
  const response = await axios.get(`${BASE_URL}/data`);
  // This becomes: GET http://localhost:8000/data
}
```

### 3. CORS Configuration
Backend CORS is configured to allow frontend requests:

```python
# backend/app.py
allowed_origins = [
    "http://localhost:5173",        # React dev server
    "http://127.0.0.1:5173",       # alternate localhost
    "http://localhost:3000",        # alternative React dev server port
    "https://<your-static-app>.azurestaticapps.net"  # frontend in Azure
]
```

## Running the Application

### 1. Start Backend
```bash
cd backend
python -m uvicorn app:app --host 0.0.0.0 --port 8000 --reload
```

### 2. Start Frontend
```bash
cd frontend
npm run dev
```

### 3. Verify Communication
- Backend will be available at: http://localhost:8000
- Frontend will be available at: http://localhost:5173
- API calls from frontend will be proxied to backend automatically

## Testing Configuration

Run the test script to verify everything is working:

```bash
cd backend
python test_server.py
```

This will:
1. Check if backend is already running
2. Start backend if needed
3. Test API endpoints
4. Verify communication

## Troubleshooting

### Common Issues

1. **Port Already in Use**
   - Backend: Change `PORT` environment variable or kill process using port 8000
   - Frontend: Change port in `vite.config.js`

2. **CORS Errors**
   - Ensure backend CORS allows frontend origin
   - Check that frontend is running on expected port

3. **Proxy Not Working**
   - Verify Vite config is correct
   - Check that backend is running on port 8000
   - Ensure API calls use `/api` prefix

### Environment Variables

```bash
# Backend
export PORT=8000
export ENVIRONMENT=dev
export ALLOW_ALL_ORIGINS=0

# Frontend (optional)
export VITE_API_BASE_URL=http://localhost:8000
```

## Production Deployment

For production (Azure), the configuration changes:

1. **Backend**: Uses `WEBSITES_PORT=8000` in Azure App Service
2. **Frontend**: Uses `VITE_API_BASE_URL` pointing to Azure backend URL
3. **CORS**: Set `ENVIRONMENT=azure` to allow all origins

## Summary

- ✅ Backend runs on port 8000
- ✅ Frontend runs on port 5173  
- ✅ Vite proxy routes `/api/*` to backend
- ✅ CORS properly configured for development
- ✅ Environment variables support production deployment

