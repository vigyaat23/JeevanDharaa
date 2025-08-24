#!/usr/bin/env python3
"""
Quick Start Script for Blood Donation Prediction System

This script provides a quick demonstration of the system's capabilities
without running the full pipeline.
"""

import os
import sys
import logging
from pathlib import Path
import pandas as pd
import numpy as np

# Add project root to path
project_root = Path(__file__).parent
sys.path.append(str(project_root))

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def check_dataset():
    """Check if the hackathon dataset is available."""
    logger.info("🔍 Checking dataset availability...")
    
    # Check for the hackathon dataset
    dataset_paths = [
        "../ml/Hackathon Data.csv",
        "data/raw/Hackathon Data.csv",
        "ml/Hackathon Data.csv"
    ]
    
    for path in dataset_paths:
        if Path(path).exists():
            logger.info(f"✅ Dataset found at: {path}")
            
            # Load a sample to check structure
            try:
                df = pd.read_csv(path, nrows=5)
                logger.info(f"📊 Dataset preview:")
                logger.info(f"   Shape: {df.shape}")
                logger.info(f"   Columns: {list(df.columns)}")
                logger.info(f"   Sample data:")
                for i, row in df.iterrows():
                    logger.info(f"     Row {i}: {dict(row)}")
                return path
            except Exception as e:
                logger.error(f"❌ Error reading dataset: {e}")
                continue
    
    logger.error("❌ Dataset not found in any expected location")
    return None

def demonstrate_data_cleaning():
    """Demonstrate data cleaning functionality."""
    logger.info("\n🧹 Demonstrating data cleaning...")
    
    try:
        from preprocessing.data_cleaning import BloodDonationDataCleaner
        
        # Create sample configuration
        config = {
            'data_cleaning': {
                'handle_missing_values': 'impute',
                'outlier_detection': 'iqr',
                'date_format': '%Y-%m-%d %H:%M:%S.%f'
            }
        }
        
        # Initialize cleaner
        cleaner = BloodDonationDataCleaner(config)
        logger.info("✅ Data cleaner initialized successfully")
        
        # Create sample data for demonstration
        sample_data = pd.DataFrame({
            'user_id': ['user1', 'user2', 'user3'],
            'blood_group': ['A Positive', 'O Positive', 'B Positive'],
            'gender': ['Male', 'Female', 'Male'],
            'latitude': [17.3922792, 17.3877306, 17.3850],
            'longitude': [78.4602749, 78.4764393, 78.4867],
            'total_donations': [5, 3, 7],
            'registration_date': ['2020-04-18 10:27:00.000', '2020-05-02 22:09:38.000', '2020-06-15 14:30:00.000']
        })
        
        logger.info(f"📊 Sample data created: {sample_data.shape}")
        
        # Demonstrate column cleaning
        cleaned_df = cleaner.clean_column_names(sample_data)
        logger.info(f"✅ Column names cleaned: {list(cleaned_df.columns)}")
        
        # Demonstrate data type cleaning
        cleaned_df = cleaner.clean_data_types(cleaned_df)
        logger.info(f"✅ Data types cleaned")
        
        logger.info("🎉 Data cleaning demonstration completed!")
        return True
        
    except Exception as e:
        logger.error(f"❌ Data cleaning demonstration failed: {e}")
        return False

