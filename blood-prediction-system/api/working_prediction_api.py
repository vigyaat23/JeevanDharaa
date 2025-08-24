"""
Working Blood Donation Prediction API - Incremental Version
"""

import os
import sys
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
import json
from pathlib import Path

# FastAPI imports
from fastapi import FastAPI, HTTPException, Depends, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
import uvicorn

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
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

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

class PredictionResponse(BaseModel):
    """Standard prediction response."""
    success: bool
    timestamp: str
    data: Dict[str, Any]
    message: str

class BloodDemandRequest(BaseModel):
    """Request for blood demand forecasting."""
    blood_type: str = Field(..., description="Blood type to forecast")
    region: str = Field(..., description="Geographic region")
    forecast_periods: int = Field(30, description="Number of days to forecast")
    include_seasonality: bool = Field(True, description="Include seasonal patterns")

# Basic endpoints
@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Blood Donation Prediction API is working!",
        "timestamp": datetime.now().isoformat(),
        "status": "success"
    }

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "service": "Blood Donation Prediction API"
    }

@app.get("/test")
async def test_endpoint():
    """Test endpoint."""
    return {
        "message": "Test endpoint is working!",
        "timestamp": datetime.now().isoformat(),
        "status": "success"
    }

# Donor availability prediction endpoint (mock version)
@app.post("/predict/donor-availability", response_model=PredictionResponse)
async def predict_donor_availability(donor_data: DonorData):
    """Predict donor availability for a specific donor."""
    try:
        logger.info(f"Predicting donor availability for donor: {donor_data.donor_id}")
        
        # Mock prediction logic for now
        import random
        availability_score = random.uniform(0.3, 0.9)
        confidence = random.uniform(0.7, 0.95)
        
        prediction_result = {
            "donor_id": donor_data.donor_id,
            "availability_score": round(availability_score, 3),
            "confidence": round(confidence, 3),
            "prediction": "Available" if availability_score > 0.6 else "Unavailable",
            "recommendations": [
                "Schedule follow-up call" if availability_score > 0.7 else "Send reminder email",
                "Consider incentives" if availability_score < 0.5 else "Standard approach"
            ],
            "blood_type": donor_data.blood_type,
            "location": {
                "latitude": donor_data.latitude,
                "longitude": donor_data.longitude
            }
        }
        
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

# Blood demand forecasting endpoint (mock version)
@app.post("/predict/blood-demand", response_model=PredictionResponse)
async def predict_blood_demand(request: BloodDemandRequest):
    """Forecast blood demand for a specific blood type and region."""
    try:
        logger.info(f"Forecasting blood demand for {request.blood_type} in {request.region}")
        
        # Mock forecast data
        import random
        forecast_values = [random.randint(50, 200) for _ in range(request.forecast_periods)]
        
        forecast_data = {
            "blood_type": request.blood_type,
            "region": request.region,
            "forecast_periods": request.forecast_periods,
            "forecast_values": forecast_values,
            "average_demand": round(sum(forecast_values) / len(forecast_values), 2),
            "peak_demand": max(forecast_values),
            "trend": "increasing" if forecast_values[-1] > forecast_values[0] else "decreasing"
        }
        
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

# Optimal drive locations endpoint (mock version)
@app.post("/optimal-drive-locations", response_model=PredictionResponse)
async def get_optimal_drive_locations():
    """Get optimal blood drive locations."""
    try:
        logger.info("Getting optimal drive locations")
        
        # Mock drive locations
        drive_locations = [
            {
                "location": "Downtown Mall",
                "latitude": 40.7589,
                "longitude": -73.9851,
                "expected_donors": 150,
                "coverage_radius_km": 5.0
            },
            {
                "location": "Community Center",
                "latitude": 40.7505,
                "longitude": -73.9934,
                "expected_donors": 120,
                "coverage_radius_km": 4.5
            },
            {
                "location": "University Campus",
                "latitude": 40.7484,
                "longitude": -73.9857,
                "expected_donors": 200,
                "coverage_radius_km": 3.0
            }
        ]
        
        return PredictionResponse(
            success=True,
            timestamp=datetime.now().isoformat(),
            data={
                "drive_locations": drive_locations,
                "total_expected_donors": sum(loc["expected_donors"] for loc in drive_locations),
                "total_coverage_area": sum(loc["coverage_radius_km"] ** 2 * 3.14159 for loc in drive_locations)
            },
            message="Optimal drive locations retrieved successfully"
        )
        
    except Exception as e:
        logger.error(f"Error getting drive locations: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get drive locations: {str(e)}"
        )

# Donor density heatmap endpoint (mock version)
@app.get("/donor-density-heatmap", response_model=PredictionResponse)
async def get_donor_density_heatmap():
    """Get donor density heatmap data."""
    try:
        logger.info("Getting donor density heatmap")
        
        # Mock heatmap data
        import random
        heatmap_data = []
        for i in range(20):
            lat = 40.7 + random.uniform(-0.1, 0.1)
            lng = -74.0 + random.uniform(-0.1, 0.1)
            density = random.randint(10, 100)
            heatmap_data.append({
                "latitude": round(lat, 6),
                "longitude": round(lng, 6),
                "donor_density": density
            })
        
        return PredictionResponse(
            success=True,
            timestamp=datetime.now().isoformat(),
            data={
                "heatmap_data": heatmap_data,
                "max_density": max(point["donor_density"] for point in heatmap_data),
                "min_density": min(point["donor_density"] for point in heatmap_data)
            },
            message="Donor density heatmap retrieved successfully"
        )
        
    except Exception as e:
        logger.error(f"Error getting heatmap: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get heatmap: {str(e)}"
        )

# Model training endpoint (mock version)
@app.post("/train-model", response_model=PredictionResponse)
async def train_model():
    """Train the ML model."""
    try:
        logger.info("Starting model training")
        
        # Mock training process
        import time
        time.sleep(1)  # Simulate training time
        
        return PredictionResponse(
            success=True,
            timestamp=datetime.now().isoformat(),
            data={
                "training_status": "completed",
                "model_accuracy": 0.87,
                "training_time_seconds": 1.0,
                "features_used": 15,
                "samples_trained": 1000
            },
            message="Model training completed successfully"
        )
        
    except Exception as e:
        logger.error(f"Error in model training: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Model training failed: {str(e)}"
        )

if __name__ == "__main__":
    # Run the API server
    uvicorn.run(
        "working_prediction_api:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
