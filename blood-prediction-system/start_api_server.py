#!/usr/bin/env python3
"""
API Server Startup Script

This script starts the FastAPI server for the blood donation prediction system.
"""

import os
import sys
import logging
from pathlib import Path

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def start_api_server():
    """Start the FastAPI server."""
    try:
        logger.info("🚀 Starting Blood Donation Prediction API Server...")
        
        # Check if we're in the right directory
        if not Path("api").exists():
            logger.error("❌ Please run this script from the blood-prediction-system directory")
            return False
            
        # Change to API directory
        os.chdir("api")
        logger.info("✅ Changed to API directory")
        
        # Add current directory to Python path for imports
        sys.path.insert(0, os.getcwd())
        
        # Import and start the server
        import uvicorn
        from prediction_api import app
        
        logger.info("✅ API app imported successfully")
        logger.info("🌐 Starting server on http://localhost:8000")
        logger.info("📚 API documentation: http://localhost:8000/docs")
        logger.info("🔴 Press Ctrl+C to stop the server")
        
        # Start the server
        uvicorn.run(
            "prediction_api:app",
            host="0.0.0.0",
            port=8000,
            reload=True,
            log_level="info"
        )
        
        return True
        
    except KeyboardInterrupt:
        logger.info("🛑 Server stopped by user")
        return True
    except Exception as e:
        logger.error(f"❌ Failed to start API server: {e}")
        return False

if __name__ == "__main__":
    success = start_api_server()
    sys.exit(0 if success else 1)
