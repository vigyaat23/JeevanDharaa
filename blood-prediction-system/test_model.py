#!/usr/bin/env python3
"""
Test script to isolate the model training issue.
"""

import sys
import pandas as pd
import yaml
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.append(str(project_root))

# Import project modules
from models.donor_prediction.donor_availability_model import DonorAvailabilityPredictor

def main():
    """Test the model training step by step."""
    
    # Load configuration
    config_path = "config/model_config.yaml"
    try:
        with open(config_path, 'r') as f:
            config = yaml.safe_load(f)
        print("✅ Configuration loaded successfully")
    except Exception as e:
        print(f"❌ Failed to load configuration: {e}")
        return
    
    # Load engineered features
    features_path = "data/processed/engineered_features.csv"
    try:
        df = pd.read_csv(features_path)
        print(f"✅ Engineered features loaded: {df.shape}")
    except Exception as e:
        print(f"❌ Failed to load engineered features: {e}")
        return
    
    # Initialize predictor
    try:
        predictor = DonorAvailabilityPredictor(config)
        print("✅ Predictor initialized successfully")
    except Exception as e:
        print(f"❌ Failed to initialize predictor: {e}")
        return
    
    # Test target variable preparation
    try:
        print("🔄 Testing target variable preparation...")
        df_with_target = predictor.prepare_target_variable(df)
        print(f"✅ Target variable prepared: {df_with_target.shape}")
        print(f"   Target distribution: {df_with_target['will_donate'].value_counts().to_dict()}")
    except Exception as e:
        print(f"❌ Target variable preparation failed: {e}")
        return
    
    # Test feature selection
    try:
        print("🔄 Testing feature selection...")
        feature_df, feature_columns = predictor.select_features(df_with_target)
        print(f"✅ Feature selection completed: {feature_df.shape}")
        print(f"   Selected features: {len(feature_columns)}")
    except Exception as e:
        print(f"❌ Feature selection failed: {e}")
        return
    
    # Test model training
    try:
        print("🔄 Testing model training...")
        training_results = predictor.train_model(df_with_target)
        print("✅ Model training completed successfully!")
    except Exception as e:
        print(f"❌ Model training failed: {e}")
        import traceback
        traceback.print_exc()
        return
    
    print("🎉 All tests passed successfully!")

if __name__ == "__main__":
    main()




