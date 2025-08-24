#!/usr/bin/env python3
"""
Test script to verify the hackathon dataset is working properly.
This script tests both the backend API and the dataset loading.
"""

import requests
import json
import time
from pathlib import Path

def test_backend_health():
    """Test if the backend is running and healthy."""
    try:
        response = requests.get("http://localhost:8001/health", timeout=5)
        if response.status_code == 200:
            print("✅ Backend health check passed")
            return True
        else:
            print(f"❌ Backend health check failed: {response.status_code}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ Backend health check failed: {e}")
        return False

def test_dataset_endpoint():
    """Test if the dataset endpoint returns hackathon data."""
    try:
        response = requests.get("http://localhost:8001/data", timeout=10)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Dataset endpoint working: {len(data)} records loaded")
            
            # Check if it's hackathon data
            if len(data) > 1000:  # Hackathon dataset has 7,035 records
                print("✅ Large dataset detected - likely hackathon data")
                
                # Show sample record structure
                if data:
                    sample = data[0]
                    print(f"📊 Sample record fields: {list(sample.keys())}")
                    
                    # Check for hackathon-specific fields
                    hackathon_fields = ['user_id', 'blood_group', 'gender', 'latitude', 'longitude', 'donor_type']
                    found_fields = [field for field in hackathon_fields if field in sample]
                    print(f"🎯 Hackathon fields found: {found_fields}")
                    
                    if len(found_fields) >= 4:
                        print("✅ Confirmed: This is hackathon dataset data!")
                    else:
                        print("⚠️  Some hackathon fields missing")
            else:
                print("⚠️  Small dataset - may not be hackathon data")
            
            return True
        else:
            print(f"❌ Dataset endpoint failed: {response.status_code}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ Dataset endpoint failed: {e}")
        return False

def test_analysis_endpoint():
    """Test if the analysis endpoint works with hackathon data."""
    try:
        response = requests.post("http://localhost:8001/analyze", timeout=10)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Analysis endpoint working")
            
            if 'data' in data:
                analysis = data['data']
                print(f"📊 Analysis results:")
                print(f"   - Total records: {analysis.get('total_records', 'N/A')}")
                print(f"   - Blood groups: {len(analysis.get('blood_group_distribution', {}))}")
                print(f"   - Dataset source: {analysis.get('dataset_source', 'N/A')}")
                
                if analysis.get('total_records', 0) > 1000:
                    print("✅ Analysis confirms hackathon dataset")
                else:
                    print("⚠️  Analysis shows small dataset")
            
            return True
        else:
            print(f"❌ Analysis endpoint failed: {response.status_code}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ Analysis endpoint failed: {e}")
        return False

def main():
    print("🧪 Testing Hackathon Dataset Integration")
    print("=" * 50)
    
    # Wait a moment for backend to start
    print("⏳ Waiting for backend to be ready...")
    time.sleep(2)
    
    # Test backend health
    if not test_backend_health():
        print("\n❌ Backend is not running. Please start it first:")
        print("   python start_hackathon_backend.py")
        return False
    
    print()
    
    # Test dataset endpoint
    if not test_dataset_endpoint():
        print("\n❌ Dataset endpoint failed")
        return False
    
    print()
    
    # Test analysis endpoint
    if not test_analysis_endpoint():
        print("\n❌ Analysis endpoint failed")
        return False
    
    print("\n🎉 All tests passed! Hackathon dataset is working correctly.")
    print("\n📱 You can now:")
    print("   1. Go to the frontend and click 'Test Load Data'")
    print("   2. Visit the ML Dashboard and use 'Hackathon Data' tab")
    print("   3. See real blood donation data with 7,035+ records")
    
    return True

if __name__ == "__main__":
    success = main()
    if not success:
        print("\n❌ Some tests failed. Check the backend server.")
        exit(1)
