"""
Donor Availability Prediction Model

This module implements the core ML model for predicting donor availability
using XGBoost with comprehensive feature engineering and evaluation.
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional, Any
import logging
from pathlib import Path
import joblib
import yaml
from datetime import datetime

# ML Libraries
import xgboost as xgb
from sklearn.model_selection import train_test_split, cross_val_score, StratifiedKFold
from sklearn.metrics import (
    classification_report, confusion_matrix, roc_auc_score, 
    precision_score, recall_score, f1_score, matthews_corrcoef,
    roc_curve, precision_recall_curve
)
from sklearn.preprocessing import StandardScaler
from sklearn.utils.class_weight import compute_class_weight

# Visualization
import matplotlib.pyplot as plt
import seaborn as sns

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DonorAvailabilityPredictor:
    """
    Comprehensive donor availability prediction model using XGBoost.
    """
    
    def __init__(self, config: Dict):
        """
        Initialize the donor availability predictor.
        
        Args:
            config: Configuration dictionary containing model parameters
        """
        self.config = config
        self.model = None
        self.feature_columns = []
        self.target_column = 'will_donate'
        self.training_history = {}
        self.feature_importance = {}
        self.evaluation_metrics = {}
        
    def prepare_target_variable(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Prepare the target variable for prediction.
        
        Args:
            df: Input dataframe
            
        Returns:
            pd.DataFrame: Dataframe with target variable
        """
        logger.info("Preparing target variable...")
        
        df_target = df.copy()
        
        # Check if target variable already exists
        if self.target_column in df_target.columns:
            logger.info(f"Target variable '{self.target_column}' already exists")
            target_distribution = df_target[self.target_column].value_counts()
            logger.info(f"Target variable distribution: {target_distribution.to_dict()}")
            return df_target
        
        # Create target variable based on donation likelihood
        # Multiple approaches can be used:
        
        # Approach 1: Based on RFMT score (more balanced)
        if 'rfmt_score' in df_target.columns:
            # Use RFMT score threshold for balanced classes
            rfmt_threshold = 0.3  # This gives us a good balance based on data analysis
            df_target[self.target_column] = (df_target['rfmt_score'] >= rfmt_threshold).astype(int)
            logger.info(f"Created target variable based on RFMT score threshold: {rfmt_threshold}")
        
        # Approach 2: Based on recent donation activity
        elif 'days_since_last_donation' in df_target.columns:
            # Consider donors who donated within last 3 months as likely to donate (more balanced)
            df_target[self.target_column] = (df_target['days_since_last_donation'] <= 90).astype(int)
            logger.info("Created target variable based on days since last donation (90 days threshold)")
        
        # Approach 3: Based on engagement metrics
        elif 'donor_loyalty_score' in df_target.columns:
            loyalty_threshold = df_target['donor_loyalty_score'].quantile(0.6)  # Top 40%
            df_target[self.target_column] = (df_target['donor_loyalty_score'] >= loyalty_threshold).astype(int)
            logger.info(f"Created target variable based on donor loyalty score threshold: {loyalty_threshold}")
        
        # Approach 4: Based on contact effectiveness
        elif 'contact_effectiveness' in df_target.columns:
            effectiveness_threshold = df_target['contact_effectiveness'].quantile(0.5)  # Top 50%
            df_target[self.target_column] = (df_target['contact_effectiveness'] >= effectiveness_threshold).astype(int)
            logger.info(f"Created target variable based on contact effectiveness threshold: {effectiveness_threshold}")
        
        else:
            # Fallback: Use a combination of available metrics
            logger.warning("No preferred target variable found. Using fallback approach.")
            
            # Create composite score from available features
            composite_score = pd.Series(0, index=df_target.index)
            available_features = []
            
            if 'total_donations' in df_target.columns:
                composite_score += df_target['total_donations'] / df_target['total_donations'].max()
                available_features.append('total_donations')
            
            if 'donor_active' in df_target.columns:
                composite_score += df_target['donor_active'].astype(int)
                available_features.append('donor_active')
            
            if 'is_eligible' in df_target.columns:
                composite_score += df_target['is_eligible'].astype(int)
                available_features.append('is_eligible')
            
            if len(available_features) > 0:
                composite_score = composite_score / len(available_features)
                threshold = composite_score.quantile(0.6)
                df_target[self.target_column] = (composite_score >= threshold).astype(int)
                logger.info(f"Created composite target using features: {available_features}")
            else:
                raise ValueError("No suitable features found for target variable creation")
        
        # Log target variable distribution
        target_distribution = df_target[self.target_column].value_counts()
        logger.info(f"Target variable distribution: {target_distribution.to_dict()}")
        
        return df_target
    
    def select_features(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, List[str]]:
        """
        Select and prepare features for the model.
        
        Args:
            df: Input dataframe
            
        Returns:
            Tuple[pd.DataFrame, List[str]]: Prepared features and feature column names
        """
        logger.info("Selecting features for the model...")
        
        # Simplified feature selection - use features we know exist
        available_features = []
        
        # Add basic numerical features that we know exist
        basic_features = [
            'total_donations', 'donation_cycle_days', 'total_contact_attempts',
            'contact_frequency_days', 'contact_to_donation_ratio',
            'days_since_registration', 'days_since_last_donation',
            'days_since_last_contact', 'days_since_last_transfusion',
            'registration_month', 'registration_day_of_week',
            'last_donation_month', 'last_donation_day_of_week',
            'donation_frequency', 'contact_effectiveness',
            'recency_score', 'frequency_score', 'monetary_score',
            'time_score', 'rfmt_score', 'engagement_score'
        ]
        
        for feature in basic_features:
            if feature in df.columns:
                available_features.append(feature)
        
        # Add encoded categorical features
        encoded_features = [col for col in df.columns if col.endswith('_encoded')]
        available_features.extend(encoded_features)
        
        # Add blood compatibility features
        blood_features = ['blood_compatibility', 'is_universal_donor', 'is_universal_recipient']
        for feature in blood_features:
            if feature in df.columns:
                available_features.append(feature)
        
        # Ensure we have enough features
        if len(available_features) < 5:
            logger.warning(f"Only {len(available_features)} features available. Adding more features.")
            # Add more basic features
            basic_features = ['total_donations', 'total_contact_attempts', 'donor_active', 'is_eligible']
            for feature in basic_features:
                if feature in df.columns and feature not in available_features:
                    available_features.append(feature)
        
        logger.info(f"Selected {len(available_features)} features for the model")
        logger.info(f"Feature columns: {available_features}")
        
        # Prepare feature dataframe
        feature_df = df[available_features + [self.target_column]].copy()
        
        # Remove rows with missing values in features or target
        initial_rows = len(feature_df)
        feature_df = feature_df.dropna()
        final_rows = len(feature_df)
        
        if final_rows < initial_rows:
            logger.warning(f"Removed {initial_rows - final_rows} rows with missing values")
        
        # Remove constant features
        constant_features = []
        for col in available_features:
            if feature_df[col].nunique() <= 1:
                constant_features.append(col)
        
        if constant_features:
            logger.warning(f"Removing constant features: {constant_features}")
            available_features = [col for col in available_features if col not in constant_features]
            feature_df = feature_df[available_features + [self.target_column]]
        
        self.feature_columns = available_features
        
        return feature_df, available_features
    
    def train_model(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Train the donor availability prediction model.
        
        Args:
            df: Input dataframe with features and target
            
        Returns:
            Dict[str, Any]: Training results and metrics
        """
        logger.info("Starting model training...")
        
        # Prepare target variable
        df = self.prepare_target_variable(df)
        
        # Select features
        feature_df, feature_columns = self.select_features(df)
        
        if feature_df.empty:
            raise ValueError("No data available after feature selection and cleaning")
        
        # Split data
        X = feature_df[feature_columns]
        y = feature_df[self.target_column]
        
        # Handle class imbalance
        class_weights = compute_class_weight(
            'balanced', 
            classes=np.unique(y), 
            y=y
        )
        weight_dict = dict(zip(np.unique(y), class_weights))
        
        logger.info(f"Class weights: {weight_dict}")
        
        # Split into train/validation/test
        test_size = self.config.get('models', {}).get('donor_prediction', {}).get('training', {}).get('test_size', 0.2)
        val_size = self.config.get('models', {}).get('donor_prediction', {}).get('training', {}).get('validation_size', 0.1)
        
        X_temp, X_test, y_temp, y_test = train_test_split(
            X, y, test_size=test_size, random_state=42, stratify=y
        )
        
        val_size_adjusted = val_size / (1 - test_size)
        X_train, X_val, y_train, y_val = train_test_split(
            X_temp, y_temp, test_size=val_size_adjusted, random_state=42, stratify=y_temp
        )
        
        logger.info(f"Data split - Train: {len(X_train)}, Validation: {len(X_val)}, Test: {len(X_test)}")
        
        # Get model hyperparameters
        hyperparams = self.config.get('models', {}).get('donor_prediction', {}).get('hyperparameters', {})
        
        # Initialize XGBoost model
        self.model = xgb.XGBClassifier(
            n_estimators=hyperparams.get('n_estimators', 1000),
            max_depth=hyperparams.get('max_depth', 6),
            learning_rate=hyperparams.get('learning_rate', 0.1),
            subsample=hyperparams.get('subsample', 0.8),
            colsample_bytree=hyperparams.get('colsample_bytree', 0.8),
            random_state=hyperparams.get('random_state', 42),
            scale_pos_weight=weight_dict[1] / weight_dict[0] if 0 in weight_dict and 1 in weight_dict else 1,
            eval_metric='logloss',
            early_stopping_rounds=hyperparams.get('early_stopping_rounds', 50)
        )
        
        # Train model
        logger.info("Training XGBoost model...")
        
        eval_set = [(X_train, y_train), (X_val, y_val)]
        self.model.fit(
            X_train, y_train,
            eval_set=eval_set,
            verbose=True
        )
        
        # Get training history
        self.training_history = {
            'train_logloss': self.model.evals_result()['validation_0']['logloss'],
            'val_logloss': self.model.evals_result()['validation_1']['logloss']
        }
        
        # Feature importance
        self.feature_importance = dict(zip(feature_columns, self.model.feature_importances_))
        
        # Evaluate on validation set
        val_predictions = self.model.predict(X_val)
        val_probabilities = self.model.predict_proba(X_val)[:, 1]
        
        # Calculate validation metrics
        val_metrics = self.calculate_metrics(y_val, val_predictions, val_probabilities, 'validation')
        
        # Evaluate on test set
        test_predictions = self.model.predict(X_test)
        test_probabilities = self.model.predict_proba(X_test)[:, 1]
        
        # Calculate test metrics
        test_metrics = self.calculate_metrics(y_test, test_predictions, test_probabilities, 'test')
        
        # Cross-validation
        cv_scores = self.perform_cross_validation(X, y)
        
        # Store all evaluation metrics
        self.evaluation_metrics = {
            'validation': val_metrics,
            'test': test_metrics,
            'cross_validation': cv_scores
        }
        
        # Log results
        logger.info("Model training completed successfully!")
        logger.info(f"Validation F1 Score: {val_metrics['f1_score']:.4f}")
        logger.info(f"Test F1 Score: {test_metrics['f1_score']:.4f}")
        logger.info(f"Cross-validation F1 Score: {cv_scores['f1_score_mean']:.4f} (+/- {cv_scores['f1_score_std']:.4f})")
        
        return {
            'model': self.model,
            'feature_columns': feature_columns,
            'evaluation_metrics': self.evaluation_metrics,
            'training_history': self.training_history,
            'feature_importance': self.feature_importance
        }
    
    def calculate_metrics(self, y_true: np.ndarray, y_pred: np.ndarray, 
                         y_prob: np.ndarray, dataset_name: str) -> Dict[str, float]:
        """
        Calculate comprehensive evaluation metrics.
        
        Args:
            y_true: True labels
            y_pred: Predicted labels
            y_prob: Predicted probabilities
            dataset_name: Name of the dataset (train/validation/test)
            
        Returns:
            Dict[str, float]: Dictionary of metrics
        """
        metrics = {
            'precision': precision_score(y_true, y_pred, average='weighted'),
            'recall': recall_score(y_true, y_pred, average='weighted'),
            'f1_score': f1_score(y_true, y_pred, average='weighted'),
            'roc_auc': roc_auc_score(y_true, y_prob),
            'matthews_corrcoef': matthews_corrcoef(y_true, y_pred)
        }
        
        # Calculate per-class metrics
        class_report = classification_report(y_true, y_pred, output_dict=True)
        metrics['class_0_precision'] = class_report['0']['precision']
        metrics['class_0_recall'] = class_report['0']['recall']
        metrics['class_0_f1'] = class_report['0']['f1-score']
        metrics['class_1_precision'] = class_report['1']['precision']
        metrics['class_1_recall'] = class_report['1']['recall']
        metrics['class_1_f1'] = class_report['1']['f1-score']
        
        logger.info(f"{dataset_name.capitalize()} Metrics:")
        logger.info(f"  Precision: {metrics['precision']:.4f}")
        logger.info(f"  Recall: {metrics['recall']:.4f}")
        logger.info(f"  F1 Score: {metrics['f1_score']:.4f}")
        logger.info(f"  ROC AUC: {metrics['roc_auc']:.4f}")
        logger.info(f"  Matthews Correlation: {metrics['matthews_corrcoef']:.4f}")
        
        return metrics
    
    def perform_cross_validation(self, X: pd.DataFrame, y: pd.Series) -> Dict[str, float]:
        """
        Perform cross-validation to assess model stability.
        
        Args:
            X: Feature matrix
            y: Target variable
            
        Returns:
            Dict[str, float]: Cross-validation results
        """
        logger.info("Performing cross-validation...")
        
        cv_folds = self.config.get('models', {}).get('donor_prediction', {}).get('training', {}).get('cross_validation_folds', 5)
        
        cv = StratifiedKFold(n_splits=cv_folds, shuffle=True, random_state=42)
        
        # Create a fresh model for cross-validation without early stopping
        cv_model = xgb.XGBClassifier(
            n_estimators=100,
            max_depth=6,
            learning_rate=0.1,
            subsample=0.8,
            colsample_bytree=0.8,
            random_state=42,
            eval_metric='logloss'
        )
        
        # Cross-validate different metrics
        f1_scores = cross_val_score(cv_model, X, y, cv=cv, scoring='f1_weighted')
        precision_scores = cross_val_score(cv_model, X, y, cv=cv, scoring='precision_weighted')
        recall_scores = cross_val_score(cv_model, X, y, cv=cv, scoring='recall_weighted')
        roc_auc_scores = cross_val_score(cv_model, X, y, cv=cv, scoring='roc_auc')
        
        cv_results = {
            'f1_score_mean': f1_scores.mean(),
            'f1_score_std': f1_scores.std(),
            'precision_mean': precision_scores.mean(),
            'precision_std': precision_scores.std(),
            'recall_mean': recall_scores.mean(),
            'recall_std': recall_scores.std(),
            'roc_auc_mean': roc_auc_scores.mean(),
            'roc_auc_std': roc_auc_scores.std()
        }
        
        logger.info(f"Cross-validation results ({cv_folds} folds):")
        logger.info(f"  F1 Score: {cv_results['f1_score_mean']:.4f} (+/- {cv_results['f1_score_std']:.4f})")
        logger.info(f"  Precision: {cv_results['precision_mean']:.4f} (+/- {cv_results['precision_std']:.4f})")
        logger.info(f"  Recall: {cv_results['recall_mean']:.4f} (+/- {cv_results['recall_std']:.4f})")
        logger.info(f"  ROC AUC: {cv_results['roc_auc_mean']:.4f} (+/- {cv_results['roc_auc_std']:.4f})")
        
        return cv_results
    
    def predict(self, df: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray]:
        """
        Make predictions on new data.
        
        Args:
            df: Input dataframe with features
            
        Returns:
            Tuple[np.ndarray, np.ndarray]: Predictions and probabilities
        """
        if self.model is None:
            raise ValueError("Model not trained. Please train the model first.")
        
        # Select features
        X = df[self.feature_columns]
        
        # Make predictions
        predictions = self.model.predict(X)
        probabilities = self.model.predict_proba(X)[:, 1]
        
        return predictions, probabilities
    
    def predict_single_donor(self, donor_data: Dict) -> Dict[str, Any]:
        """
        Predict availability for a single donor.
        
        Args:
            donor_data: Dictionary containing donor features
            
        Returns:
            Dict[str, Any]: Prediction results
        """
        if self.model is None:
            raise ValueError("Model not trained. Please train the model first.")
        
        # Convert to dataframe
        df = pd.DataFrame([donor_data])
        
        # Ensure all required features are present
        missing_features = set(self.feature_columns) - set(df.columns)
        if missing_features:
            raise ValueError(f"Missing required features: {missing_features}")
        
        # Select features
        X = df[self.feature_columns]
        
        # Make prediction
        prediction = self.model.predict(X)[0]
        probability = self.model.predict_proba(X)[0][1]
        
        # Interpret prediction
        interpretation = self.interpret_prediction(donor_data, probability)
        
        return {
            'donor_id': donor_data.get('donor_id', 'unknown'),
            'will_donate': bool(prediction),
            'donation_probability': float(probability),
            'confidence_level': self.get_confidence_level(probability),
            'interpretation': interpretation,
            'recommended_actions': self.get_recommended_actions(probability, donor_data)
        }
    
    def interpret_prediction(self, donor_data: Dict, probability: float) -> Dict[str, Any]:
        """
        Interpret the prediction results.
        
        Args:
            donor_data: Donor data
            probability: Predicted probability
            
        Returns:
            Dict[str, Any]: Interpretation of the prediction
        """
        interpretation = {
            'risk_factors': [],
            'positive_factors': [],
            'overall_assessment': ''
        }
        
        # Analyze risk factors
        if donor_data.get('days_since_last_donation', 999) > 365:
            interpretation['risk_factors'].append('Long time since last donation (>1 year)')
        
        if donor_data.get('contact_effectiveness', 0) < 0.3:
            interpretation['risk_factors'].append('Low response rate to contact attempts')
        
        if donor_data.get('donor_loyalty_score', 0) < 0.4:
            interpretation['risk_factors'].append('Low donor loyalty score')
        
        # Analyze positive factors
        if donor_data.get('rfmt_score', 0) > 0.7:
            interpretation['positive_factors'].append('High RFMT score')
        
        if donor_data.get('is_urban', False):
            interpretation['positive_factors'].append('Located in urban area')
        
        if donor_data.get('blood_type_demand', 0) > 0.8:
            interpretation['positive_factors'].append('High-demand blood type')
        
        # Overall assessment
        if probability > 0.8:
            interpretation['overall_assessment'] = 'Very likely to donate'
        elif probability > 0.6:
            interpretation['overall_assessment'] = 'Likely to donate'
        elif probability > 0.4:
            interpretation['overall_assessment'] = 'Moderate likelihood to donate'
        else:
            interpretation['overall_assessment'] = 'Unlikely to donate'
        
        return interpretation
    
    def get_confidence_level(self, probability: float) -> str:
        """
        Get confidence level based on probability.
        
        Args:
            probability: Predicted probability
            
        Returns:
            str: Confidence level
        """
        if probability > 0.9 or probability < 0.1:
            return 'Very High'
        elif probability > 0.8 or probability < 0.2:
            return 'High'
        elif probability > 0.7 or probability < 0.3:
            return 'Medium'
        else:
            return 'Low'
    
    def get_recommended_actions(self, probability: float, donor_data: Dict) -> List[str]:
        """
        Get recommended actions based on prediction.
        
        Args:
            probability: Predicted probability
            donor_data: Donor data
            
        Returns:
            List[str]: Recommended actions
        """
        actions = []
        
        if probability > 0.7:
            actions.append('High priority contact - likely to donate')
            actions.append('Schedule donation appointment')
            actions.append('Send reminder notifications')
        elif probability > 0.5:
            actions.append('Medium priority contact')
            actions.append('Send personalized engagement message')
            actions.append('Offer incentives for donation')
        else:
            actions.append('Low priority contact')
            actions.append('Focus on re-engagement strategies')
            actions.append('Consider long-term relationship building')
        
        # Blood type specific actions
        if donor_data.get('blood_type_demand', 0) > 0.8:
            actions.append('High-demand blood type - prioritize contact')
        
        if donor_data.get('is_thalassemia_compatible', False):
            actions.append('Thalassemia compatible - special outreach needed')
        
        return actions
    
    def save_model(self, output_dir: str) -> None:
        """
        Save the trained model and artifacts.
        
        Args:
            output_dir: Directory to save the model
        """
        try:
            output_path = Path(output_dir)
            output_path.mkdir(parents=True, exist_ok=True)
            
            # Save model
            model_path = output_path / 'donor_availability_model.pkl'
            joblib.dump(self.model, model_path)
            
            # Save feature columns
            features_path = output_path / 'feature_columns.json'
            import json
            with open(features_path, 'w') as f:
                json.dump(self.feature_columns, f, indent=2)
            
            # Save evaluation metrics
            metrics_path = output_path / 'evaluation_metrics.json'
            with open(metrics_path, 'w') as f:
                json.dump(self.evaluation_metrics, f, indent=2, default=str)
            
            # Save feature importance
            importance_path = output_path / 'feature_importance.json'
            with open(importance_path, 'w') as f:
                json.dump(self.feature_importance, f, indent=2)
            
            # Save training history
            history_path = output_path / 'training_history.json'
            with open(history_path, 'w') as f:
                json.dump(self.training_history, f, indent=2, default=str)
            
            logger.info(f"Model saved successfully to {output_dir}")
            
        except Exception as e:
            logger.error(f"Error saving model: {e}")
            raise
    
    def load_model(self, model_dir: str) -> None:
        """
        Load a trained model from disk.
        
        Args:
            model_dir: Directory containing the model files
        """
        try:
            model_path = Path(model_dir)
            
            # Load model
            model_file = model_path / 'donor_availability_model.pkl'
            self.model = joblib.load(model_file)
            
            # Load feature columns
            features_file = model_path / 'feature_columns.json'
            import json
            with open(features_file, 'r') as f:
                self.feature_columns = json.load(f)
            
            # Load evaluation metrics
            metrics_file = model_path / 'evaluation_metrics.json'
            with open(metrics_file, 'r') as f:
                self.evaluation_metrics = json.load(f)
            
            # Load feature importance
            importance_file = model_path / 'feature_importance.json'
            with open(importance_file, 'r') as f:
                self.feature_importance = json.load(f)
            
            # Load training history
            history_file = model_path / 'training_history.json'
            with open(history_file, 'r') as f:
                self.training_history = json.load(f)
            
            logger.info(f"Model loaded successfully from {model_dir}")
            
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            raise

def main():
    """Main function to run the donor availability prediction model."""
    
    # Load configuration
    config_path = "../../config/model_config.yaml"
    try:
        with open(config_path, 'r') as f:
            config = yaml.safe_load(f)
    except FileNotFoundError:
        print(f"❌ Configuration file not found: {config_path}")
        return
    
    # Initialize predictor
    predictor = DonorAvailabilityPredictor(config)
    
    # Load engineered features
    try:
        features_path = "../../data/processed/engineered_features.csv"
        df = pd.read_csv(features_path)
        
        # Convert date columns
        date_columns = ['registration_date', 'last_donation', 'last_contacted']
        for col in date_columns:
            if col in df.columns:
                df[col] = pd.to_datetime(df[col], errors='coerce')
        
        print("🎉 Data loaded successfully!")
        print(f"📊 Dataset shape: {df.shape}")
        
        # Train model
        training_results = predictor.train_model(df)
        
        # Save model
        output_dir = "trained_models/"
        predictor.save_model(output_dir)
        
        print("🎉 Model training completed successfully!")
        print(f"📁 Model saved to: {output_dir}")
        
        # Example prediction
        if len(df) > 0:
            sample_donor = df.iloc[0].to_dict()
            prediction = predictor.predict_single_donor(sample_donor)
            print(f"🔮 Sample prediction: {prediction}")
        
    except FileNotFoundError:
        print("❌ Engineered features file not found. Please run feature engineering first.")
    except Exception as e:
        print(f"❌ Error during model training: {e}")
        raise

if __name__ == "__main__":
    main()

