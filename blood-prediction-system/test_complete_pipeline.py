#!/usr/bin/env python3
"""
Complete Pipeline Test Script

This script tests all components of the blood donation prediction system
to ensure everything works together correctly.
"""

import os
import sys
import logging
import pandas as pd
from pathlib import Path

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def test_data_loading():
    """Test data loading functionality."""
    logger.info("🔍 Testing data loading...")
    
    try:
        # Test loading the hackathon dataset
        data_path = Path("../ml/Hackathon Data.csv")
        if not data_path.exists():
            logger.error(f"❌ Dataset not found at {data_path}")
            return False
            
        df = pd.read_csv(data_path)
        logger.info(f"✅ Dataset loaded: {df.shape[0]} rows, {df.shape[1]} columns")
        
        # Check for required columns
        required_columns = ['user_id', 'blood_group', 'gender', 'latitude', 'longitude']
        missing_columns = [col for col in required_columns if col not in df.columns]
        
        if missing_columns:
            logger.error(f"❌ Missing required columns: {missing_columns}")
            return False
            
        logger.info(f"✅ All required columns present")
        return True
        
    except Exception as e:
        logger.error(f"❌ Data loading failed: {e}")
        return False

def test_data_cleaning():
    """Test data cleaning functionality."""
    logger.info("🧹 Testing data cleaning...")
    
    try:
        from preprocessing.data_cleaning import BloodDonationDataCleaner
        
        # Create sample config
        config = {
            'data_cleaning': {
                'handle_missing_values': 'impute',
                'outlier_detection': 'iqr'
            }
        }
        
        cleaner = BloodDonationDataCleaner(config)
        logger.info("✅ Data cleaner initialized")
        
        # Test with sample data
        sample_data = pd.DataFrame({
            'user_id': ['user1', 'user2'],
            'blood_group': ['A+', 'O+'],
            'gender': ['Male', 'Female'],
            'latitude': [17.3922792, 17.3877306],
            'longitude': [78.4602749, 78.4764393]
        })
        
        cleaned_data = cleaner.clean_column_names(sample_data)
        logger.info(f"✅ Data cleaning completed: {cleaned_data.shape}")
        return True
        
    except Exception as e:
        logger.error(f"❌ Data cleaning failed: {e}")
        return False

def test_feature_engineering():
    """Test feature engineering functionality."""
    logger.info("🔧 Testing feature engineering...")
    
    try:
        from preprocessing.feature_engineering import BloodDonationFeatureEngineer
        
        # Create sample config
        config = {
            'feature_engineering': {
                'rfmt_features': True,
                'geospatial_features': True,
                'temporal_features': True
            }
        }
        
        engineer = BloodDonationFeatureEngineer(config)
        logger.info("✅ Feature engineer initialized")
        
        # Test with sample data
        sample_data = pd.DataFrame({
            'donor_id': ['user1', 'user2'],
            'blood_type': ['A+', 'O+'],
            'gender': ['Male', 'Female'],
            'latitude': [17.3922792, 17.3877306],
            'longitude': [78.4602749, 78.4764393],
            'registration_date': pd.to_datetime(['2020-04-18', '2020-05-02']),
            'total_donations': [5, 3],
            'total_contact_attempts': [8, 5]
        })
        
        # Apply feature engineering
        df_features = engineer.engineer_temporal_features(sample_data)
        df_features = engineer.engineer_donor_behavior_features(df_features)
        df_features = engineer.engineer_blood_compatibility_features(df_features)
        
        logger.info(f"✅ Feature engineering completed: {df_features.shape}")
        return True
        
    except Exception as e:
        logger.error(f"❌ Feature engineering failed: {e}")
        return False

