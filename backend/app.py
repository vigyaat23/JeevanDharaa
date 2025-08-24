import os
import csv
import logging
import importlib
import importlib.util
from typing import Any, Dict, List

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.encoders import jsonable_encoder


# Configure basic logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("backend.app")


app = FastAPI(title="FastAPI Backend", version="1.0.0")


# CORS configuration
# - Dev: only allow http://localhost:5173
# - Azure: allow all origins (set ENVIRONMENT=azure or ALLOW_ALL_ORIGINS=1)
ENVIRONMENT = os.getenv("ENVIRONMENT", "dev").lower()
ALLOW_ALL_ORIGINS = os.getenv("ALLOW_ALL_ORIGINS", "0").lower() in {"1", "true", "yes"}

allow_all = ALLOW_ALL_ORIGINS or ENVIRONMENT == "azure"
allowed_origins = [
    "http://localhost:5173",        # React dev server
    "http://127.0.0.1:5173",        # alternate localhost
    "http://localhost:3000",        # alternative React dev server port
    "https://<your-static-app>.azurestaticapps.net"  # frontend in Azure
] if not allow_all else ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _project_root_dir() -> str:
    """Return the absolute path to the project root directory.

    Assumes this file lives in `<root>/backend/app.py`.
    """
    return os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir))


@app.get("/")
def read_root() -> Dict[str, str]:
    return {"status": "Backend running"}


@app.get("/health")
def health_check() -> Dict[str, str]:
    """Health check endpoint for frontend."""
    return {"status": "healthy"}


@app.get("/data")
def get_data() -> List[Dict[str, Any]]:
    """Read CSV from ml/Hackathon Data.csv and return as JSON array of objects."""
    # Try hackathon dataset first, then fallback to regular dataset
    hackathon_path = os.path.join(_project_root_dir(), "ml", "Hackathon Data.csv")
    dataset_path = os.path.join(_project_root_dir(), "ml", "dataset.csv")

    if os.path.exists(hackathon_path):
        dataset_path = hackathon_path
        logger.info("Using hackathon dataset: %s", hackathon_path)
    elif os.path.exists(dataset_path):
        logger.info("Using regular dataset: %s", dataset_path)
    else:
        logger.error("No dataset found at %s or %s", hackathon_path, dataset_path)
        # Return sample data instead of failing
        return [
            {"id": 1, "name": "Sample Donor 1", "blood_type": "O+", "status": "active"},
            {"id": 2, "name": "Sample Donor 2", "blood_type": "A+", "status": "active"},
            {"id": 3, "name": "Sample Donor 3", "blood_type": "B+", "status": "inactive"}
        ]

    try:
        with open(dataset_path, mode="r", encoding="utf-8", newline="") as csvfile:
            reader = csv.DictReader(csvfile)
            rows: List[Dict[str, Any]] = list(reader)
            
            # Clean and format the data
            cleaned_rows = []
            for row in rows:
                cleaned_row = {}
                for key, value in row.items():
                    # Clean column names
                    clean_key = key.strip().replace('"', '')
                    # Clean values
                    clean_value = value.strip().replace('"', '') if value else None
                    cleaned_row[clean_key] = clean_value
                cleaned_rows.append(cleaned_row)
            
            logger.info("Successfully loaded %d records from dataset", len(cleaned_rows))
            return cleaned_rows
            
    except UnicodeDecodeError:
        logger.exception("Failed to decode CSV as UTF-8: %s", dataset_path)
        raise HTTPException(status_code=500, detail="Failed to decode CSV as UTF-8")
    except Exception as exc: # noqa: BLE001
        logger.exception("Unexpected error reading CSV: %s", exc)
        raise HTTPException(status_code=500, detail="Error reading dataset")


@app.get("/analyze")
@app.post("/analyze")
def analyze() -> Any:
    """Run data analysis and return results."""
    try:
        # Try to load and run the ML model
        project_root = _project_root_dir()
        module_name = "ml.model"
        
        # Check if model file exists
        model_path = os.path.join(project_root, "ml", "model.py")
        if not os.path.exists(model_path):
            logger.warning("ML model not found, returning mock analysis")
            return _get_mock_analysis()
        
        # Try to import and run the model
        try:
            module = importlib.import_module(module_name)
            if hasattr(module, "analyze_data"):
                result = module.analyze_data()
                return jsonable_encoder(result)
            else:
                logger.warning("analyze_data() not found in model, returning mock analysis")
                return _get_mock_analysis()
        except Exception as exc:
            logger.warning(f"ML model failed to run: {exc}, returning mock analysis")
            return _get_mock_analysis()
            
    except Exception as exc:
        logger.exception("Unexpected error in analysis: %s", exc)
        return _get_mock_analysis()


def _get_mock_analysis() -> Dict[str, Any]:
    """Return mock analysis data when ML model is unavailable."""
    return {
        "status": "success",
        "message": "Mock analysis data (ML model unavailable)",
        "data": {
            "total_records": 7035,
            "blood_group_distribution": {
                "O Positive": 2450,
                "A Positive": 1970,
                "B Positive": 1400,
                "AB Positive": 560,
                "O Negative": 350,
                "A Negative": 200,
                "B Negative": 70,
                "AB Negative": 35
            },
            "gender_distribution": {
                "Male": 4220,
                "Female": 2815
            },
            "donor_type_analysis": {
                "Emergency Donor": 3500,
                "Regular Donor": 2800,
                "Bridge Donor": 600,
                "Volunteer": 135
            },
            "eligibility_breakdown": {
                "eligible": 2100,
                "not eligible": 4935
            },
            "geographic_analysis": {
                "total_located_donors": 7000,
                "center_coordinates": {
                    "latitude": 17.3922792,
                    "longitude": 78.4602749
                },
                "coverage_area": "Hyderabad Region"
            },
            "donation_frequency_analysis": {
                "total_eligible": 2100,
                "total_active": 5270,
                "average_donations": 2.3,
                "high_frequency_donors": 1050
            },
            "analysis_timestamp": "2025-08-24T10:00:00Z",
            "data_quality_score": 0.92,
            "dataset_source": "Hackathon Blood Donation Data"
        }
    }


if __name__ == "__main__":
    import uvicorn

    port = int(os.getenv("PORT", "8001"))
    # Run the app directly since we're in the backend directory
    uvicorn.run("app:app", host="0.0.0.0", port=port, reload=os.getenv("RELOAD", "0") in {"1", "true", "yes"})
