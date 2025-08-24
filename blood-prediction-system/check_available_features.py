#!/usr/bin/env python3
"""
Check what features are actually available and create a working configuration.
"""

import pandas as pd
import yaml

def check_available_features():
    """Check what features are actually available."""
    
    # Load engineered features
    features_path = "data/processed/engineered_features.csv"
    try:
        df = pd.read_csv(features_path)
        print(f"✅ Engineered features loaded: {df.shape}")
    except Exception as e:
        print(f"❌ Error loading engineered features: {e}")
        return
    
    # Check what features are available
    print("\nAvailable features by category:")
    
    # RFMT-like features
    rfmt_features = [col for col in df.columns if any(x in col.lower() for x in ['rfmt', 'recency', 'frequency', 'monetary', 'time'])]
    print(f"RFMT features: {rfmt_features}")
    
    # Geospatial features
    geo_features = [col for col in df.columns if any(x in col.lower() for x in ['lat', 'long', 'density', 'cluster', 'urban'])]
    print(f"Geospatial features: {geo_features}")
    
    # Temporal features
    temp_features = [col for col in df.columns if any(x in col.lower() for x in ['month', 'day', 'season', 'days_since'])]
    print(f"Temporal features: {temp_features}")
    
    # Blood group features
    blood_features = [col for col in df.columns if any(x in col.lower() for x in ['blood', 'rh', 'compatibility', 'universal'])]
    print(f"Blood group features: {blood_features}")
    
    # Engagement features
    engagement_features = [col for col in df.columns if any(x in col.lower() for x in ['contact', 'donation', 'loyalty', 'engagement'])]
    print(f"Engagement features: {engagement_features}")
    
    # Encoded features
    encoded_features = [col for col in df.columns if col.endswith('_encoded')]
    print(f"Encoded features: {encoded_features}")
    
    # Numerical features
    numerical_features = df.select_dtypes(include=['float64', 'int64']).columns.tolist()
    print(f"Numerical features: {numerical_features}")
    
    # Create a working configuration
    config = {
        'models': {
            'donor_prediction': {
                'features': {
                    'rfmt': {
                        'recency_days': 'rfmt_score' in df.columns,
                        'frequency_rate': 'donation_frequency' in df.columns,
                        'monetary_volume': 'total_donations' in df.columns,
                        'time_since_first': 'days_since_registration' in df.columns
                    },
                    'geospatial': {
                        'latitude': False,  # Not available
                        'longitude': False,  # Not available
                        'donor_density': False,  # Not available
                        'distance_to_drive': False  # Not available
                    },
                    'temporal': {
                        'month': 'registration_month' in df.columns,
                        'day_of_week': 'registration_day_of_week' in df.columns,
                        'season': False,  # Not available
                        'holiday': False  # Not available
                    },
                    'blood_group': {
                        'blood_type': 'blood_type_encoded' in df.columns,
                        'rh_factor': False,  # Not available
                        'compatibility_score': 'blood_compatibility' in df.columns
                    }
                }
            }
        }
    }
    
    print(f"\nWorking configuration created with available features")
    return config

if __name__ == "__main__":
    check_available_features()





