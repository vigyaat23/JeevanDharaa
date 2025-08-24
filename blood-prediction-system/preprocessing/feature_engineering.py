"""
Feature Engineering Module for Blood Donation Prediction System

This module handles feature engineering, transformation, and selection
for the blood donation prediction model.
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional, Any
from datetime import datetime, timedelta
import logging
from pathlib import Path
from sklearn.preprocessing import StandardScaler, LabelEncoder, OneHotEncoder
from sklearn.feature_selection import SelectKBest, f_classif, mutual_info_classif
from sklearn.decomposition import PCA

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class BloodDonationFeatureEngineer:
    """
    Comprehensive feature engineer for blood donation datasets.
    """
    
    def __init__(self, config: Dict):
        """
        Initialize the feature engineer with configuration.
        
        Args:
            config: Configuration dictionary containing feature engineering parameters
        """
        self.config = config
        self.feature_stats = {}
        self.scalers = {}
        self.encoders = {}
        self.feature_columns = []
        self.categorical_columns = []
        self.numerical_columns = []
        
    def engineer_temporal_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Create temporal features from date columns.
        
        Args:
            df: Input dataframe
            
        Returns:
            pd.DataFrame: Dataframe with temporal features
        """
        logger.info("Engineering temporal features...")
        
        df_features = df.copy()
        
        # Convert date columns to datetime if they exist
        date_columns = [
            'registration_date', 'last_donation', 'next_eligible',
            'last_contacted', 'last_transfusion', 'next_transfusion_expected'
        ]
        
        for col in date_columns:
            if col in df_features.columns:
                try:
                    df_features[col] = pd.to_datetime(df_features[col], errors='coerce')
                except:
                    logger.warning(f"Could not convert {col} to datetime")
        
        # Create temporal features
        if 'registration_date' in df_features.columns:
            df_features['days_since_registration'] = (
                datetime.now() - df_features['registration_date']
            ).dt.days
            
        if 'last_donation' in df_features.columns:
            df_features['days_since_last_donation'] = (
                datetime.now() - df_features['last_donation']
            ).dt.days
            
        if 'last_contacted' in df_features.columns:
            df_features['days_since_last_contact'] = (
                datetime.now() - df_features['last_contacted']
            ).dt.days
            
        if 'last_transfusion' in df_features.columns:
            df_features['days_since_last_transfusion'] = (
                datetime.now() - df_features['last_transfusion']
            ).dt.days
        
        # Create cyclical features for seasonality
        if 'registration_date' in df_features.columns:
            df_features['registration_month'] = df_features['registration_date'].dt.month
            df_features['registration_day_of_week'] = df_features['registration_date'].dt.dayofweek
            
        if 'last_donation' in df_features.columns:
            df_features['last_donation_month'] = df_features['last_donation'].dt.month
            df_features['last_donation_day_of_week'] = df_features['last_donation'].dt.dayofweek
        
        return df_features
    
    def engineer_donor_behavior_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Create features related to donor behavior and patterns.
        
        Args:
            df: Input dataframe
            
        Returns:
            pd.DataFrame: Dataframe with behavior features
        """
        logger.info("Engineering donor behavior features...")
        
        df_features = df.copy()
        
        # Donation frequency features
        if 'total_donations' in df_features.columns and 'days_since_registration' in df_features.columns:
            df_features['donation_frequency'] = df_features['total_donations'] / (df_features['days_since_registration'] / 365.25)
            
        # Contact effectiveness
        if 'total_contact_attempts' in df_features.columns and 'total_donations' in df_features.columns:
            df_features['contact_effectiveness'] = df_features['total_donations'] / (df_features['total_contact_attempts'] + 1)
            
        # Donor loyalty score (RFMT-like)
        if 'total_donations' in df_features.columns and 'days_since_last_donation' in df_features.columns:
            # Recency: inverse of days since last donation
            max_days = df_features['days_since_last_donation'].max()
            df_features['recency_score'] = 1 - (df_features['days_since_last_donation'] / max_days)
            
            # Frequency: normalized total donations
            df_features['frequency_score'] = df_features['total_donations'] / df_features['total_donations'].max()
            
            # Monetary: could be blood units donated (if available)
            if 'units_needed' in df_features.columns:
                df_features['monetary_score'] = df_features['units_needed'] / df_features['units_needed'].max()
            else:
                df_features['monetary_score'] = df_features['total_donations'] / df_features['total_donations'].max()
            
            # Time: days since registration
            max_registration_days = df_features['days_since_registration'].max()
            df_features['time_score'] = 1 - (df_features['days_since_registration'] / max_registration_days)
            
            # Combined RFMT score
            df_features['rfmt_score'] = (
                df_features['recency_score'] * 0.4 +
                df_features['frequency_score'] * 0.3 +
                df_features['monetary_score'] * 0.2 +
                df_features['time_score'] * 0.1
            )
        
        # Donor engagement score
        if 'donor_active' in df_features.columns and 'role_active' in df_features.columns:
            df_features['engagement_score'] = (
                df_features['donor_active'].astype(int) * 0.6 +
                df_features['role_active'].astype(int) * 0.4
            )
        
        return df_features
    
    def engineer_blood_compatibility_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Create features related to blood type compatibility and matching.
        
        Args:
            df: Input dataframe
            
        Returns:
            pd.DataFrame: Dataframe with compatibility features
        """
        logger.info("Engineering blood compatibility features...")
        
        df_features = df.copy()
        
        # Blood type encoding
        if 'blood_type' in df_features.columns:
            blood_type_mapping = {
                'A+': 1, 'A-': 2, 'B+': 3, 'B-': 4,
                'AB+': 5, 'AB-': 6, 'O+': 7, 'O-': 8
            }
            df_features['blood_type_encoded'] = df_features['blood_type'].map(blood_type_mapping)
            
        if 'recipient_blood_type' in df_features.columns:
            recipient_blood_type_mapping = {
                'A+': 1, 'A-': 2, 'B+': 3, 'B-': 4,
                'AB+': 5, 'AB-': 6, 'O+': 7, 'O-': 8
            }
            df_features['recipient_blood_type_encoded'] = df_features['recipient_blood_type'].map(recipient_blood_type_mapping)
        
        # Blood compatibility score
        if 'blood_type_encoded' in df_features.columns and 'recipient_blood_type_encoded' in df_features.columns:
            df_features['blood_compatibility'] = (
                df_features['blood_type_encoded'] == df_features['recipient_blood_type_encoded']
            ).astype(int)
        
        # Universal donor/recipient indicators
        if 'blood_type' in df_features.columns:
            df_features['is_universal_donor'] = (df_features['blood_type'] == 'O-').astype(int)
            df_features['is_universal_recipient'] = (df_features['blood_type'] == 'AB+').astype(int)
        
        return df_features
    
    def engineer_demographic_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Create demographic and categorical features.
        
        Args:
            df: Input dataframe
            
        Returns:
            pd.DataFrame: Dataframe with demographic features
        """
        logger.info("Engineering demographic features...")
        
        df_features = df.copy()
        
        # Gender encoding
        if 'donor_gender' in df_features.columns:
            gender_mapping = {'Male': 1, 'Female': 0}
            df_features['donor_gender_encoded'] = df_features['donor_gender'].map(gender_mapping)
            
        if 'recipient_gender' in df_features.columns:
            recipient_gender_mapping = {'Male': 1, 'Female': 0}
            df_features['recipient_gender_encoded'] = df_features['recipient_gender'].map(recipient_gender_mapping)
        
        # Donor category encoding
        if 'donor_category' in df_features.columns:
            category_mapping = {
                'Regular': 1, 'Occasional': 2, 'First-time': 3,
                'Emergency': 4, 'Voluntary': 5
            }
            df_features['donor_category_encoded'] = df_features['donor_category'].map(category_mapping)
        
        # Status encoding
        if 'donor_status' in df_features.columns:
            status_mapping = {
                'Active': 1, 'Inactive': 0, 'Suspended': -1,
                'Pending': 0.5, 'Verified': 1
            }
            df_features['donor_status_encoded'] = df_features['donor_status'].map(status_mapping)
        
        return df_features
    
    def handle_missing_values(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Handle missing values in the dataset.
        
        Args:
            df: Input dataframe
            
        Returns:
            pd.DataFrame: Dataframe with handled missing values
        """
        logger.info("Handling missing values...")
        
        df_clean = df.copy()
        
        # Numerical columns: fill with median
        numerical_cols = df_clean.select_dtypes(include=[np.number]).columns
        for col in numerical_cols:
            if df_clean[col].isnull().sum() > 0:
                median_val = df_clean[col].median()
                df_clean[col] = df_clean[col].fillna(median_val)
                logger.info(f"Filled missing values in {col} with median: {median_val}")
        
        # Categorical columns: fill with mode
        categorical_cols = df_clean.select_dtypes(include=['object']).columns
        for col in categorical_cols:
            if df_clean[col].isnull().sum() > 0:
                mode_val = df_clean[col].mode()[0] if len(df_clean[col].mode()) > 0 else 'Unknown'
                df_clean[col] = df_clean[col].fillna(mode_val)
                logger.info(f"Filled missing values in {col} with mode: {mode_val}")
        
        return df_clean
    
    def encode_categorical_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Encode categorical features for machine learning.
        
        Args:
            df: Input dataframe
            
        Returns:
            pd.DataFrame: Dataframe with encoded categorical features
        """
        logger.info("Encoding categorical features...")
        
        df_encoded = df.copy()
        
        # Identify categorical columns
        categorical_cols = df_encoded.select_dtypes(include=['object']).columns
        
        for col in categorical_cols:
            if col in df_encoded.columns and df_encoded[col].nunique() < 50:  # Only encode if not too many unique values
                # Create label encoder
                le = LabelEncoder()
                df_encoded[f'{col}_encoded'] = le.fit_transform(df_encoded[col].astype(str))
                self.encoders[col] = le
                
                logger.info(f"Encoded {col} with {df_encoded[col].nunique()} unique values")
        
        return df_encoded
    
    def scale_numerical_features(self, df: pd.DataFrame, fit: bool = True) -> pd.DataFrame:
        """
        Scale numerical features using StandardScaler.
        
        Args:
            df: Input dataframe
            fit: Whether to fit the scaler (True for training, False for inference)
            
        Returns:
            pd.DataFrame: Dataframe with scaled numerical features
        """
        logger.info("Scaling numerical features...")
        
        df_scaled = df.copy()
        
        # Identify numerical columns (excluding encoded categoricals and target)
        numerical_cols = df_scaled.select_dtypes(include=[np.number]).columns
        numerical_cols = [col for col in numerical_cols if not col.endswith('_encoded') and col != 'will_donate']
        
        if len(numerical_cols) > 0:
            if fit:
                scaler = StandardScaler()
                df_scaled[numerical_cols] = scaler.fit_transform(df_scaled[numerical_cols])
                self.scalers['numerical'] = scaler
                logger.info(f"Fitted scaler for {len(numerical_cols)} numerical columns")
            else:
                if 'numerical' in self.scalers:
                    df_scaled[numerical_cols] = self.scalers['numerical'].transform(df_scaled[numerical_cols])
                    logger.info(f"Applied fitted scaler to {len(numerical_cols)} numerical columns")
                else:
                    logger.warning("No fitted scaler found. Please train the feature engineer first.")
        
        return df_scaled
    
    def select_features(self, df: pd.DataFrame, target_col: str = 'will_donate', method: str = 'mutual_info') -> pd.DataFrame:
        """
        Select the most important features for the model.
        
        Args:
            df: Input dataframe
            target_col: Target column name
            method: Feature selection method ('mutual_info', 'f_classif', 'pca')
            
        Returns:
            pd.DataFrame: Dataframe with selected features
        """
        logger.info(f"Selecting features using {method} method...")
        
        if target_col not in df.columns:
            logger.warning(f"Target column {target_col} not found. Skipping feature selection.")
            return df
        
        # Prepare feature matrix and target
        # Exclude ID columns and target columns
        exclude_cols = [target_col, 'will_donate', 'donor_id', 'recipient_id']
        feature_cols = [col for col in df.columns if col not in exclude_cols]
        
        # Ensure all features are numeric for feature selection
        numeric_features = []
        for col in feature_cols:
            # Skip datetime columns
            if pd.api.types.is_datetime64_any_dtype(df[col]):
                logger.warning(f"Skipping datetime column '{col}' for feature selection")
                continue
            
            try:
                # Try to convert to numeric
                pd.to_numeric(df[col], errors='raise')
                numeric_features.append(col)
            except (ValueError, TypeError):
                logger.warning(f"Skipping non-numeric column '{col}' for feature selection")
        
        if len(numeric_features) == 0:
            logger.error("No numeric features found for selection")
            return df
        
        X = df[numeric_features]
        y = df[target_col]
        
        if method == 'mutual_info':
            selector = SelectKBest(score_func=mutual_info_classif, k=min(20, len(feature_cols)))
        elif method == 'f_classif':
            selector = SelectKBest(score_func=f_classif, k=min(20, len(feature_cols)))
        elif method == 'pca':
            selector = PCA(n_components=min(20, len(feature_cols)))
        else:
            logger.warning(f"Unknown method {method}. Using mutual_info.")
            selector = SelectKBest(score_func=mutual_info_classif, k=min(20, len(feature_cols)))
        
        # Fit and transform
        X_selected = selector.fit_transform(X, y)
        
        if method == 'pca':
            # For PCA, create new column names
            selected_cols = [f'pca_component_{i}' for i in range(X_selected.shape[1])]
        else:
            # For other methods, get selected feature names
            selected_cols = [numeric_features[i] for i in selector.get_support(indices=True)]
        
        # Create new dataframe with selected features
        df_selected = pd.DataFrame(X_selected, columns=selected_cols, index=df.index)
        df_selected[target_col] = y
        
        logger.info(f"Selected {len(selected_cols)} features from {len(feature_cols)} original features")
        
        return df_selected
    
    def engineer_all_features(self, df: pd.DataFrame, target_col: str = 'will_donate') -> pd.DataFrame:
        """
        Apply all feature engineering steps to the dataset.
        
        Args:
            df: Input dataframe
            target_col: Target column name
            
        Returns:
            pd.DataFrame: Dataframe with all engineered features
        """
        logger.info("Starting comprehensive feature engineering...")
        
        # Apply all feature engineering steps
        df_features = self.engineer_temporal_features(df)
        df_features = self.engineer_donor_behavior_features(df_features)
        df_features = self.engineer_blood_compatibility_features(df_features)
        df_features = self.engineer_demographic_features(df_features)
        
        # Handle missing values
        df_features = self.handle_missing_values(df_features)
        
        # Encode categorical features
        df_features = self.encode_categorical_features(df_features)
        
        # Scale numerical features
        df_features = self.scale_numerical_features(df_features, fit=True)
        
        # Create target variable if it doesn't exist
        if target_col not in df_features.columns:
            logger.info(f"Creating target variable '{target_col}'...")
            df_features = self.create_target_variable(df_features, target_col)
        
        # Select features
        df_features = self.select_features(df_features, target_col)
        
        # Store feature information
        self.feature_columns = [col for col in df_features.columns if col != target_col]
        self.categorical_columns = [col for col in df_features.columns if col.endswith('_encoded')]
        self.numerical_columns = [col for col in df_features.columns if col not in self.categorical_columns and col != target_col]
        
        logger.info(f"Feature engineering completed. Final shape: {df_features.shape}")
        logger.info(f"Features: {len(self.feature_columns)} total, {len(self.categorical_columns)} categorical, {len(self.numerical_columns)} numerical")
        
        return df_features
    
    def create_target_variable(self, df: pd.DataFrame, target_col: str = 'will_donate') -> pd.DataFrame:
        """
        Create the target variable for prediction.
        
        Args:
            df: Input dataframe
            target_col: Target column name
            
        Returns:
            pd.DataFrame: Dataframe with target variable
        """
        logger.info("Creating target variable...")
        
        df_target = df.copy()
        
        # Create target variable based on available features
        if 'rfmt_score' in df_target.columns:
            # Use RFMT score threshold (top 70% as likely to donate)
            rfmt_threshold = df_target['rfmt_score'].quantile(0.7)
            df_target[target_col] = (df_target['rfmt_score'] >= rfmt_threshold).astype(int)
            logger.info(f"Created target using RFMT score threshold: {rfmt_threshold}")
        elif 'contact_effectiveness' in df_target.columns:
            # Use contact effectiveness threshold (top 60% as likely to donate)
            effectiveness_threshold = df_target['contact_effectiveness'].quantile(0.6)
            df_target[target_col] = (df_target['contact_effectiveness'] >= effectiveness_threshold).astype(int)
            logger.info(f"Created target using contact effectiveness threshold: {effectiveness_threshold}")
        elif 'donation_frequency' in df_target.columns:
            # Use donation frequency threshold (top 50% as likely to donate)
            frequency_threshold = df_target['donation_frequency'].quantile(0.5)
            df_target[target_col] = (df_target['donation_frequency'] >= frequency_threshold).astype(int)
            logger.info(f"Created target using donation frequency threshold: {frequency_threshold}")
        else:
            # Fallback: create a simple target based on total donations
            if 'total_donations' in df_target.columns:
                median_donations = df_target['total_donations'].median()
                df_target[target_col] = (df_target['total_donations'] >= median_donations).astype(int)
                logger.info(f"Created target using total donations median: {median_donations}")
            else:
                # Last resort: create random target (for testing purposes)
                import numpy as np
                df_target[target_col] = np.random.choice([0, 1], size=len(df_target), p=[0.3, 0.7])
                logger.warning("Created random target variable (for testing purposes)")
        
        # Log target variable distribution
        target_distribution = df_target[target_col].value_counts()
        logger.info(f"Target variable distribution: {target_distribution.to_dict()}")
        
        return df_target
    
    def transform_new_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Transform new data using fitted encoders and scalers.
        
        Args:
            df: Input dataframe
            
        Returns:
            pd.DataFrame: Transformed dataframe
        """
        logger.info("Transforming new data...")
        
        if not self.encoders or not self.scalers:
            logger.warning("No fitted encoders/scalers found. Please train the feature engineer first.")
            return df
        
        # Apply all transformations (without fitting)
        df_features = self.engineer_temporal_features(df)
        df_features = self.engineer_donor_behavior_features(df_features)
        df_features = self.engineer_blood_compatibility_features(df_features)
        df_features = self.engineer_demographic_features(df_features)
        
        # Handle missing values
        df_features = self.handle_missing_values(df_features)
        
        # Apply fitted encoders
        for col, encoder in self.encoders.items():
            if col in df_features.columns:
                df_features[f'{col}_encoded'] = encoder.transform(df_features[col].astype(str))
        
        # Apply fitted scalers
        df_features = self.scale_numerical_features(df_features, fit=False)
        
        return df_features
    
    def get_feature_importance(self) -> Dict[str, float]:
        """
        Get feature importance scores.
        
        Returns:
            Dict[str, float]: Dictionary of feature names and importance scores
        """
        return self.feature_stats
    
    def save_feature_engineer(self, file_path: str):
        """
        Save the fitted feature engineer to disk.
        
        Args:
            file_path: Path to save the feature engineer
        """
        import joblib
        
        try:
            joblib.dump(self, file_path)
            logger.info(f"Feature engineer saved to {file_path}")
        except Exception as e:
            logger.error(f"Failed to save feature engineer: {e}")
    
    @classmethod
    def load_feature_engineer(cls, file_path: str):
        """
        Load a fitted feature engineer from disk.
        
        Args:
            file_path: Path to the saved feature engineer
            
        Returns:
            BloodDonationFeatureEngineer: Loaded feature engineer
        """
        import joblib
        
        try:
            feature_engineer = joblib.load(file_path)
            logger.info(f"Feature engineer loaded from {file_path}")
            return feature_engineer
        except Exception as e:
            logger.error(f"Failed to load feature engineer: {e}")
            raise
