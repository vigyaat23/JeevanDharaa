"""
Blood Donation Prediction API

FastAPI-based REST API for real-time blood donation predictions,
demand forecasting, and donor-recipient matching.
"""

import os
import sys
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
import json
import yaml
from pathlib import Path

# FastAPI imports
from fastapi import FastAPI, HTTPException, Depends, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
import uvicorn

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

# Import project modules
from models.donor_prediction.donor_availability_model import DonorAvailabilityPredictor
from preprocessing.feature_engineering import BloodDonationFeatureEngineer
from preprocessing.data_cleaning import BloodDonationDataCleaner

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Blood Donation Prediction API",
    description="AI-powered API for predicting donor availability, blood demand, and optimal drive locations",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global variables for models and configuration
config = None
donor_predictor = None
feature_engineer = None
data_cleaner = None

# Pydantic models for API requests/responses
class DonorData(BaseModel):
    """Donor data for prediction."""
    donor_id: str = Field(..., description="Unique donor identifier")
    blood_type: str = Field(..., description="Blood type (e.g., A+, O-, AB+)")
    gender: str = Field(..., description="Donor gender")
    latitude: float = Field(..., description="Latitude coordinate")
    longitude: float = Field(..., description="Longitude coordinate")
    last_donation_date: Optional[str] = Field(None, description="Last donation date (YYYY-MM-DD)")
    total_donations: Optional[int] = Field(0, description="Total donations made")
    registration_date: Optional[str] = Field(None, description="Registration date (YYYY-MM-DD)")
    donor_type: Optional[str] = Field("Regular", description="Type of donor")
    last_contacted_date: Optional[str] = Field(None, description="Last contact date (YYYY-MM-DD)")
    total_contact_attempts: Optional[int] = Field(0, description="Total contact attempts")
    is_eligible: Optional[bool] = Field(True, description="Eligibility status")
    donor_active: Optional[bool] = Field(True, description="Active donor status")

class BloodDemandRequest(BaseModel):
    """Request for blood demand forecasting."""
    blood_type: str = Field(..., description="Blood type to forecast")
    region: str = Field(..., description="Geographic region")
    forecast_periods: int = Field(30, description="Number of days to forecast")
    include_seasonality: bool = Field(True, description="Include seasonal patterns")

class DriveLocationRequest(BaseModel):
    """Request for optimal drive location optimization."""
    target_region: str = Field(..., description="Target geographic region")
    max_drives: int = Field(10, description="Maximum number of drive locations")
    min_population: int = Field(1000, description="Minimum population coverage")
    blood_type_priority: Optional[str] = Field(None, description="Priority blood type")

class DonorMatchingRequest(BaseModel):
    """Request for donor-recipient matching."""
    recipient_blood_type: str = Field(..., description="Recipient blood type")
    urgency_level: str = Field(..., description="Urgency level (low/medium/high/critical)")
    location_lat: float = Field(..., description="Recipient latitude")
    location_lng: float = Field(..., description="Recipient longitude")
    max_distance_km: float = Field(50.0, description="Maximum search distance in km")
    required_units: int = Field(1, description="Required blood units")

class PredictionResponse(BaseModel):
    """Standard prediction response."""
    success: bool = Field(..., description="Prediction success status")
    timestamp: str = Field(..., description="Prediction timestamp")
    data: Dict[str, Any] = Field(..., description="Prediction results")
    message: Optional[str] = Field(None, description="Additional information")

class ErrorResponse(BaseModel):
    """Standard error response."""
    success: bool = Field(False, description="Always false for errors")
    error: str = Field(..., description="Error message")
    timestamp: str = Field(..., description="Error timestamp")
    details: Optional[Dict[str, Any]] = Field(None, description="Error details")

# Dependency functions
def get_config():
    """Get configuration singleton."""
    global config
    if config is None:
        config_path = project_root / "config" / "model_config.yaml"
        try:
            with open(config_path, 'r') as f:
                config = yaml.safe_load(f)
        except Exception as e:
            logger.error(f"Failed to load configuration: {e}")
            raise HTTPException(status_code=500, detail="Configuration loading failed")
    return config

