#!/usr/bin/env python3
"""
Simple test to isolate the DataFrame issue.
"""

import pandas as pd
import numpy as np

def test_dataframe_operations():
    """Test basic DataFrame operations."""
    
    # Create a simple test DataFrame
    print("Creating test DataFrame...")
    df = pd.DataFrame({
        'feature1': [1, 2, 3, 4, 5],
        'feature2': [10, 20, 30, 40, 50],
        'will_donate': [1, 1, 1, 1, 1]
    })
    
    print(f"Test DataFrame shape: {df.shape}")
    print(f"Test DataFrame columns: {list(df.columns)}")
    
    # Test target variable access
    print("Testing target variable access...")
    target_col = 'will_donate'
    if target_col in df.columns:
        print(f"Target column found: {df[target_col].value_counts().to_dict()}")
    else:
        print("Target column not found!")
    
    # Test feature selection
    print("Testing feature selection...")
    feature_cols = ['feature1', 'feature2']
    try:
        feature_df = df[feature_cols + [target_col]].copy()
        print(f"Feature DataFrame created: {feature_df.shape}")
    except Exception as e:
        print(f"Error creating feature DataFrame: {e}")
        return
    
    # Test DataFrame properties
    print("Testing DataFrame properties...")
    print(f"DataFrame empty: {feature_df.empty}")
    print(f"DataFrame length: {len(feature_df)}")
    
    print("All tests passed!")

if __name__ == "__main__":
    test_dataframe_operations()




