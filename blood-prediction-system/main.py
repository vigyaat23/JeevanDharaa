#!/usr/bin/env python3
"""
Blood Donation Prediction System - Main Pipeline

This script orchestrates the complete pipeline from data processing
to model training and API serving.
"""

import os
import sys
import logging
import argparse
import yaml
from pathlib import Path
from datetime import datetime
import time

# Add project root to path
project_root = Path(__file__).parent
sys.path.append(str(project_root))

# Import project modules
from preprocessing.data_cleaning import BloodDonationDataCleaner
from preprocessing.feature_engineering import BloodDonationFeatureEngineer
from models.donor_prediction.donor_availability_model import DonorAvailabilityPredictor

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/pipeline.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class BloodDonationPipeline:
    """
    Main pipeline orchestrator for the blood donation prediction system.
    """
    
    def __init__(self, config_path: str = None):
        """
        Initialize the pipeline.
        
        Args:
            config_path: Path to configuration file
        """
        self.config_path = config_path or "config/model_config.yaml"
        self.config = self.load_config()
        self.pipeline_stats = {}
        
        # Create necessary directories
        self.create_directories()
        
    def load_config(self) -> dict:
        """Load configuration from YAML file."""
        try:
            with open(self.config_path, 'r') as f:
                config = yaml.safe_load(f)
            logger.info("Configuration loaded successfully")
            return config
        except Exception as e:
            logger.error(f"Failed to load configuration: {e}")
            raise
    
    def create_directories(self):
        """Create necessary directories for the pipeline."""
        directories = [
            "data/raw",
            "data/processed",
            "data/external",
            "models/donor_prediction/trained_models",
            "models/feature_engineering",
            "logs",
            "reports"
        ]
        
        for directory in directories:
            Path(directory).mkdir(parents=True, exist_ok=True)
            logger.info(f"Created directory: {directory}")
    
    def run_data_cleaning(self) -> bool:
        """
        Run the data cleaning pipeline.
        
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            logger.info("=" * 60)
            logger.info("STARTING DATA CLEANING PIPELINE")
            logger.info("=" * 60)
            
            # Initialize data cleaner
            cleaner = BloodDonationDataCleaner(self.config)
            
            # Define input and output paths
            input_file = self.config.get('data', {}).get('raw_data_path', '../ml/Hackathon Data.csv')
            output_file = "data/processed/cleaned_blood_donation_data.csv"
            
            # Check if input file exists
            if not Path(input_file).exists():
                logger.error(f"Input file not found: {input_file}")
                return False
            
            # Run cleaning pipeline
            start_time = time.time()
            cleaned_df, stats = cleaner.clean_dataset(input_file)
            cleaning_time = time.time() - start_time
            
            # Save cleaned data
            cleaner.save_cleaned_data(cleaned_df, output_file)
            
            # Store pipeline statistics
            self.pipeline_stats['data_cleaning'] = {
                'success': True,
                'input_file': input_file,
                'output_file': output_file,
                'initial_rows': stats['initial_rows'],
                'final_rows': stats['final_rows'],
                'rows_removed': stats['rows_removed'],
                'cleaning_time': cleaning_time,
                'cleaning_details': stats['cleaning_details']
            }
            
            logger.info("Data cleaning completed successfully!")
            logger.info(f"Cleaned data saved to: {output_file}")
            logger.info(f"Cleaning time: {cleaning_time:.2f} seconds")
            
            return True
            
        except Exception as e:
            logger.error(f"Data cleaning failed: {e}")
            self.pipeline_stats['data_cleaning'] = {
                'success': False,
                'error': str(e)
            }
            return False
    
    def run_feature_engineering(self) -> bool:
        """
        Run the feature engineering pipeline.
        
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            logger.info("=" * 60)
            logger.info("STARTING FEATURE ENGINEERING PIPELINE")
            logger.info("=" * 60)
            
            # Check if cleaned data exists
            cleaned_data_path = "data/processed/cleaned_blood_donation_data.csv"
            if not Path(cleaned_data_path).exists():
                logger.error("Cleaned data not found. Please run data cleaning first.")
                return False
            
            # Initialize feature engineer
            engineer = BloodDonationFeatureEngineer(self.config)
            
            # Load cleaned data
            import pandas as pd
            df = pd.read_csv(cleaned_data_path)
            
            # Convert date columns
            date_columns = ['registration_date', 'last_donation', 'last_contacted']
            for col in date_columns:
                if col in df.columns:
                    df[col] = pd.to_datetime(df[col], errors='coerce')
            
            logger.info(f"Loaded cleaned data: {df.shape}")
            
            # Run feature engineering
            start_time = time.time()
            df_features = engineer.engineer_all_features(df)
            engineering_time = time.time() - start_time
            
            # Save engineered features
            output_path = "data/processed/engineered_features.csv"
            df_features.to_csv(output_path, index=False)
            
            # Save artifacts
            artifacts_dir = "models/feature_engineering/"
            engineer.save_feature_engineer(artifacts_dir + "feature_engineer.joblib")
            
            # Store pipeline statistics
            self.pipeline_stats['feature_engineering'] = {
                'success': True,
                'input_file': cleaned_data_path,
                'output_file': output_path,
                'initial_features': len(df.columns),
                'final_features': len(df_features.columns),
                'features_added': len(df_features.columns) - len(df.columns),
                'engineering_time': engineering_time,
                'artifacts_dir': artifacts_dir
            }
            
            logger.info("Feature engineering completed successfully!")
            logger.info(f"Engineered features saved to: {output_path}")
            logger.info(f"Feature engineering time: {engineering_time:.2f} seconds")
            
            return True
            
        except Exception as e:
            logger.error(f"Feature engineering failed: {e}")
            self.pipeline_stats['feature_engineering'] = {
                'success': False,
                'error': str(e)
            }
            return False
    
    def run_model_training(self) -> bool:
        """
        Run the model training pipeline.
        
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            logger.info("=" * 60)
            logger.info("STARTING MODEL TRAINING PIPELINE")
            logger.info("=" * 60)
            
            # Check if engineered features exist
            features_path = "data/processed/engineered_features.csv"
            if not Path(features_path).exists():
                logger.error("Engineered features not found. Please run feature engineering first.")
                return False
            
            # Initialize predictor
            predictor = DonorAvailabilityPredictor(self.config)
            
            # Load engineered features
            import pandas as pd
            df = pd.read_csv(features_path)
            
            # Convert date columns
            date_columns = ['registration_date', 'last_donation', 'last_contacted']
            for col in date_columns:
                if col in df.columns:
                    df[col] = pd.to_datetime(df[col], errors='coerce')
            
            logger.info(f"Loaded engineered features: {df.shape}")
            
            # Train model
            start_time = time.time()
            training_results = predictor.train_model(df)
            training_time = time.time() - start_time
            
            # Save model
            output_dir = "models/donor_prediction/trained_models/"
            predictor.save_model(output_dir)
            
            # Store pipeline statistics
            self.pipeline_stats['model_training'] = {
                'success': True,
                'input_file': features_path,
                'output_dir': output_dir,
                'training_time': training_time,
                'model_type': 'XGBoost',
                'feature_columns': len(training_results['feature_columns']),
                'evaluation_metrics': training_results['evaluation_metrics'],
                'feature_importance': training_results['feature_importance']
            }
            
            logger.info("Model training completed successfully!")
            logger.info(f"Model saved to: {output_dir}")
            logger.info(f"Training time: {training_time:.2f} seconds")
            
            # Log model performance
            test_metrics = training_results['evaluation_metrics']['test']
            logger.info(f"Test F1 Score: {test_metrics['f1_score']:.4f}")
            logger.info(f"Test Precision: {test_metrics['precision']:.4f}")
            logger.info(f"Test Recall: {test_metrics['recall']:.4f}")
            logger.info(f"Test ROC AUC: {test_metrics['roc_auc']:.4f}")
            
            return True
            
        except Exception as e:
            logger.error(f"Model training failed: {e}")
            self.pipeline_stats['model_training'] = {
                'success': False,
                'error': str(e)
            }
            return False
    
    def run_evaluation(self) -> bool:
        """
        Run comprehensive model evaluation.
        
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            logger.info("=" * 60)
            logger.info("STARTING MODEL EVALUATION")
            logger.info("=" * 60)
            
            # Check if model exists
            model_path = "models/donor_prediction/trained_models/"
            if not Path(model_path).exists():
                logger.error("Trained model not found. Please run model training first.")
                return False
            
            # Load model for evaluation
            predictor = DonorAvailabilityPredictor(self.config)
            predictor.load_model(model_path)
            
            # Load test data
            features_path = "data/processed/engineered_features.csv"
            import pandas as pd
            df = pd.read_csv(features_path)
            
            # Convert date columns
            date_columns = ['registration_date', 'last_donation', 'last_contacted']
            for col in date_columns:
                if col in df.columns:
                    df[col] = pd.to_datetime(df[col], errors='coerce')
            
            # Prepare target variable
            df = predictor.prepare_target_variable(df)
            
            # Select features
            feature_df, feature_columns = predictor.select_features(df)
            
            # Make predictions
            X = feature_df[feature_columns]
            y = feature_df[predictor.target_column]
            
            predictions, probabilities = predictor.predict(feature_df)
            
            # Calculate comprehensive metrics
            from sklearn.metrics import classification_report, confusion_matrix
            import numpy as np
            
            # Classification report
            class_report = classification_report(y, predictions, output_dict=True)
            
            # Confusion matrix
            conf_matrix = confusion_matrix(y, predictions)
            
            # Additional metrics
            from sklearn.metrics import roc_curve, precision_recall_curve, auc
            
            # ROC curve
            fpr, tpr, _ = roc_curve(y, probabilities)
            roc_auc = auc(fpr, tpr)
            
            # Precision-Recall curve
            precision, recall, _ = precision_recall_curve(y, probabilities)
            pr_auc = auc(recall, precision)
            
            # Store evaluation results
            evaluation_results = {
                'classification_report': class_report,
                'confusion_matrix': conf_matrix.tolist(),
                'roc_auc': roc_auc,
                'pr_auc': pr_auc,
                'predictions_count': len(predictions),
                'positive_predictions': int(predictions.sum()),
                'negative_predictions': int((predictions == 0).sum())
            }
            
            # Save evaluation results
            import json
            eval_path = "reports/model_evaluation.json"
            with open(eval_path, 'w') as f:
                json.dump(evaluation_results, f, indent=2, default=str)
            
            # Store pipeline statistics
            self.pipeline_stats['evaluation'] = {
                'success': True,
                'evaluation_file': eval_path,
                'roc_auc': roc_auc,
                'pr_auc': pr_auc,
                'f1_score': class_report['weighted avg']['f1-score'],
                'precision': class_report['weighted avg']['precision'],
                'recall': class_report['weighted avg']['recall']
            }
            
            logger.info("Model evaluation completed successfully!")
            logger.info(f"ROC AUC: {roc_auc:.4f}")
            logger.info(f"PR AUC: {pr_auc:.4f}")
            logger.info(f"F1 Score: {class_report['weighted avg']['f1-score']:.4f}")
            logger.info(f"Evaluation results saved to: {eval_path}")
            
            return True
            
        except Exception as e:
            logger.error(f"Model evaluation failed: {e}")
            self.pipeline_stats['evaluation'] = {
                'success': False,
                'error': str(e)
            }
            return False
    
    def generate_report(self):
        """Generate comprehensive pipeline report."""
        try:
            logger.info("=" * 60)
            logger.info("GENERATING PIPELINE REPORT")
            logger.info("=" * 60)
            
            # Create report
            report = {
                'pipeline_name': 'Blood Donation Prediction System',
                'timestamp': datetime.now().isoformat(),
                'overall_status': 'success' if all(
                    stage.get('success', False) 
                    for stage in self.pipeline_stats.values()
                ) else 'partial_failure',
                'pipeline_stages': self.pipeline_stats,
                'summary': self.generate_summary()
            }
            
            # Save report
            report_path = "reports/pipeline_report.json"
            import json
            with open(report_path, 'w') as f:
                json.dump(report, f, indent=2, default=str)
            
            # Generate markdown report
            markdown_report = self.generate_markdown_report(report)
            markdown_path = "reports/pipeline_report.md"
            with open(markdown_path, 'w') as f:
                f.write(markdown_report)
            
            logger.info(f"Pipeline report generated successfully!")
            logger.info(f"JSON report: {report_path}")
            logger.info(f"Markdown report: {markdown_path}")
            
            return True
            
        except Exception as e:
            logger.error(f"Report generation failed: {e}")
            return False
    
    def generate_summary(self) -> dict:
        """Generate pipeline summary statistics."""
        summary = {
            'total_stages': len(self.pipeline_stats),
            'successful_stages': sum(1 for stage in self.pipeline_stats.values() if stage.get('success', False)),
            'failed_stages': sum(1 for stage in self.pipeline_stats.values() if not stage.get('success', False)),
            'total_processing_time': sum(
                stage.get('cleaning_time', 0) + 
                stage.get('engineering_time', 0) + 
                stage.get('training_time', 0) 
                for stage in self.pipeline_stats.values() 
                if stage.get('success', False)
            )
        }
        
        # Add data statistics
        if 'data_cleaning' in self.pipeline_stats and self.pipeline_stats['data_cleaning'].get('success'):
            summary['data_processed'] = self.pipeline_stats['data_cleaning']['final_rows']
            summary['data_cleaned'] = self.pipeline_stats['data_cleaning']['rows_removed']
        
        # Add feature statistics
        if 'feature_engineering' in self.pipeline_stats and self.pipeline_stats['feature_engineering'].get('success'):
            summary['features_created'] = self.pipeline_stats['feature_engineering']['features_added']
            summary['total_features'] = self.pipeline_stats['feature_engineering']['final_features']
        
        # Add model statistics
        if 'model_training' in self.pipeline_stats and self.pipeline_stats['model_training'].get('success'):
            summary['model_trained'] = True
            summary['model_type'] = self.pipeline_stats['model_training']['model_type']
        
        # Add evaluation statistics
        if 'evaluation' in self.pipeline_stats and self.pipeline_stats['evaluation'].get('success'):
            summary['model_performance'] = {
                'f1_score': self.pipeline_stats['evaluation']['f1_score'],
                'roc_auc': self.pipeline_stats['evaluation']['roc_auc'],
                'precision': self.pipeline_stats['evaluation']['precision'],
                'recall': self.pipeline_stats['evaluation']['recall']
            }
        
        return summary
    
    def generate_markdown_report(self, report: dict) -> str:
        """Generate markdown version of the pipeline report."""
        markdown = f"""# Blood Donation Prediction System - Pipeline Report

**Generated:** {report['timestamp']}
**Overall Status:** {report['overall_status'].upper()}

## Pipeline Summary

- **Total Stages:** {report['summary']['total_stages']}
- **Successful Stages:** {report['summary']['successful_stages']}
- **Failed Stages:** {report['summary']['failed_stages']}
- **Total Processing Time:** {report['summary']['total_processing_time']:.2f} seconds

## Data Processing

"""
        
        if 'data_cleaning' in report['pipeline_stages']:
            stage = report['pipeline_stages']['data_cleaning']
            if stage.get('success'):
                markdown += f"""
### Data Cleaning ✅
- **Input File:** {stage['input_file']}
- **Output File:** {stage['output_file']}
- **Initial Rows:** {stage['initial_rows']:,}
- **Final Rows:** {stage['final_rows']:,}
- **Rows Removed:** {stage['rows_removed']:,}
- **Processing Time:** {stage['cleaning_time']:.2f} seconds
"""
            else:
                markdown += f"""
### Data Cleaning ❌
- **Error:** {stage.get('error', 'Unknown error')}
"""
        
        if 'feature_engineering' in report['pipeline_stages']:
            stage = report['pipeline_stages']['feature_engineering']
            if stage.get('success'):
                markdown += f"""
### Feature Engineering ✅
- **Input File:** {stage['input_file']}
- **Output File:** {stage['output_file']}
- **Initial Features:** {stage['initial_features']}
- **Final Features:** {stage['final_features']}
- **Features Added:** {stage['features_added']}
- **Processing Time:** {stage['engineering_time']:.2f} seconds
"""
            else:
                markdown += f"""
### Feature Engineering ❌
- **Error:** {stage.get('error', 'Unknown error')}
"""
        
        if 'model_training' in report['pipeline_stages']:
            stage = report['pipeline_stages']['model_training']
            if stage.get('success'):
                markdown += f"""
### Model Training ✅
- **Input File:** {stage['input_file']}
- **Output Directory:** {stage['output_dir']}
- **Model Type:** {stage['model_type']}
- **Feature Columns:** {stage['feature_columns']}
- **Training Time:** {stage['training_time']:.2f} seconds
"""
            else:
                markdown += f"""
### Model Training ❌
- **Error:** {stage.get('error', 'Unknown error')}
"""
        
        if 'evaluation' in report['pipeline_stages']:
            stage = report['pipeline_stages']['evaluation']
            if stage.get('success'):
                markdown += f"""
### Model Evaluation ✅
- **Evaluation File:** {stage['evaluation_file']}
- **ROC AUC:** {stage['roc_auc']:.4f}
- **PR AUC:** {stage['pr_auc']:.4f}
- **F1 Score:** {stage['f1_score']:.4f}
- **Precision:** {stage['precision']:.4f}
- **Recall:** {stage['recall']:.4f}
"""
            else:
                markdown += f"""
### Model Evaluation ❌
- **Error:** {stage.get('error', 'Unknown error')}
"""
        
        markdown += f"""
## Next Steps

1. **API Deployment:** The trained model is ready for API deployment
2. **Monitoring:** Set up model performance monitoring
3. **Retraining:** Schedule periodic model retraining
4. **Production:** Deploy to production environment

## Files Generated

- **Cleaned Data:** `data/processed/cleaned_blood_donation_data.csv`
- **Engineered Features:** `data/processed/engineered_features.csv`
- **Trained Model:** `models/donor_prediction/trained_models/`
- **Feature Artifacts:** `models/feature_engineering/`
- **Evaluation Results:** `reports/model_evaluation.json`
- **Pipeline Report:** `reports/pipeline_report.json`

---
*Report generated automatically by Blood Donation Prediction System*
"""
        
        return markdown
    
    def run_complete_pipeline(self) -> bool:
        """
        Run the complete pipeline from start to finish.
        
        Returns:
            bool: True if successful, False otherwise
        """
        logger.info("🚀 Starting Blood Donation Prediction System Pipeline")
        logger.info("=" * 80)
        
        start_time = time.time()
        
        try:
            # Run all pipeline stages
            stages = [
                ("Data Cleaning", self.run_data_cleaning),
                ("Feature Engineering", self.run_feature_engineering),
                ("Model Training", self.run_model_training),
                ("Model Evaluation", self.run_evaluation)
            ]
            
            for stage_name, stage_func in stages:
                logger.info(f"\n🔄 Running {stage_name}...")
                success = stage_func()
                
                if not success:
                    logger.error(f"❌ {stage_name} failed. Stopping pipeline.")
                    return False
                
                logger.info(f"✅ {stage_name} completed successfully!")
            
            # Generate final report
            logger.info("\n📊 Generating pipeline report...")
            self.generate_report()
            
            total_time = time.time() - start_time
            logger.info(f"\n🎉 Pipeline completed successfully in {total_time:.2f} seconds!")
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Pipeline failed with error: {e}")
            return False