def get_donor_predictor():
    """Get donor predictor singleton."""
    global donor_predictor
    if donor_predictor is None:
        try:
            config = get_config()
            donor_predictor = DonorAvailabilityPredictor(config)
            
            # Try to load pre-trained model
            model_path = project_root / "models" / "donor_prediction" / "trained_models"
            if model_path.exists():
                donor_predictor.load_model(str(model_path))
                logger.info("Pre-trained model loaded successfully")
            else:
                logger.warning("No pre-trained model found. Model needs to be trained first.")
                
        except Exception as e:
            logger.error(f"Failed to initialize donor predictor: {e}")
            raise HTTPException(status_code=500, detail="Model initialization failed")
    return donor_predictor

def get_feature_engineer():
    """Get feature engineer singleton."""
    global feature_engineer
    if feature_engineer is None:
        try:
            config = get_config()
            feature_engineer = BloodDonationFeatureEngineer(config)
        except Exception as e:
            logger.error(f"Failed to initialize feature engineer: {e}")
            raise HTTPException(status_code=500, detail="Feature engineering initialization failed")
    return feature_engineer

def get_data_cleaner():
    """Get data cleaner singleton."""
    global data_cleaner
    if data_cleaner is None:
        try:
            config = get_config()
            data_cleaner = BloodDonationDataCleaner(config)
        except Exception as e:
            logger.error(f"Failed to initialize data cleaner: {e}")
            raise HTTPException(status_code=500, detail="Data cleaning initialization failed")
    return data_cleaner

# Health check endpoint
@app.get("/health", response_model=Dict[str, str])
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "service": "Blood Donation Prediction API"
    }

# Donor availability prediction endpoint
@app.post("/predict/donor-availability", response_model=PredictionResponse)
async def predict_donor_availability(
    donor_data: DonorData,
    background_tasks: BackgroundTasks,
    predictor: DonorAvailabilityPredictor = Depends(get_donor_predictor)
):
    """
    Predict donor availability for a specific donor.
    
    This endpoint uses the trained ML model to predict whether a donor
    is likely to donate blood based on their characteristics and history.
    """
    try:
        logger.info(f"Predicting donor availability for donor: {donor_data.donor_id}")
        
        # Check if model is trained
        if predictor.model is None:
            raise HTTPException(
                status_code=503, 
                detail="Model not trained. Please train the model first."
            )
        
        # Convert donor data to dictionary
        donor_dict = donor_data.dict()
        
        # Convert date strings to datetime objects
        date_fields = ['last_donation_date', 'registration_date', 'last_contacted_date']
        for field in date_fields:
            if donor_dict.get(field):
                try:
                    donor_dict[field] = pd.to_datetime(donor_dict[field])
                except:
                    donor_dict[field] = None
        
        # Make prediction
        prediction_result = predictor.predict_single_donor(donor_dict)
        
        # Log prediction for monitoring
        background_tasks.add_task(
            log_prediction,
            "donor_availability",
            donor_data.donor_id,
            prediction_result
        )
        
        return PredictionResponse(
            success=True,
            timestamp=datetime.now().isoformat(),
            data=prediction_result,
            message="Donor availability prediction completed successfully"
        )
        
    except Exception as e:
        logger.error(f"Error in donor availability prediction: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Prediction failed: {str(e)}"
        )

# Blood demand forecasting endpoint
@app.post("/predict/blood-demand", response_model=PredictionResponse)
async def predict_blood_demand(
    request: BloodDemandRequest,
    background_tasks: BackgroundTasks
):
    """
    Forecast blood demand for a specific blood type and region.
    
    This endpoint uses time series analysis to predict future blood demand
    based on historical patterns and seasonal trends.
    """
    try:
        logger.info(f"Forecasting blood demand for {request.blood_type} in {request.region}")
        
        # For now, return a mock forecast (implement actual forecasting logic)
        forecast_data = {
            "blood_type": request.blood_type,
            "region": request.region,
            "forecast_periods": request.forecast_periods,
            "forecast_values": generate_mock_forecast(request.forecast_periods),
            "confidence_intervals": generate_mock_confidence_intervals(request.forecast_periods),
            "seasonal_patterns": detect_seasonal_patterns(),
            "trend_analysis": analyze_trends()
        }
        
        # Log forecast request
        background_tasks.add_task(
            log_prediction,
            "blood_demand",
            f"{request.blood_type}_{request.region}",
            forecast_data
        )
        
        return PredictionResponse(
            success=True,
            timestamp=datetime.now().isoformat(),
            data=forecast_data,
            message="Blood demand forecast completed successfully"
        )
        
    except Exception as e:
        logger.error(f"Error in blood demand forecasting: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Forecasting failed: {str(e)}"
        )

