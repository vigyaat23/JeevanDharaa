#!/usr/bin/env python3
"""
JeevanDhara-Main Project - All Services Startup Script

This script starts all three components of the system:
1. ML API Server (port 8000)
2. Backend API Server (port 8001) 
3. Frontend Development Server (port 5173)

Usage: python start_all_services.py
"""

import os
import sys
import time
import subprocess
import threading
import signal
from pathlib import Path

class ServiceManager:
    def __init__(self):
        self.processes = []
        self.running = True
        
    def start_ml_api(self):
        """Start the ML API server."""
        print("🚀 Starting ML API Server...")
        try:
            os.chdir("blood-prediction-system")
            process = subprocess.Popen([
                sys.executable, "start_api_server.py"
            ], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            self.processes.append(("ML API", process))
            print("✅ ML API Server started (PID: {})".format(process.pid))
        except Exception as e:
            print(f"❌ Failed to start ML API: {e}")
    
    def start_backend_api(self):
        """Start the backend API server."""
        print("🔧 Starting Backend API Server...")
        try:
            os.chdir("backend")
            process = subprocess.Popen([
                sys.executable, "-m", "uvicorn", "app:app", 
                "--reload", "--host", "0.0.0.0", "--port", "8001"
            ], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            self.processes.append(("Backend API", process))
            print("✅ Backend API Server started (PID: {})".format(process.pid))
        except Exception as e:
            print(f"❌ Failed to start Backend API: {e}")
    
    def start_frontend(self):
        """Start the frontend development server."""
        print("⚛️ Starting Frontend Development Server...")
        try:
            os.chdir("frontend")
            process = subprocess.Popen([
                "npm", "run", "dev"
            ], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            self.processes.append(("Frontend", process))
            print("✅ Frontend Development Server started (PID: {})".format(process.pid))
        except Exception as e:
            print(f"❌ Failed to start Frontend: {e}")
    
    def start_all_services(self):
        """Start all services in parallel."""
        print("🎯 Starting All JeevanDhara Services...")
        print("=" * 50)
        
        # Start ML API
        self.start_ml_api()
        time.sleep(2)
        
        # Start Backend API
        self.start_backend_api()
        time.sleep(2)
        
        # Start Frontend
        self.start_frontend()
        time.sleep(2)
        
        print("\n" + "=" * 50)
        print("🎉 All Services Started Successfully!")
        print("=" * 50)
        print("📋 Service Status:")
        print("   🔬 ML API:        http://localhost:8000")
        print("   📚 ML Docs:       http://localhost:8000/docs")
        print("   🔧 Backend API:   http://localhost:8001")
        print("   ⚛️ Frontend:      http://localhost:5173")
        print("\n🔴 Press Ctrl+C to stop all services")
        print("=" * 50)
        
        # Keep running until interrupted
        try:
            while self.running:
                time.sleep(1)
                # Check if any process has died
                for name, process in self.processes:
                    if process.poll() is not None:
                        print(f"⚠️ {name} process has stopped unexpectedly")
        except KeyboardInterrupt:
            print("\n🛑 Stopping all services...")
            self.stop_all_services()
    
    def stop_all_services(self):
        """Stop all running services."""
        print("🛑 Stopping all services...")
        for name, process in self.processes:
            try:
                process.terminate()
                process.wait(timeout=5)
                print(f"✅ {name} stopped")
            except subprocess.TimeoutExpired:
                process.kill()
                print(f"⚠️ {name} force-killed")
            except Exception as e:
                print(f"❌ Error stopping {name}: {e}")
        print("🎯 All services stopped")

def check_prerequisites():
    """Check if all prerequisites are met."""
    print("🔍 Checking prerequisites...")
    
    # Check if we're in the right directory
    if not Path("blood-prediction-system").exists():
        print("❌ Please run this script from the JeevanDhara-main root directory")
        return False
    
    # Check if .env file exists
    if not Path(".env").exists():
        print("⚠️ .env file not found. Creating basic .env file...")
        with open(".env", "w") as f:
            f.write("# JeevanDhara Environment Variables\n")
            f.write("ENVIRONMENT=development\n")
            f.write("ALLOW_ALL_ORIGINS=0\n")
            f.write("GOOGLE_MAPS_API_KEY=your_api_key_here\n")
        print("✅ Created .env file. Please configure your API keys.")
    
    # Check if virtual environment exists
    if not Path("backend/venv").exists():
        print("⚠️ Backend virtual environment not found.")
        print("   Please run: cd backend && python -m venv venv")
        return False
    
    # Check if frontend dependencies are installed
    if not Path("frontend/node_modules").exists():
        print("⚠️ Frontend dependencies not installed.")
        print("   Please run: cd frontend && npm install")
        return False
    
    print("✅ All prerequisites met!")
    return True

def main():
    """Main function."""
    print("🚀 JeevanDhara-Main Project - All Services Startup")
    print("=" * 60)
    
    # Check prerequisites
    if not check_prerequisites():
        print("\n❌ Prerequisites not met. Please fix the issues above.")
        sys.exit(1)
    
    # Create service manager
    manager = ServiceManager()
    
    # Set up signal handlers
    def signal_handler(signum, frame):
        print(f"\n🛑 Received signal {signum}")
        manager.running = False
        manager.stop_all_services()
        sys.exit(0)
    
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    try:
        # Start all services
        manager.start_all_services()
    except Exception as e:
        print(f"❌ Error starting services: {e}")
        manager.stop_all_services()
        sys.exit(1)

if __name__ == "__main__":
    main()
