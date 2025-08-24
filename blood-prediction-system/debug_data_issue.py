#!/usr/bin/env python3
"""
Debug script to identify data issues in the cleaned dataset.
"""

import pandas as pd
import numpy as np

def debug_data_issues():
    """Debug data issues in the cleaned dataset."""
    
    # Load the cleaned data
    try:
        df = pd.read_csv("data/processed/cleaned_blood_donation_data.csv")
        print(f"✅ Loaded cleaned data: {df.shape}")
    except Exception as e:
        print(f"❌ Failed to load cleaned data: {e}")
        return
    
    # Check for problematic string values in numerical columns
    print("\n🔍 Checking for problematic values in numerical columns...")
    
    numerical_cols = df.select_dtypes(include=[np.number]).columns
    print(f"Numerical columns: {list(numerical_cols)}")
    
    for col in numerical_cols:
        # Check for non-numeric values
        non_numeric_mask = pd.to_numeric(df[col], errors='coerce').isna()
        if non_numeric_mask.any():
            problematic_values = df[col][non_numeric_mask].unique()
            print(f"❌ Column '{col}' contains non-numeric values:")
            for val in problematic_values[:5]:  # Show first 5
                print(f"   - {val}")
            if len(problematic_values) > 5:
                print(f"   ... and {len(problematic_values) - 5} more")
    
    # Check for the specific problematic string
    print(f"\n🔍 Looking for the specific problematic string...")
    target_string = '\\xb1e2969f1c7e505220758381ae7d5995c4b26831ed3b26a914669626ea2fa7d4'
    
    for col in df.columns:
        if df[col].astype(str).str.contains(target_string, regex=False).any():
            print(f"❌ Found problematic string in column '{col}'")
            # Show the row
            mask = df[col].astype(str).str.contains(target_string, regex=False)
            problem_row = df[mask]
            print(f"   Row index: {problem_row.index[0]}")
            print(f"   Full row data:")
            for col_name, value in problem_row.iloc[0].items():
                print(f"     {col_name}: {value}")
    
    # Check data types and unique values for suspicious columns
    print(f"\n🔍 Checking data types and sample values...")
    for col in df.columns:
        dtype = df[col].dtype
        unique_count = df[col].nunique()
        sample_values = df[col].dropna().head(3).tolist()
        print(f"  {col}: {dtype} ({unique_count} unique) - Sample: {sample_values}")

if __name__ == "__main__":
    debug_data_issues()