def demonstrate_feature_engineering():
    """Demonstrate feature engineering functionality."""
    logger.info("\n🔧 Demonstrating feature engineering...")
    
    try:
        from preprocessing.feature_engineering import BloodDonationFeatureEngineer
        
        # Create sample configuration
        config = {
            'feature_engineering': {
                'rfmt_features': True,
                'geospatial_features': True,
                'temporal_features': True,
                'blood_group_features': True
            },
            'geospatial': {
                'max_clusters': 3
            }
        }
        
        # Initialize feature engineer
        engineer = BloodDonationFeatureEngineer(config)
        logger.info("✅ Feature engineer initialized successfully")
        
        # Create sample data for demonstration
        sample_data = pd.DataFrame({
            'donor_id': ['user1', 'user2', 'user3'],
            'blood_type': ['A+', 'O+', 'B+'],
            'gender': ['Male', 'Female', 'Male'],
            'latitude': [17.3922792, 17.3877306, 17.3850],
            'longitude': [78.4602749, 78.4764393, 78.4867],
            'total_donations': [5, 3, 7],
            'registration_date': pd.to_datetime(['2020-04-18', '2020-05-02', '2020-06-15']),
            'last_donation': pd.to_datetime(['2024-01-15', '2024-02-20', '2024-03-10']),
            'last_contacted': pd.to_datetime(['2024-01-10', '2024-02-15', '2024-03-05']),
            'total_contact_attempts': [8, 5, 12],
            'donor_active': [True, True, False],
            'is_eligible': [True, True, False]
        })
        
        logger.info(f"📊 Sample data created: {sample_data.shape}")
        
        # Demonstrate RFMT features
        df_with_rfmt = engineer.engineer_donor_behavior_features(sample_data)
        logger.info(f"✅ RFMT features created: {[col for col in df_with_rfmt.columns if 'rfmt' in col.lower()]}")
        
        # Demonstrate geospatial features
        df_with_geo = engineer.engineer_demographic_features(df_with_rfmt)
        logger.info(f"✅ Geospatial features created: {[col for col in df_with_geo.columns if 'geo' in col.lower() or 'density' in col.lower()]}")
        
        # Demonstrate blood group features
        df_with_blood = engineer.engineer_blood_compatibility_features(df_with_geo)
        logger.info(f"✅ Blood group features created: {[col for col in df_with_blood.columns if 'blood' in col.lower()]}")
        
        logger.info(f"🎉 Feature engineering demonstration completed! Final shape: {df_with_blood.shape}")
        return True
        
    except Exception as e:
        logger.error(f"❌ Feature engineering demonstration failed: {e}")
        return False

def demonstrate_model_prediction():
    """Demonstrate model prediction functionality."""
    logger.info("\n🤖 Demonstrating model prediction...")
    
    try:
        from models.donor_prediction.donor_availability_model import DonorAvailabilityPredictor
        
        # Create sample configuration
        config = {
            'models': {
                'donor_prediction': {
                    'hyperparameters': {
                        'n_estimators': 100,
                        'max_depth': 4,
                        'learning_rate': 0.1,
                        'random_state': 42
                    },
                    'training': {
                        'test_size': 0.2,
                        'validation_size': 0.1
                    }
                }
            }
        }
        
        # Initialize predictor
        predictor = DonorAvailabilityPredictor(config)
        logger.info("✅ Donor predictor initialized successfully")
        
        # Create sample data for demonstration
        sample_data = pd.DataFrame({
            'donor_id': ['user1', 'user2', 'user3'],
            'blood_type': ['A+', 'O+', 'B+'],
            'gender': ['Male', 'Female', 'Male'],
            'latitude': [17.3922792, 17.3877306, 17.3850],
            'longitude': [78.4602749, 78.4764393, 78.4867],
            'total_donations': [5, 3, 7],
            'registration_date': pd.to_datetime(['2020-04-18', '2020-05-02', '2020-06-15']),
            'last_donation': pd.to_datetime(['2024-01-15', '2024-02-20', '2024-03-10']),
            'last_contacted': pd.to_datetime(['2024-01-10', '2024-02-15', '2024-03-05']),
            'total_contact_attempts': [8, 5, 12],
            'donor_active': [True, True, False],
            'is_eligible': [True, True, False],
            'days_since_last_donation': [30, 45, 60],
            'rfmt_score': [0.8, 0.6, 0.4],
            'donor_loyalty_score': [0.9, 0.7, 0.5],
            'contact_effectiveness': [0.6, 0.6, 0.6],
            'blood_type_demand': [0.8, 0.9, 0.7],
            'is_thalassemia_compatible': [False, False, False]
        })
        
        logger.info(f"📊 Sample data created: {sample_data.shape}")
        
        # Demonstrate target variable preparation
        df_with_target = predictor.prepare_target_variable(sample_data)
        logger.info(f"✅ Target variable prepared: {df_with_target['will_donate'].value_counts().to_dict()}")
        
        # Demonstrate feature selection
        feature_df, feature_columns = predictor.select_features(df_with_target)
        logger.info(f"✅ Features selected: {len(feature_columns)} features")
        
        logger.info("🎉 Model prediction demonstration completed!")
        logger.info("Note: Full model training requires the complete dataset")
        return True
        
    except Exception as e:
        logger.error(f"❌ Model prediction demonstration failed: {e}")
        return False