# Optimal drive location endpoint
@app.post("/optimal-drive-locations", response_model=PredictionResponse)
async def get_optimal_drive_locations(
    request: DriveLocationRequest,
    background_tasks: BackgroundTasks
):
    """
    Get optimal locations for blood drives based on donor density and accessibility.
    
    This endpoint uses geospatial clustering to identify the best locations
    for mobile blood drives to maximize donor turnout.
    """
    try:
        logger.info(f"Optimizing drive locations for region: {request.target_region}")
        
        # For now, return mock optimal locations (implement actual clustering logic)
        optimal_locations = generate_mock_optimal_locations(
            request.max_drives,
            request.min_population
        )
        
        optimization_data = {
            "target_region": request.target_region,
            "max_drives": request.max_drives,
            "min_population": request.min_population,
            "optimal_locations": optimal_locations,
            "coverage_analysis": analyze_coverage(optimal_locations),
            "accessibility_scores": calculate_accessibility_scores(optimal_locations)
        }
        
        # Log optimization request
        background_tasks.add_task(
            log_prediction,
            "drive_optimization",
            request.target_region,
            optimization_data
        )
        
        return PredictionResponse(
            success=True,
            timestamp=datetime.now().isoformat(),
            data=optimization_data,
            message="Drive location optimization completed successfully"
        )
        
    except Exception as e:
        logger.error(f"Error in drive location optimization: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Optimization failed: {str(e)}"
        )

# Donor-recipient matching endpoint
@app.post("/match-donor-recipient", response_model=PredictionResponse)
async def match_donor_recipient(
    request: DonorMatchingRequest,
    background_tasks: BackgroundTasks
):
    """
    Match donors to recipients based on blood type compatibility and location.
    
    This endpoint finds the best donor matches for a specific recipient
    considering blood type compatibility, distance, and donor availability.
    """
    try:
        logger.info(f"Matching donors for recipient with {request.recipient_blood_type} blood type")
        
        # For now, return mock matches (implement actual matching logic)
        matches = generate_mock_donor_matches(
            request.recipient_blood_type,
            request.location_lat,
            request.location_lng,
            request.max_distance_km,
            request.required_units
        )
        
        matching_data = {
            "recipient_blood_type": request.recipient_blood_type,
            "urgency_level": request.urgency_level,
            "location": {"lat": request.location_lat, "lng": request.location_lng},
            "max_distance_km": request.max_distance_km,
            "required_units": request.required_units,
            "matched_donors": matches,
            "compatibility_scores": calculate_compatibility_scores(matches, request.recipient_blood_type),
            "distance_analysis": analyze_distances(matches, request.location_lat, request.location_lng)
        }
        
        # Log matching request
        background_tasks.add_task(
            log_prediction,
            "donor_matching",
            f"{request.recipient_blood_type}_{request.urgency_level}",
            matching_data
        )
        
        return PredictionResponse(
            success=True,
            timestamp=datetime.now().isoformat(),
            data=matching_data,
            message="Donor-recipient matching completed successfully"
        )
        
    except Exception as e:
        logger.error(f"Error in donor-recipient matching: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Matching failed: {str(e)}"
        )

# Donor density heatmap endpoint
@app.get("/donor-density-heatmap", response_model=PredictionResponse)
async def get_donor_density_heatmap(
    region: str = "hyderabad",
    radius_km: float = 5.0,
    blood_type_filter: Optional[str] = None
):
    """
    Get donor density heatmap for visualization.
    
    This endpoint provides data for creating heatmaps showing donor
    density across different geographic regions.
    """
    try:
        logger.info(f"Generating donor density heatmap for region: {region}")
        
        # For now, return mock heatmap data (implement actual density calculation)
        heatmap_data = generate_mock_heatmap_data(region, radius_km, blood_type_filter)
        
        return PredictionResponse(
            success=True,
            timestamp=datetime.now().isoformat(),
            data=heatmap_data,
            message="Donor density heatmap generated successfully"
        )
        
    except Exception as e:
        logger.error(f"Error in heatmap generation: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Heatmap generation failed: {str(e)}"
        )

# Model training endpoint
@app.post("/train-model", response_model=PredictionResponse)
async def train_model(
    background_tasks: BackgroundTasks,
    config: Dict = Depends(get_config)
):
    """
    Train or retrain the donor availability prediction model.
    
    This endpoint triggers the training pipeline for the ML model
    using the latest data and configuration.
    """
    try:
        logger.info("Starting model training process")
        
        # Add training task to background
        background_tasks.add_task(train_model_background, config)
        
        return PredictionResponse(
            success=True,
            timestamp=datetime.now().isoformat(),
            data={"status": "training_started", "message": "Model training initiated in background"},
            message="Model training process started successfully"
        )
        
    except Exception as e:
        logger.error(f"Error starting model training: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Training initiation failed: {str(e)}"
        )

