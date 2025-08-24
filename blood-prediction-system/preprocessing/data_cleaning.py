"""
Data Cleaning Module for Blood Donation Prediction System

This module handles data cleaning, validation, and preprocessing for the hackathon dataset.
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional
from datetime import datetime, timedelta
import logging
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class BloodDonationDataCleaner:
    """
    Comprehensive data cleaner for blood donation datasets.
    """
    
    def __init__(self, config: Dict):
        """
        Initialize the data cleaner with configuration.
        
        Args:
            config: Configuration dictionary containing cleaning parameters
        """
        self.config = config
        self.cleaning_stats = {}
        
    def load_raw_data(self, file_path: str) -> pd.DataFrame:
        """
        Load raw data from CSV file.
        
        Args:
            file_path: Path to the raw CSV file
            
        Returns:
            pd.DataFrame: Raw data loaded from CSV
        """
        try:
            logger.info(f"Loading raw data from {file_path}")
            df = pd.read_csv(file_path)
            logger.info(f"Loaded {len(df)} records with {len(df.columns)} columns")
            return df
        except Exception as e:
            logger.error(f"Error loading data: {e}")
            raise
    
    def clean_column_names(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Clean and standardize column names.
        
        Args:
            df: Input dataframe
            
        Returns:
            pd.DataFrame: Dataframe with cleaned column names
        """
        logger.info("Cleaning column names...")
        
        # Create a copy to avoid modifying original
        df_clean = df.copy()
        
        # Standardize column names
        column_mapping = {
            'user_id': 'donor_id',
            'bridge_id': 'recipient_id',
            'role': 'donor_role',
            'role_status': 'role_active',
            'bridge_status': 'recipient_active',
            'blood_group': 'blood_type',
            'bridge_gender': 'recipient_gender',
            'bridge_blood_group': 'recipient_blood_type',
            'quantity_required': 'units_needed',
            'last_transfusion_date': 'last_transfusion',
            'expected_next_transfusion_date': 'next_transfusion_expected',
            'registration_date': 'registration_date',
            'donor_type': 'donor_category',
            'last_contacted_date': 'last_contacted',
            'last_donation_date': 'last_donation',
            'next_eligible_date': 'next_eligible',
            'donations_till_date': 'total_donations',
            'eligibility_status': 'is_eligible',
            'cycle_of_donations': 'donation_cycle_days',
            'total_calls': 'total_contact_attempts',
            'frequency_in_days': 'contact_frequency_days',
            'status_of_bridge': 'recipient_status',
            'status': 'donor_status',
            'donated_earlier': 'has_donated_before',
            'last_bridge_donation_date': 'last_recipient_donation',
            'calls_to_donations_ratio': 'contact_to_donation_ratio',
            'user_donation_active_status': 'donor_active',
            'inactive_trigger_comment': 'inactivity_reason'
        }
        
        # Rename columns
        df_clean = df_clean.rename(columns=column_mapping)
        
        # Remove any columns that don't exist in the mapping
        existing_columns = [col for col in column_mapping.values() if col in df_clean.columns]
        df_clean = df_clean[existing_columns]
        
        logger.info(f"Cleaned column names. Final columns: {list(df_clean.columns)}")
        return df_clean
    
    def clean_data_types(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Convert data types to appropriate formats.
        
        Args:
            df: Input dataframe
            
        Returns:
            pd.DataFrame: Dataframe with proper data types
        """
        logger.info("Cleaning data types...")
        
        df_clean = df.copy()
        
        # Date columns
        date_columns = [
            'last_transfusion', 'next_transfusion_expected', 'registration_date',
            'last_contacted', 'last_donation', 'next_eligible',
            'last_recipient_donation'
        ]
        
        for col in date_columns:
            if col in df_clean.columns:
                df_clean[col] = pd.to_datetime(df_clean[col], errors='coerce')
        
        # Numeric columns
        numeric_columns = [
            'units_needed', 'total_donations', 'donation_cycle_days',
            'total_contact_attempts', 'contact_frequency_days',
            'contact_to_donation_ratio'
        ]
        
        for col in numeric_columns:
            if col in df_clean.columns:
                df_clean[col] = pd.to_numeric(df_clean[col], errors='coerce')
        
        # Boolean columns
        boolean_columns = [
            'role_active', 'recipient_active', 'is_eligible',
            'has_donated_before', 'donor_active'
        ]
        
        for col in boolean_columns:
            if col in df_clean.columns:
                df_clean[col] = df_clean[col].map({'true': True, 'false': False})
                df_clean[col] = df_clean[col].fillna(False)
        
        # Categorical columns
        categorical_columns = [
            'donor_role', 'blood_type', 'gender', 'recipient_gender',
            'recipient_blood_type', 'donor_category', 'recipient_status',
            'donor_status', 'inactivity_reason'
        ]
        
        for col in categorical_columns:
            if col in df_clean.columns:
                df_clean[col] = df_clean[col].astype('category')
        
        logger.info("Data types cleaned successfully")
        return df_clean
    
    def handle_missing_values(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Handle missing values according to configuration.
        
        Args:
            df: Input dataframe
            
        Returns:
            pd.DataFrame: Dataframe with handled missing values
        """
        logger.info("Handling missing values...")
        
        df_clean = df.copy()
        missing_stats = {}
        
        # Strategy: impute
        if self.config.get('data_cleaning', {}).get('handle_missing_values') == 'impute':
            
            # Numeric columns - fill with median
            numeric_columns = df_clean.select_dtypes(include=[np.number]).columns
            for col in numeric_columns:
                if df_clean[col].isnull().sum() > 0:
                    median_val = df_clean[col].median()
                    df_clean[col] = df_clean[col].fillna(median_val)
                    missing_stats[col] = f"Filled {df_clean[col].isnull().sum()} missing values with median: {median_val}"
            
            # Categorical columns - fill with mode
            categorical_columns = df_clean.select_dtypes(include=['category']).columns
            for col in categorical_columns:
                if df_clean[col].isnull().sum() > 0:
                    mode_val = df_clean[col].mode().iloc[0] if len(df_clean[col].mode()) > 0 else 'Unknown'
                    df_clean[col] = df_clean[col].fillna(mode_val)
                    missing_stats[col] = f"Filled {df_clean[col].isnull().sum()} missing values with mode: {mode_val}"
            
            # Date columns - fill with registration date or current date
            date_columns = df_clean.select_dtypes(include=['datetime64']).columns
            for col in date_columns:
                if df_clean[col].isnull().sum() > 0:
                    if col == 'registration_date':
                        # Use current date for missing registration dates
                        df_clean[col] = df_clean[col].fillna(pd.Timestamp.now())
                    else:
                        # Use registration date for other missing dates
                        df_clean[col] = df_clean[col].fillna(df_clean['registration_date'])
                    missing_stats[col] = f"Filled {df_clean[col].isnull().sum()} missing values with appropriate date"
        
        # Strategy: drop
        else:
            initial_rows = len(df_clean)
            df_clean = df_clean.dropna()
            dropped_rows = initial_rows - len(df_clean)
            missing_stats['overall'] = f"Dropped {dropped_rows} rows with missing values"
        
        self.cleaning_stats['missing_values'] = missing_stats
        logger.info(f"Missing values handled. Stats: {missing_stats}")
        return df_clean
    
    def detect_and_handle_outliers(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Detect and handle outliers using IQR method.
        
        Args:
            df: Input dataframe
            
        Returns:
            pd.DataFrame: Dataframe with outliers handled
        """
        logger.info("Detecting and handling outliers...")
        
        df_clean = df.copy()
        outlier_stats = {}
        
        if self.config.get('data_cleaning', {}).get('outlier_detection') == 'iqr':
            
            numeric_columns = df_clean.select_dtypes(include=[np.number]).columns
            
            for col in numeric_columns:
                Q1 = df_clean[col].quantile(0.25)
                Q3 = df_clean[col].quantile(0.75)
                IQR = Q3 - Q1
                
                lower_bound = Q1 - 1.5 * IQR
                upper_bound = Q3 + 1.5 * IQR
                
                outliers = df_clean[(df_clean[col] < lower_bound) | (df_clean[col] > upper_bound)]
                
                if len(outliers) > 0:
                    # Cap outliers at bounds instead of removing
                    df_clean[col] = df_clean[col].clip(lower=lower_bound, upper=upper_bound)
                    outlier_stats[col] = f"Capped {len(outliers)} outliers to range [{lower_bound:.2f}, {upper_bound:.2f}]"
        
        self.cleaning_stats['outliers'] = outlier_stats
        logger.info(f"Outliers handled. Stats: {outlier_stats}")
        return df_clean
    
    def validate_data_integrity(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, Dict]:
        """
        Validate data integrity and consistency.
        
        Args:
            df: Input dataframe
            
        Returns:
            Tuple[pd.DataFrame, Dict]: Cleaned dataframe and validation results
        """
        logger.info("Validating data integrity...")
        
        df_clean = df.copy()
        validation_results = {}
        
        # Validate blood types
        valid_blood_types = ['A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-']
        if 'blood_type' in df_clean.columns:
            invalid_blood_types = df_clean[~df_clean['blood_type'].isin(valid_blood_types)]['blood_type'].unique()
            if len(invalid_blood_types) > 0:
                logger.warning(f"Invalid blood types found: {invalid_blood_types}")
                # Clean blood type format
                df_clean['blood_type'] = df_clean['blood_type'].str.replace(' Positive', '+').str.replace(' Negative', '-')
                validation_results['blood_types'] = f"Cleaned {len(invalid_blood_types)} invalid blood type formats"
        
        # Validate coordinates
        if 'latitude' in df_clean.columns and 'longitude' in df_clean.columns:
            # Check for valid latitude (-90 to 90) and longitude (-180 to 180)
            invalid_coords = df_clean[
                (df_clean['latitude'] < -90) | (df_clean['latitude'] > 90) |
                (df_clean['longitude'] < -180) | (df_clean['longitude'] > 180)
            ]
            
            if len(invalid_coords) > 0:
                logger.warning(f"Invalid coordinates found: {len(invalid_coords)} records")
                # Remove invalid coordinates
                df_clean = df_clean[
                    (df_clean['latitude'] >= -90) & (df_clean['latitude'] <= 90) &
                    (df_clean['longitude'] >= -180) & (df_clean['longitude'] <= 180)
                ]
                validation_results['coordinates'] = f"Removed {len(invalid_coords)} records with invalid coordinates"
        
        # Validate dates
        if 'registration_date' in df_clean.columns:
            future_dates = df_clean[df_clean['registration_date'] > pd.Timestamp.now()]
            if len(future_dates) > 0:
                logger.warning(f"Future registration dates found: {len(future_dates)} records")
                # Cap future dates to current date
                df_clean['registration_date'] = df_clean['registration_date'].clip(upper=pd.Timestamp.now())
                validation_results['dates'] = f"Capped {len(future_dates)} future registration dates"
        
        # Validate numeric ranges
        if 'total_donations' in df_clean.columns:
            negative_donations = df_clean[df_clean['total_donations'] < 0]
            if len(negative_donations) > 0:
                logger.warning(f"Negative donation counts found: {len(negative_donations)} records")
                df_clean['total_donations'] = df_clean['total_donations'].clip(lower=0)
                validation_results['donations'] = f"Fixed {len(negative_donations)} negative donation counts"
        
        self.cleaning_stats['validation'] = validation_results
        logger.info(f"Data validation completed. Results: {validation_results}")
        return df_clean, validation_results
    
    def clean_dataset(self, file_path: str) -> Tuple[pd.DataFrame, Dict]:
        """
        Complete data cleaning pipeline.
        
        Args:
            file_path: Path to raw data file
            
        Returns:
            Tuple[pd.DataFrame, Dict]: Cleaned dataframe and cleaning statistics
        """
        logger.info("Starting complete data cleaning pipeline...")
        
        # Load raw data
        df = self.load_raw_data(file_path)
        
        # Clean column names
        df = self.clean_column_names(df)
        
        # Clean data types
        df = self.clean_data_types(df)
        
        # Handle missing values
        df = self.handle_missing_values(df)
        
        # Detect and handle outliers
        df = self.detect_and_handle_outliers(df)
        
        # Validate data integrity
        df, validation_results = self.validate_data_integrity(df)
        
        # Final statistics
        final_stats = {
            'initial_rows': len(self.load_raw_data(file_path)),
            'final_rows': len(df),
            'rows_removed': len(self.load_raw_data(file_path)) - len(df),
            'cleaning_details': self.cleaning_stats
        }
        
        logger.info(f"Data cleaning completed. Final dataset: {len(df)} rows, {len(df.columns)} columns")
        logger.info(f"Cleaning statistics: {final_stats}")
        
        return df, final_stats
    
    def save_cleaned_data(self, df: pd.DataFrame, output_path: str) -> None:
        """
        Save cleaned data to file.
        
        Args:
            df: Cleaned dataframe
            output_path: Path to save cleaned data
        """
        try:
            # Create directory if it doesn't exist
            Path(output_path).parent.mkdir(parents=True, exist_ok=True)
            
            df.to_csv(output_path, index=False)
            logger.info(f"Cleaned data saved to {output_path}")
        except Exception as e:
            logger.error(f"Error saving cleaned data: {e}")
            raise

def main():
    """Main function to run data cleaning pipeline."""
    
    # Example configuration
    config = {
        'data_cleaning': {
            'handle_missing_values': 'impute',
            'outlier_detection': 'iqr',
            'date_format': '%Y-%m-%d %H:%M:%S.%f'
        }
    }
    
    # Initialize cleaner
    cleaner = BloodDonationDataCleaner(config)
    
    # Run cleaning pipeline
    input_file = "../ml/Hackathon Data.csv"
    output_file = "data/processed/cleaned_blood_donation_data.csv"
    
    try:
        cleaned_df, stats = cleaner.clean_dataset(input_file)
        cleaner.save_cleaned_data(cleaned_df, output_file)
        
        print("🎉 Data cleaning completed successfully!")
        print(f"📊 Final dataset: {len(cleaned_df)} rows, {len(cleaned_df.columns)} columns")
        print(f"📁 Saved to: {output_file}")
        
    except Exception as e:
        print(f"❌ Error during data cleaning: {e}")
        raise

if __name__ == "__main__":
    main()

