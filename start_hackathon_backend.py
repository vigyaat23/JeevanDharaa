#!/usr/bin/env python3
"""
Start the backend server with hackathon dataset support.
This script ensures the backend is running and can serve the real hackathon data.
"""

import os
import sys
import subprocess
import time
from pathlib import Path

def main():
    print("🚀 Starting Backend Server with Hackathon Dataset Support")
    print("=" * 60)
    
    # Get the project root directory
    project_root = Path(__file__).parent
    backend_dir = project_root / "backend"
    
    # Check if backend directory exists
    if not backend_dir.exists():
        print(f"❌ Backend directory not found at: {backend_dir}")
        return False
    
    # Check if hackathon dataset exists
    hackathon_dataset = project_root / "ml" / "Hackathon Data.csv"
    if not hackathon_dataset.exists():
        print(f"❌ Hackathon dataset not found at: {hackathon_dataset}")
        return False
    
    print(f"✅ Found hackathon dataset: {hackathon_dataset}")
    print(f"📊 Dataset size: {hackathon_dataset.stat().st_size / (1024*1024):.1f} MB")
    
    # Change to backend directory
    os.chdir(backend_dir)
    print(f"📁 Changed to backend directory: {os.getcwd()}")
    
    # Check if requirements are installed
    try:
        import fastapi
        import uvicorn
        print("✅ FastAPI and Uvicorn are available")
    except ImportError:
        print("❌ FastAPI or Uvicorn not found. Installing requirements...")
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], check=True)
        print("✅ Requirements installed")
    
    # Start the backend server
    print("\n🌐 Starting backend server on port 8001...")
    print("📡 The server will serve the hackathon dataset at /data endpoint")
    print("🔍 Analysis endpoint available at /analyze endpoint")
    print("💡 Press Ctrl+C to stop the server")
    print("-" * 60)
    
    try:
        # Start the server
        subprocess.run([
            sys.executable, "app.py"
        ], check=True)
    except KeyboardInterrupt:
        print("\n🛑 Server stopped by user")
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to start server: {e}")
        return False
    
    return True

if __name__ == "__main__":
    success = main()
    if not success:
        print("\n❌ Failed to start backend server")
        sys.exit(1)
    else:
        print("\n✅ Backend server stopped successfully")