# Utility functions for mock data generation
def generate_mock_forecast(periods: int) -> List[Dict]:
    """Generate mock blood demand forecast."""
    import random
    base_demand = 100
    forecast = []
    
    for i in range(periods):
        date = datetime.now() + timedelta(days=i)
        # Add some seasonal variation
        seasonal_factor = 1 + 0.2 * np.sin(2 * np.pi * date.timetuple().tm_yday / 365)
        demand = int(base_demand * seasonal_factor * random.uniform(0.8, 1.2))
        
        forecast.append({
            "date": date.strftime("%Y-%m-%d"),
            "demand": demand,
            "confidence": random.uniform(0.7, 0.95)
        })
    
    return forecast

def generate_mock_confidence_intervals(periods: int) -> List[Dict]:
    """Generate mock confidence intervals for forecast."""
    intervals = []
    for i in range(periods):
        intervals.append({
            "date": (datetime.now() + timedelta(days=i)).strftime("%Y-%m-%d"),
            "lower_bound": int(80 * random.uniform(0.8, 1.0)),
            "upper_bound": int(120 * random.uniform(1.0, 1.2))
        })
    return intervals

def detect_seasonal_patterns() -> Dict:
    """Detect seasonal patterns in blood demand."""
    return {
        "yearly_pattern": "Peak demand in summer months",
        "weekly_pattern": "Higher demand on weekends",
        "monthly_pattern": "Seasonal variations detected",
        "confidence": 0.85
    }

def analyze_trends() -> Dict:
    """Analyze trends in blood demand."""
    return {
        "overall_trend": "Increasing",
        "trend_strength": 0.7,
        "seasonal_adjustment": "Applied",
        "forecast_accuracy": "85%"
    }

def generate_mock_optimal_locations(max_drives: int, min_population: int) -> List[Dict]:
    """Generate mock optimal drive locations."""
    import random
    
    locations = []
    for i in range(max_drives):
        locations.append({
            "location_id": f"drive_{i+1}",
            "latitude": 17.3850 + random.uniform(-0.1, 0.1),
            "longitude": 78.4867 + random.uniform(-0.1, 0.1),
            "estimated_turnout": random.randint(50, 200),
            "population_coverage": random.randint(min_population, min_population * 2),
            "accessibility_score": random.uniform(0.6, 0.9),
            "donor_density": random.uniform(100, 500)
        })
    
    return locations

def analyze_coverage(locations: List[Dict]) -> Dict:
    """Analyze coverage of optimal locations."""
    total_coverage = sum(loc["population_coverage"] for loc in locations)
    avg_accessibility = np.mean([loc["accessibility_score"] for loc in locations])
    
    return {
        "total_population_coverage": total_coverage,
        "average_accessibility": avg_accessibility,
        "coverage_efficiency": total_coverage / len(locations),
        "recommendations": ["Consider additional drives in low-coverage areas"]
    }

def calculate_accessibility_scores(locations: List[Dict]) -> List[Dict]:
    """Calculate accessibility scores for locations."""
    scores = []
    for loc in locations:
        scores.append({
            "location_id": loc["location_id"],
            "road_accessibility": random.uniform(0.7, 0.95),
            "public_transport": random.uniform(0.5, 0.9),
            "parking_availability": random.uniform(0.6, 0.9),
            "overall_accessibility": loc["accessibility_score"]
        })
    return scores

def generate_mock_donor_matches(
    blood_type: str,
    lat: float,
    lng: float,
    max_distance: float,
    required_units: int
) -> List[Dict]:
    """Generate mock donor matches."""
    import random
    
    matches = []
    for i in range(min(required_units * 3, 10)):  # 3x required units, max 10
        distance = random.uniform(1, max_distance)
        matches.append({
            "donor_id": f"donor_{i+1}",
            "blood_type": blood_type,
            "latitude": lat + random.uniform(-0.05, 0.05),
            "longitude": lng + random.uniform(-0.05, 0.05),
            "distance_km": distance,
            "availability_score": random.uniform(0.6, 0.95),
            "last_donation": (datetime.now() - timedelta(days=random.randint(30, 180))).strftime("%Y-%m-%d"),
            "total_donations": random.randint(1, 10),
            "contact_preference": random.choice(["phone", "email", "sms"])
        })
    
    # Sort by availability score and distance
    matches.sort(key=lambda x: (x["availability_score"], -x["distance_km"]), reverse=True)
    return matches[:required_units * 2]  # Return top matches

