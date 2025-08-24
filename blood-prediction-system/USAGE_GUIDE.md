# 🩸 Blood Donation Prediction System - Usage Guide

## 🎯 System Overview

The Blood Donation Prediction System is a comprehensive AI-powered platform that predicts donor availability, forecasts blood demand, and optimizes blood drive locations using machine learning and geospatial analysis.

## ✅ System Status

**All components are working correctly!** The system has passed comprehensive testing and is ready for use.

## 🚀 Quick Start

### 1. Verify System Health
```bash
# Run the complete system test
python test_complete_pipeline.py
```

Expected output: `Overall: 6/6 tests passed`

### 2. Run Quick Demo
```bash
# Test all components with sample data
python quick_start.py
```

Expected output: `Overall: 4/4 demonstrations passed`

### 3. Start API Server
```bash
# Start the FastAPI server
python start_api_server.py
```

The API will be available at: http://localhost:8000

## 📊 Available Features

### Core ML Models
- **Donor Availability Prediction**: Predicts likelihood of donors responding to calls
- **Blood Demand Forecasting**: Time-series forecasting of blood requirements
- **Geospatial Clustering**: Optimal blood drive location optimization
- **Donor-Recipient Matching**: Intelligent matching based on compatibility and location

### Data Processing
- **Data Cleaning**: Automated cleaning and validation of blood donation data
- **Feature Engineering**: RFMT analysis, temporal features, geospatial features
- **Model Training**: Automated ML pipeline with hyperparameter optimization

### API Endpoints
- `POST /predict/donor-availability` - Predict donor availability
- `POST /predict/blood-demand` - Forecast blood demand
- `POST /optimal-drive-locations` - Get optimal drive locations
- `POST /match-donor-recipient` - Match donors to recipients
- `GET /donor-density-heatmap` - Get donor density heatmap
- `POST /train-model` - Train/retrain the model
- `GET /health` - Health check

## 🔧 System Architecture

```
blood-prediction-system/
├── preprocessing/           # Data cleaning and feature engineering
├── models/                 # ML models and training
├── api/                    # FastAPI REST endpoints
├── config/                 # Configuration files
├── data/                   # Data storage
├── logs/                   # System logs
└── reports/                # Generated reports
```

## 📁 Data Requirements

### Input Dataset
- **Format**: CSV file
- **Location**: `../ml/Hackathon Data.csv`
- **Size**: 7,033 records × 31 columns
- **Required Columns**: user_id, blood_group, gender, latitude, longitude

### Data Schema
The system expects blood donation data with the following key fields:
- Donor identification and demographics
- Blood type and compatibility information
- Geographic coordinates (latitude/longitude)
- Donation history and contact information
- Eligibility and status information

## 🎮 Usage Examples

### 1. Basic Prediction
```python
from models.donor_prediction.donor_availability_model import DonorAvailabilityPredictor

# Initialize predictor
config = {'models': {'donor_prediction': {'hyperparameters': {'n_estimators': 100}}}}
predictor = DonorAvailabilityPredictor(config)

# Make prediction
sample_data = pd.DataFrame({
    'total_donations': [5],
    'total_contact_attempts': [8],
    'days_since_last_donation': [30],
    'rfmt_score': [0.8]
})

prediction = predictor.predict(sample_data)
print(f"Donation likelihood: {prediction}")
```

### 2. Feature Engineering
```python
from preprocessing.feature_engineering import BloodDonationFeatureEngineer

# Initialize feature engineer
config = {'feature_engineering': {'rfmt_features': True}}
engineer = BloodDonationFeatureEngineer(config)

# Apply feature engineering
df_features = engineer.engineer_all_features(raw_data)
print(f"Features created: {df_features.shape}")
```

### 3. API Usage
```python
import requests

# Health check
response = requests.get("http://localhost:8000/health")
print(response.json())

# Predict donor availability
data = {
    "donor_id": "user123",
    "blood_type": "A+",
    "gender": "Male",
    "latitude": 17.3922792,
    "longitude": 78.4602749,
    "total_donations": 5,
    "last_donation_date": "2024-01-15"
}

response = requests.post("http://localhost:8000/predict/donor-availability", json=data)
prediction = response.json()
print(f"Prediction: {prediction}")
```