def demonstrate_api_endpoints():
    """Demonstrate API endpoint functionality."""
    logger.info("\n🌐 Demonstrating API endpoints...")
    
    try:
        # Check if FastAPI is available
        try:
            import fastapi
            logger.info("✅ FastAPI is available")
        except ImportError:
            logger.warning("⚠️ FastAPI not installed. Install with: pip install fastapi uvicorn")
            return False
        
        # Show API endpoint structure
        api_endpoints = [
            "POST /predict/donor-availability - Predict donor availability",
            "POST /predict/blood-demand - Forecast blood demand",
            "POST /optimal-drive-locations - Get optimal drive locations",
            "POST /match-donor-recipient - Match donors to recipients",
            "GET /donor-density-heatmap - Get donor density heatmap",
            "POST /train-model - Train/retrain the model",
            "GET /health - Health check"
        ]
        
        logger.info("📋 Available API endpoints:")
        for endpoint in api_endpoints:
            logger.info(f"   {endpoint}")
        
        logger.info("\n🚀 To start the API server:")
        logger.info("   cd api")
        logger.info("   python prediction_api.py")
        logger.info("   # Or: uvicorn prediction_api:app --reload --host 0.0.0.0 --port 8000")
        
        logger.info("🎉 API demonstration completed!")
        return True
        
    except Exception as e:
        logger.error(f"❌ API demonstration failed: {e}")
        return False

def main():
    """Main function to run all demonstrations."""
    logger.info("🚀 Blood Donation Prediction System - Quick Start")
    logger.info("=" * 60)
    
    # Check dataset
    dataset_path = check_dataset()
    
    if not dataset_path:
        logger.warning("⚠️ Dataset not found. Some demonstrations may not work properly.")
        logger.info("💡 Please ensure the hackathon dataset is available in the expected location.")
    
    # Run demonstrations
    demonstrations = [
        ("Data Cleaning", demonstrate_data_cleaning),
        ("Feature Engineering", demonstrate_feature_engineering),
        ("Model Prediction", demonstrate_model_prediction),
        ("API Endpoints", demonstrate_api_endpoints)
    ]
    
    results = {}
    for demo_name, demo_func in demonstrations:
        logger.info(f"\n{'='*20} {demo_name} {'='*20}")
        try:
            results[demo_name] = demo_func()
        except Exception as e:
            logger.error(f"❌ {demo_name} failed with error: {e}")
            results[demo_name] = False
    
    # Summary
    logger.info("\n" + "="*60)
    logger.info("📊 QUICK START SUMMARY")
    logger.info("="*60)
    
    for demo_name, success in results.items():
        status = "✅ PASSED" if success else "❌ FAILED"
        logger.info(f"{demo_name}: {status}")
    
    passed_count = sum(results.values())
    total_count = len(results)
    
    logger.info(f"\nOverall: {passed_count}/{total_count} demonstrations passed")
    
    if passed_count == total_count:
        logger.info("🎉 All demonstrations completed successfully!")
        logger.info("🚀 You're ready to run the full pipeline!")
    else:
        logger.warning("⚠️ Some demonstrations failed. Check the logs above for details.")
    
    # Next steps
    logger.info("\n📋 NEXT STEPS:")
    logger.info("1. Install required dependencies: pip install -r requirements.txt")
    logger.info("2. Run the full pipeline: python main.py")
    logger.info("3. Start the API server: cd api && python prediction_api.py")
    logger.info("4. View API documentation: http://localhost:8000/docs")
    
    logger.info("\n🔗 For more information, see the README.md file")
    logger.info("🎯 Happy predicting!")

if __name__ == "__main__":
    main()