def test_model_prediction():
    """Test model prediction functionality."""
    logger.info("🤖 Testing model prediction...")
    
    try:
        from models.donor_prediction.donor_availability_model import DonorAvailabilityPredictor
        
        # Create sample config
        config = {
            'models': {
                'donor_prediction': {
                    'hyperparameters': {
                        'n_estimators': 100,
                        'max_depth': 4,
                        'learning_rate': 0.1,
                        'random_state': 42
                    }
                }
            }
        }
        
        predictor = DonorAvailabilityPredictor(config)
        logger.info("✅ Model predictor initialized")
        
        # Test with sample data
        sample_data = pd.DataFrame({
            'donor_id': ['user1', 'user2'],
            'total_donations': [5, 3],
            'total_contact_attempts': [8, 5],
            'days_since_last_donation': [30, 45],
            'rfmt_score': [0.8, 0.6]
        })
        
        # Prepare target variable
        df_with_target = predictor.prepare_target_variable(sample_data)
        logger.info(f"✅ Target variable prepared: {df_with_target['will_donate'].value_counts().to_dict()}")
        
        # Select features
        feature_df, feature_columns = predictor.select_features(df_with_target)
        logger.info(f"✅ Features selected: {len(feature_columns)} features")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Model prediction failed: {e}")
        return False

def test_api_endpoints():
    """Test API endpoint functionality."""
    logger.info("🌐 Testing API endpoints...")
    
    try:
        from api.prediction_api import app
        
        # Check if FastAPI app is properly configured
        routes = [route.path for route in app.routes]
        expected_routes = ['/health', '/predict/donor-availability', '/predict/blood-demand']
        
        missing_routes = [route for route in expected_routes if route not in routes]
        if missing_routes:
            logger.error(f"❌ Missing API routes: {missing_routes}")
            return False
            
        logger.info(f"✅ All expected API routes present: {len(routes)} total routes")
        return True
        
    except Exception as e:
        logger.error(f"❌ API testing failed: {e}")
        return False

def test_main_pipeline():
    """Test the main pipeline orchestration."""
    logger.info("🚀 Testing main pipeline...")
    
    try:
        from main import BloodDonationPipeline
        
        # Initialize pipeline
        pipeline = BloodDonationPipeline()
        logger.info("✅ Main pipeline initialized")
        
        # Check if directories were created
        expected_dirs = [
            "data/raw",
            "data/processed", 
            "data/external",
            "models/donor_prediction/trained_models",
            "models/feature_engineering",
            "logs",
            "reports"
        ]
        
        for directory in expected_dirs:
            if not Path(directory).exists():
                logger.error(f"❌ Directory not created: {directory}")
                return False
                
        logger.info("✅ All required directories created")
        return True
        
    except Exception as e:
        logger.error(f"❌ Main pipeline failed: {e}")
        return False

def main():
    """Run all tests."""
    logger.info("🧪 Starting Complete Pipeline Test")
    logger.info("=" * 50)
    
    tests = [
        ("Data Loading", test_data_loading),
        ("Data Cleaning", test_data_cleaning),
        ("Feature Engineering", test_feature_engineering),
        ("Model Prediction", test_model_prediction),
        ("API Endpoints", test_api_endpoints),
        ("Main Pipeline", test_main_pipeline)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        logger.info(f"\n📋 Running {test_name} test...")
        try:
            result = test_func()
            results.append((test_name, result))
            status = "✅ PASSED" if result else "❌ FAILED"
            logger.info(f"{status} {test_name}")
        except Exception as e:
            logger.error(f"❌ {test_name} test crashed: {e}")
            results.append((test_name, False))
    
    # Summary
    logger.info("\n" + "=" * 50)
    logger.info("📊 TEST RESULTS SUMMARY")
    logger.info("=" * 50)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASSED" if result else "❌ FAILED"
        logger.info(f"{test_name}: {status}")
    
    logger.info(f"\nOverall: {passed}/{total} tests passed")
    
    if passed == total:
        logger.info("🎉 All tests passed! The system is ready to use.")
        logger.info("\n📋 NEXT STEPS:")
        logger.info("1. Run the full pipeline: python main.py")
        logger.info("2. Start the API server: cd api && python prediction_api.py")
        logger.info("3. View API docs: http://localhost:8000/docs")
    else:
        logger.error("⚠️ Some tests failed. Check the logs above for details.")
        
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