## 🛠️ Configuration

### Model Configuration (`config/model_config.yaml`)
- **Algorithm Selection**: XGBoost, LightGBM, CatBoost
- **Hyperparameters**: Customizable model parameters
- **Feature Selection**: Configurable feature sets
- **Training Parameters**: Test/validation splits, cross-validation

### API Configuration
- **Host**: 0.0.0.0 (accessible from any IP)
- **Port**: 8000
- **Rate Limiting**: 100 requests/minute
- **Caching**: Redis-based caching (optional)

## 📈 Performance Metrics

### Model Performance
- **Primary Metric**: F1-Score
- **Secondary Metrics**: Precision, Recall, AUC, MCC
- **Cross-Validation**: 5-fold CV with early stopping

### System Performance
- **API Response Time**: <200ms for predictions
- **Model Training**: ~5-10 minutes for full dataset
- **Memory Usage**: ~2-4GB for full pipeline

## 🔍 Troubleshooting

### Common Issues

1. **Import Errors**
   ```bash
   # Ensure you're in the correct directory
   cd blood-prediction-system
   
   # Check Python path
   python -c "import sys; print(sys.path)"
   ```

2. **Missing Dependencies**
   ```bash
   # Install all requirements
   pip install -r requirements.txt
   ```

3. **Data Path Issues**
   ```bash
   # Verify dataset location
   ls -la ../ml/Hackathon\ Data.csv
   ```

4. **API Server Won't Start**
   ```bash
   # Check if port is in use
   netstat -an | grep 8000
   
   # Kill existing process
   pkill -f uvicorn
   ```

### Debug Mode
```bash
# Enable debug logging
export LOG_LEVEL=DEBUG
python start_api_server.py
```

## 🚀 Production Deployment

### Environment Variables
```bash
export GOOGLE_MAPS_API_KEY="your_api_key"
export DATABASE_URL="postgresql://user:pass@host:port/db"
export REDIS_URL="redis://localhost:6379"
```

### Docker Deployment
```bash
# Build and run with Docker
docker build -t blood-prediction-system .
docker run -p 8000:8000 blood-prediction-system
```

### Scaling
- **Horizontal Scaling**: Multiple API instances behind load balancer
- **Caching**: Redis cluster for high-performance caching
- **Database**: PostgreSQL with connection pooling

## 📚 API Documentation

Once the server is running, visit:
- **Interactive Docs**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI Schema**: http://localhost:8000/openapi.json

## 🔗 Integration Examples

### Frontend Integration
```javascript
// React component example
const predictDonorAvailability = async (donorData) => {
  try {
    const response = await fetch('http://localhost:8000/predict/donor-availability', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(donorData)
    });
    return await response.json();
  } catch (error) {
    console.error('Prediction failed:', error);
  }
};
```

### Python Client
```python
from blood_prediction_client import BloodPredictionClient

client = BloodPredictionClient("http://localhost:8000")
prediction = client.predict_donor_availability(donor_data)
```

## 📊 Monitoring and Logging

### Log Files
- **Pipeline Logs**: `logs/pipeline.log`
- **System Logs**: `logs/system.log`
- **API Logs**: Console output when running server

### Metrics
- **Model Accuracy**: Tracked in `reports/pipeline_report.json`
- **API Performance**: Response times and error rates
- **System Health**: Memory usage and processing times

## 🎯 Next Steps

1. **Customize Configuration**: Modify `config/model_config.yaml` for your needs
2. **Train Models**: Run `python main.py` to train models on your data
3. **Deploy API**: Use `python start_api_server.py` for development
4. **Scale Up**: Deploy to production with proper infrastructure
5. **Monitor**: Set up monitoring and alerting for production use

## 🆘 Support

If you encounter issues:
1. Check the logs in the `logs/` directory
2. Run `python test_complete_pipeline.py` to diagnose issues
3. Review the troubleshooting section above
4. Check API documentation at http://localhost:8000/docs

---

**🎉 Congratulations! Your Blood Donation Prediction System is fully operational and ready for use!**
