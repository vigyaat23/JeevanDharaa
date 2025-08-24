#!/usr/bin/env python3
"""
Check the actual distribution of days_since_last_donation to create a balanced target variable.
"""

import pandas as pd
import numpy as np

def check_target_distribution():
    """Check the distribution of potential target variables."""
    
    # Load engineered features
    features_path = "data/processed/engineered_features.csv"
    try:
        df = pd.read_csv(features_path)
        print(f"✅ Engineered features loaded: {df.shape}")
    except Exception as e:
        print(f"❌ Error loading engineered features: {e}")
        return
    
    # Check days_since_last_donation distribution
    if 'days_since_last_donation' in df.columns:
        print("\nDays since last donation distribution:")
        print(f"Min: {df['days_since_last_donation'].min()}")
        print(f"Max: {df['days_since_last_donation'].max()}")
        print(f"Mean: {df['days_since_last_donation'].mean():.2f}")
        print(f"Median: {df['days_since_last_donation'].median():.2f}")
        
        # Check percentiles
        percentiles = [10, 25, 50, 75, 90]
        for p in percentiles:
            value = df['days_since_last_donation'].quantile(p/100)
            print(f"{p}th percentile: {value:.2f}")
        
        # Test different thresholds
        thresholds = [30, 60, 90, 120, 180, 365]
        print("\nTesting different thresholds for target variable:")
        for threshold in thresholds:
            target = (df['days_since_last_donation'] <= threshold).astype(int)
            class_counts = target.value_counts()
            print(f"Threshold {threshold} days: {class_counts.to_dict()}")
    
    # Check RFMT score distribution
    if 'rfmt_score' in df.columns:
        print("\nRFMT score distribution:")
        print(f"Min: {df['rfmt_score'].min()}")
        print(f"Max: {df['rfmt_score'].max()}")
        print(f"Mean: {df['rfmt_score'].mean():.2f}")
        print(f"Median: {df['rfmt_score'].median():.2f}")
        
        # Test different thresholds
        thresholds = [0.3, 0.4, 0.5, 0.6, 0.7, 0.8]
        print("\nTesting different RFMT thresholds for target variable:")
        for threshold in thresholds:
            target = (df['rfmt_score'] >= threshold).astype(int)
            class_counts = target.value_counts()
            print(f"Threshold {threshold}: {class_counts.to_dict()}")
    
    # Check contact effectiveness distribution
    if 'contact_effectiveness' in df.columns:
        print("\nContact effectiveness distribution:")
        print(f"Min: {df['contact_effectiveness'].min()}")
        print(f"Max: {df['contact_effectiveness'].max()}")
        print(f"Mean: {df['contact_effectiveness'].mean():.2f}")
        print(f"Median: {df['contact_effectiveness'].median():.2f}")
        
        # Test different thresholds
        thresholds = [0.1, 0.2, 0.3, 0.4, 0.5]
        print("\nTesting different contact effectiveness thresholds for target variable:")
        for threshold in thresholds:
            target = (df['contact_effectiveness'] >= threshold).astype(int)
            class_counts = target.value_counts()
            print(f"Threshold {threshold}: {class_counts.to_dict()}")

if __name__ == "__main__":
    check_target_distribution()





