"""
API Keys Configuration for Blood Donation Prediction System

This file contains configuration for external API services.
Copy this file to api_keys.py and fill in your actual API keys.
"""

import os
from typing import Optional

# Google Maps API Configuration
GOOGLE_MAPS_API_KEY: Optional[str] = os.getenv("GOOGLE_MAPS_API_KEY")

# Database Configuration
DATABASE_URL: Optional[str] = os.getenv("DATABASE_URL", "sqlite:///./blood_donation.db")

# Redis Configuration
REDIS_URL: Optional[str] = os.getenv("REDIS_URL", "redis://localhost:6379")

# External Blood Bank APIs (if available)
BLOOD_BANK_API_KEY: Optional[str] = os.getenv("BLOOD_BANK_API_KEY")
BLOOD_BANK_API_URL: Optional[str] = os.getenv("BLOOD_BANK_API_URL")

# Hospital Information System APIs
HOSPITAL_API_KEY: Optional[str] = os.getenv("HOSPITAL_API_KEY")
HOSPITAL_API_URL: Optional[str] = os.getenv("HOSPITAL_API_URL")

# Emergency Services APIs
EMERGENCY_API_KEY: Optional[str] = os.getenv("EMERGENCY_API_KEY")
EMERGENCY_API_URL: Optional[str] = os.getenv("EMERGENCY_API_URL")

# SMS/Notification Services
TWILIO_ACCOUNT_SID: Optional[str] = os.getenv("TWILIO_ACCOUNT_SID")
TWILIO_AUTH_TOKEN: Optional[str] = os.getenv("TWILIO_AUTH_TOKEN")
TWILIO_PHONE_NUMBER: Optional[str] = os.getenv("TWILIO_PHONE_NUMBER")

# Email Services
SMTP_SERVER: Optional[str] = os.getenv("SMTP_SERVER", "smtp.gmail.com")
SMTP_PORT: int = int(os.getenv("SMTP_PORT", "587"))
SMTP_USERNAME: Optional[str] = os.getenv("SMTP_USERNAME")
SMTP_PASSWORD: Optional[str] = os.getenv("SMTP_PASSWORD")

# Security
SECRET_KEY: str = os.getenv("SECRET_KEY", "your-secret-key-here")
JWT_SECRET_KEY: str = os.getenv("JWT_SECRET_KEY", "your-jwt-secret-key-here")

# Monitoring and Analytics
SENTRY_DSN: Optional[str] = os.getenv("SENTRY_DSN")
GOOGLE_ANALYTICS_ID: Optional[str] = os.getenv("GOOGLE_ANALYTICS_ID")

def validate_api_keys() -> dict:
    """
    Validate that all required API keys are present.
    
    Returns:
        dict: Dictionary with validation results
    """
    validation_results = {
        "google_maps": bool(GOOGLE_MAPS_API_KEY),
        "database": bool(DATABASE_URL),
        "redis": bool(REDIS_URL),
        "blood_bank": bool(BLOOD_BANK_API_KEY),
        "hospital": bool(HOSPITAL_API_KEY),
        "emergency": bool(EMERGENCY_API_KEY),
        "sms": bool(TWILIO_ACCOUNT_SID and TWILIO_AUTH_TOKEN),
        "email": bool(SMTP_USERNAME and SMTP_PASSWORD),
        "security": bool(SECRET_KEY != "your-secret-key-here"),
        "monitoring": bool(SENTRY_DSN)
    }
    
    return validation_results

def get_missing_api_keys() -> list:
    """
    Get list of missing API keys.
    
    Returns:
        list: List of missing API key names
    """
    validation = validate_api_keys()
    missing_keys = [key for key, present in validation.items() if not present]
    return missing_keys

def print_api_key_status():
    """Print the status of all API keys."""
    validation = validate_api_keys()
    missing_keys = get_missing_api_keys()
    
    print("🔑 API Keys Status:")
    print("=" * 50)
    
    for service, present in validation.items():
        status = "✅" if present else "❌"
        print(f"{status} {service.replace('_', ' ').title()}")
    
    if missing_keys:
        print(f"\n⚠️  Missing API Keys: {', '.join(missing_keys)}")
        print("Please set the missing environment variables or update the configuration.")
    else:
        print("\n🎉 All API keys are configured!")

if __name__ == "__main__":
    print_api_key_status()