def main():
    """Main entry point for the pipeline."""
    parser = argparse.ArgumentParser(description="Blood Donation Prediction System Pipeline")
    parser.add_argument(
        "--config", 
        type=str, 
        default="config/model_config.yaml",
        help="Path to configuration file"
    )
    parser.add_argument(
        "--stage",
        type=str,
        choices=["clean", "engineer", "train", "evaluate", "all"],
        default="all",
        help="Pipeline stage to run"
    )
    parser.add_argument(
        "--skip-report",
        action="store_true",
        help="Skip report generation"
    )
    
    args = parser.parse_args()
    
    try:
        # Initialize pipeline
        pipeline = BloodDonationPipeline(args.config)
        
        if args.stage == "all":
            # Run complete pipeline
            success = pipeline.run_complete_pipeline()
        else:
            # Run specific stage
            if args.stage == "clean":
                success = pipeline.run_data_cleaning()
            elif args.stage == "engineer":
                success = pipeline.run_feature_engineering()
            elif args.stage == "train":
                success = pipeline.run_model_training()
            elif args.stage == "evaluate":
                success = pipeline.run_evaluation()
            
            # Generate report if requested
            if success and not args.skip_report:
                pipeline.generate_report()
        
        if success:
            logger.info("🎉 Pipeline stage completed successfully!")
            sys.exit(0)
        else:
            logger.error("❌ Pipeline stage failed!")
            sys.exit(1)
            
    except Exception as e:
        logger.error(f"❌ Pipeline failed with error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()

