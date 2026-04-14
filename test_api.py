#!/usr/bin/env python3
"""
Test script for the new location API endpoints
"""

import requests
import json

def test_api_endpoints():
    base_url = "http://localhost:5000"
    
    print("🔍 Testing API Endpoints...")
    
    # Test 1: Get all barangays
    try:
        response = requests.get(f"{base_url}/api/barangays")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ GET /api/barangays - {len(data['data'])} barangays loaded")
            print(f"   Sample: {data['data'][0]['name']}")
        else:
            print(f"❌ GET /api/barangays failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Error testing barangays: {e}")
    
    # Test 2: Get puroks for first barangay
    try:
        response = requests.get(f"{base_url}/api/barangays")
        barangays = response.json()
        first_barangay_id = barangays['data'][0]['id']
        
        response = requests.get(f"{base_url}/api/puroks/{first_barangay_id}")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ GET /api/puroks/{first_barangay_id} - {len(data['data'])} puroks loaded")
            print(f"   Sample: {data['data'][0]['name']} ({data['data'][0]['type']})")
        else:
            print(f"❌ GET /api/puroks failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Error testing puroks: {e}")
    
    # Test 3: Detect barangay from coordinates
    try:
        # Coordinates for Crossing Rubber area
        lat, lng = 6.35, 124.97
        response = requests.get(f"{base_url}/api/detect-barangay?lat={lat}&lng={lng}")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ GET /api/detect-barangay - Detected: {data['data']['barangay']['name']}")
            print(f"   Street: {data['data']['detected_street']}")
            print(f"   Puroks available: {len(data['data']['puroks'])}")
        else:
            print(f"❌ GET /api/detect-barangay failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Error testing detection: {e}")
    
    print("\n🚀 API Testing Complete!")

if __name__ == "__main__":
    test_api_endpoints()
