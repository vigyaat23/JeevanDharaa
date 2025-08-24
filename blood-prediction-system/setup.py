#!/usr/bin/env python3
"""
Setup Script for Blood Donation Prediction System

This script helps set up the environment and dependencies
for the blood donation prediction system.
"""

import os
import sys
import subprocess
import logging
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def check_python_version():
    """Check if Python version is compatible."""
    logger.info("🐍 Checking Python version...")
    
    if sys.version_info < (3, 8):
        logger.error("❌ Python 3.8 or higher is required")
        logger.error(f"Current version: {sys.version}")
        return False
    
    logger.info(f"✅ Python version: {sys.version}")
    return True

def check_dependencies():
    """Check if required dependencies are installed."""
    logger.info("📦 Checking dependencies...")
    
    # Map package names to their actual import names
    package_imports = {
        'pandas': 'pandas',
        'numpy': 'numpy', 
        'scikit-learn': 'sklearn',
        'xgboost': 'xgboost',
        'fastapi': 'fastapi',
        'uvicorn': 'uvicorn',
        'pydantic': 'pydantic',
        'pyyaml': 'yaml'
    }
    
    missing_packages = []
    
    for package, import_name in package_imports.items():
        try:
            __import__(import_name)
            logger.info(f"✅ {package}")
        except ImportError:
            logger.warning(f"❌ {package} not found")
            missing_packages.append(package)
    
    if missing_packages:
        logger.warning(f"Missing packages: {', '.join(missing_packages)}")
        logger.info("💡 Install missing packages with: pip install -r requirements.txt")
        return False
    
    logger.info("✅ All required packages are installed")
    return True

def install_dependencies():
    """Install required dependencies."""
    logger.info("📥 Installing dependencies...")
    
    try:
        # Check if requirements.txt exists
        requirements_file = Path("requirements.txt")
        if not requirements_file.exists():
            logger.error("❌ requirements.txt not found")
            return False
        
        # Install dependencies
        logger.info("Installing packages from requirements.txt...")
        result = subprocess.run([
            sys.executable, "-m", "pip", "install", "-r", "requirements.txt"
        ], capture_output=True, text=True)
        
        if result.returncode == 0:
            logger.info("✅ Dependencies installed successfully")
            return True
        else:
            logger.error(f"❌ Failed to install dependencies: {result.stderr}")
            return False
            
    except Exception as e:
        logger.error(f"❌ Error installing dependencies: {e}")
        return False

def create_directories():
    """Create necessary directories."""
    logger.info("📁 Creating directories...")
    
    directories = [
        "data/raw",
        "data/processed", 
        "data/external",
        "models/donor_prediction/trained_models",
        "models/feature_engineering",
        "logs",
        "reports"
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        logger.info(f"✅ Created: {directory}")
    
    return True

def check_dataset():
    """Check if the hackathon dataset is available."""
    logger.info("🔍 Checking dataset...")
    
    dataset_paths = [
        "ml/Hackathon Data.csv",
        "data/raw/Hackathon Data.csv",
        "../ml/Hackathon Data.csv"
    ]
    
    for path in dataset_paths:
        if Path(path).exists():
            logger.info(f"✅ Dataset found at: {path}")
            return True
    
    logger.warning("⚠️ Dataset not found in expected locations")
    logger.info("💡 Please ensure the hackathon dataset is available")
    return False

def run_quick_test():
    """Run a quick test to verify the setup."""
    logger.info("🧪 Running quick test...")
    
    try:
        # Test basic imports
        import pandas as pd
        import numpy as np
        from sklearn.model_selection import train_test_split
        
        logger.info("✅ Basic imports successful")
        
        # Test data creation
        data = pd.DataFrame({
            'test': [1, 2, 3],
            'values': [10, 20, 30]
        })
        
        logger.info(f"✅ Data manipulation test: {data.shape}")
        
        # Test ML functionality
        X = np.array([[1, 2], [3, 4], [5, 6]])
        y = np.array([0, 1, 0])
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.5, random_state=42)
        
        logger.info(f"✅ ML functionality test: Train={X_train.shape}, Test={X_test.shape}")
        
        logger.info("🎉 Quick test completed successfully!")
        return True
        
    except Exception as e:
        logger.error(f"❌ Quick test failed: {e}")
        return False

def main():
    """Main setup function."""
    logger.info("🚀 Blood Donation Prediction System - Setup")
    logger.info("=" * 50)
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Check dependencies
    if not check_dependencies():
        logger.info("\n💡 Installing missing dependencies...")
        if not install_dependencies():
            logger.error("❌ Failed to install dependencies")
            sys.exit(1)
        
        # Check again after installation
        if not check_dependencies():
            logger.error("❌ Dependencies still missing after installation")
            sys.exit(1)
    
    # Create directories
    if not create_directories():
        logger.error("❌ Failed to create directories")
        sys.exit(1)
    
    # Check dataset
    dataset_available = check_dataset()
    
    # Run quick test
    if not run_quick_test():
        logger.error("❌ Quick test failed")
        sys.exit(1)
    
    # Setup summary
    logger.info("\n" + "="*50)
    logger.info("📊 SETUP SUMMARY")
    logger.info("="*50)
    
    logger.info("✅ Python version: Compatible")
    logger.info("✅ Dependencies: Installed")
    logger.info("✅ Directories: Created")
    logger.info(f"✅ Dataset: {'Available' if dataset_available else 'Not found'}")
    logger.info("✅ Quick test: Passed")
    
    logger.info("\n🎉 Setup completed successfully!")
    
    # Next steps
    logger.info("\n📋 NEXT STEPS:")
    logger.info("1. Run quick start demo: python quick_start.py")
    logger.info("2. Run full pipeline: python main.py")
    logger.info("3. Start API server: cd api && python prediction_api.py")
    
    if not dataset_available:
        logger.info("\n⚠️ IMPORTANT: Dataset not found!")
        logger.info("   Please ensure the hackathon dataset is available before running the pipeline")
    
    logger.info("\n🔗 For more information, see the README.md file")
    logger.info("🎯 Happy predicting!")

if __name__ == "__main__":
    main()

