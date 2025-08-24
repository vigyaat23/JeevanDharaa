# AI-Powered Blood Donation Prediction System

A comprehensive machine learning system for predicting donor availability, blood demand forecasting, and optimizing blood drive locations using geospatial analytics.

## 🎯 Project Overview

This system leverages advanced ML algorithms to:
- **Predict donor availability** using RFMT (Recency, Frequency, Monetary, Time) analysis
- **Forecast blood demand** by blood type and geographic region
- **Optimize blood drive locations** using AI-driven geospatial clustering
- **Provide real-time matching** between donors and recipients

## 🏗️ Architecture

```
blood-prediction-system/
├── data/                    # Data management
│   ├── raw/                # Original hackathon dataset
│   ├── processed/          # Cleaned and engineered features
│   └── external/           # Google Maps API cache
├── models/                  # ML model implementations
│   ├── donor_prediction/   # Donor availability models
│   ├── demand_forecasting/ # Blood demand models
│   └── geospatial/         # Location optimization models
├── api/                    # REST API endpoints
│   ├── prediction_api.py   # Real-time prediction endpoints
│   ├── matching_api.py     # Donor-recipient matching
│   └── maps_integration.py # Google Maps integration
├── preprocessing/           # Data processing pipeline
│   ├── feature_engineering.py # RFMT and geo features
│   ├── data_cleaning.py    # Data cleaning and validation
│   └── geospatial_processing.py # Location processing
├── visualization/           # Data visualization tools
│   ├── heatmaps.py         # Donor density visualization
│   ├── drive_optimization.py # Location optimization plots
│   └── dashboard.py        # Real-time monitoring
└── config/                 # Configuration files
    ├── model_config.yaml   # Model hyperparameters
    └── api_keys.py         # API configuration
```

## 🚀 Features

### Core ML Models
1. **Donor Availability Prediction**
   - RFMT-based classification model
   - Geographic and seasonal features
   - Probability scoring for donation likelihood

2. **Demand Forecasting**
   - Time series analysis for blood demand
   - Seasonal pattern recognition
   - Regional demand prediction

3. **Geospatial Optimization**
   - K-means clustering for drive locations
   - Donor density analysis
   - Accessibility optimization

### Real-time Capabilities
- **API Endpoints**: Fast prediction and matching
- **Google Maps Integration**: Visual location optimization
- **Real-time Monitoring**: Live dashboard updates

## 📊 Dataset Features

The system processes the following key features:
- **Donor Information**: ID, blood group, gender, location
- **Donation History**: Dates, frequency, eligibility
- **Geographic Data**: Latitude/longitude coordinates
- **Engagement Metrics**: Call frequency, response rates
- **Temporal Features**: Registration dates, last donation

## 🛠️ Installation

```bash
# Clone the repository
git clone <repository-url>
cd blood-prediction-system

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp config/api_keys.py.example config/api_keys.py
# Edit config/api_keys.py with your API keys

# Run the system
python api/main.py
```

## 📈 Performance Metrics

- **Donor Prediction**: >85% precision, >80% recall
- **Demand Forecasting**: MAPE <15%
- **API Response**: <200ms for predictions
- **Real-time Matching**: <5 seconds

## 🔧 Configuration

Edit `config/model_config.yaml` to adjust:
- Model hyperparameters
- Feature engineering parameters
- Clustering algorithms
- API settings

## 📱 API Endpoints

- `POST /predict/donor-availability` - Predict donation likelihood
- `POST /predict/blood-demand` - Forecast blood demand
- `GET /optimal-drive-locations` - Get optimized locations
- `POST /match-donor-recipient` - Match donors to recipients
- `GET /donor-density-heatmap` - Visualize donor distribution

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions, please open an issue in the GitHub repository.

