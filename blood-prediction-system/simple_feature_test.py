#!/usr/bin/env python3
"""
Simple test to isolate the feature selection issue.
"""

import pandas as pd
import numpy as np

def test_simple_feature_selection():
    """Test simple feature selection without complex logic."""
    
    # Create a simple test DataFrame
    print("Creating test DataFrame...")
    df = pd.DataFrame({
        'feature1': [1, 2, 3, 4, 5],
        'feature2': [10, 20, 30, 40, 50],
        'will_donate': [1, 1, 1, 1, 1]
    })
    
    print(f"Test DataFrame shape: {df.shape}")
    print(f"Test DataFrame columns: {list(df.columns)}")
    
    # Test simple feature selection
    print("Testing simple feature selection...")
    try:
        # Simple approach: just select existing columns
        feature_cols = ['feature1', 'feature2']
        target_col = 'will_donate'
        
        # Check if columns exist
        for col in feature_cols + [target_col]:
            if col not in df.columns:
                print(f"Column '{col}' not found!")
                return
        
        # Create feature DataFrame
        feature_df = df[feature_cols + [target_col]].copy()
        print(f"Feature DataFrame created: {feature_df.shape}")
        
        # Test DataFrame properties
        print(f"DataFrame empty: {feature_df.empty}")
        print(f"DataFrame length: {len(feature_df)}")
        
        # Test column access
        X = feature_df[feature_cols]
        y = feature_df[target_col]
        print(f"X shape: {X.shape}, y shape: {y.shape}")
        
        print("All tests passed!")
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_simple_feature_selection()