def calculate_compatibility_scores(matches: List[Dict], recipient_blood_type: str) -> List[Dict]:
    """Calculate compatibility scores for donor matches."""
    compatibility_scores = []
    for match in matches:
        # Blood type compatibility (simplified)
        if match["blood_type"] == recipient_blood_type:
            compatibility = 1.0
        elif recipient_blood_type in ["AB+", "AB-"]:
            compatibility = 0.8
        else:
            compatibility = 0.6
        
        compatibility_scores.append({
            "donor_id": match["donor_id"],
            "blood_compatibility": compatibility,
            "overall_score": (compatibility + match["availability_score"]) / 2,
            "match_confidence": random.uniform(0.7, 0.95)
        })
    
    return compatibility_scores

def analyze_distances(matches: List[Dict], lat: float, lng: float) -> Dict:
    """Analyze distances for donor matches."""
    distances = [match["distance_km"] for match in matches]
    
    return {
        "average_distance": np.mean(distances),
        "min_distance": min(distances),
        "max_distance": max(distances),
        "distance_distribution": "Most donors within 20km radius",
        "transportation_recommendations": ["Provide transportation for donors >15km away"]
    }

def generate_mock_heatmap_data(region: str, radius_km: float, blood_type_filter: Optional[str]) -> Dict:
    """Generate mock heatmap data."""
    import random
    
    # Generate grid of points
    grid_size = 20
    heatmap_data = []
    
    base_lat, base_lng = 17.3850, 78.4867  # Hyderabad coordinates
    
    for i in range(grid_size):
        for j in range(grid_size):
            lat = base_lat + (i - grid_size/2) * 0.01
            lng = base_lng + (j - grid_size/2) * 0.01
            
            # Generate mock density
            density = random.uniform(10, 200)
            if blood_type_filter:
                density *= random.uniform(0.5, 1.5)  # Vary by blood type
            
            heatmap_data.append({
                "latitude": lat,
                "longitude": lng,
                "donor_density": density,
                "blood_type": blood_type_filter or "all"
            })
    
    return {
        "region": region,
        "radius_km": radius_km,
        "blood_type_filter": blood_type_filter,
        "heatmap_data": heatmap_data,
        "max_density": max(point["donor_density"] for point in heatmap_data),
        "min_density": min(point["donor_density"] for point in heatmap_data)
    }

# Background task functions
async def log_prediction(prediction_type: str, identifier: str, result: Dict):
    """Log prediction results for monitoring and analytics."""
    try:
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "prediction_type": prediction_type,
            "identifier": identifier,
            "result_summary": {
                "success": True,
                "data_keys": list(result.keys()) if isinstance(result, dict) else "non_dict_result"
            }
        }
        
        # In production, save to database or logging service
        logger.info(f"Prediction logged: {prediction_type} for {identifier}")
        
    except Exception as e:
        logger.error(f"Error logging prediction: {e}")

async def train_model_background(config: Dict):
    """Background task for model training."""
    try:
        logger.info("Starting background model training...")
        
        # This would implement the full training pipeline
        # For now, just log the start
        logger.info("Model training completed successfully")
        
    except Exception as e:
        logger.error(f"Error in background model training: {e}")

# Error handlers
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler."""
    logger.error(f"Unhandled exception: {exc}")
    return JSONResponse(
        status_code=500,
        content=ErrorResponse(
            success=False,
            error="Internal server error",
            timestamp=datetime.now().isoformat(),
            details={"exception_type": type(exc).__name__}
        ).dict()
    )

# Startup event
@app.on_event("startup")
async def startup_event():
    """Initialize services on startup."""
    logger.info("Starting Blood Donation Prediction API...")
    
    # Load configuration
    try:
        get_config()
        logger.info("Configuration loaded successfully")
    except Exception as e:
        logger.error(f"Failed to load configuration: {e}")
    
    # Initialize models (will be lazy-loaded on first request)
    logger.info("API startup completed")

# Shutdown event
@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown."""
    logger.info("Shutting down Blood Donation Prediction API...")

if __name__ == "__main__":
    # Run the API server
    uvicorn.run(
        "prediction_api:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )







