#!/usr/bin/env python3
"""
Test script for export functionality
"""

import requests

def test_export():
    base_url = "http://localhost:5000"
    
    print("🔍 Testing Export Functionality...")
    
    # Test CSV export
    try:
        response = requests.get(f"{base_url}/admin/export/reports?format=csv")
        if response.status_code == 200:
            print("✅ CSV Export - Working")
            print(f"   Content-Type: {response.headers.get('content-type')}")
            print(f"   Content-Disposition: {response.headers.get('content-disposition')}")
        else:
            print(f"❌ CSV Export failed: {response.status_code}")
    except Exception as e:
        print(f"❌ CSV Export error: {e}")
    
    # Test PDF export
    try:
        response = requests.get(f"{base_url}/admin/export/reports?format=pdf")
        if response.status_code == 200:
            print("✅ PDF Export - Working")
            print(f"   Content-Type: {response.headers.get('content-type')}")
            print(f"   Content-Disposition: {response.headers.get('content-disposition')}")
        else:
            print(f"❌ PDF Export failed: {response.status_code}")
    except Exception as e:
        print(f"❌ PDF Export error: {e}")
    
    # Test Excel export
    try:
        response = requests.get(f"{base_url}/admin/export/reports?format=excel")
        if response.status_code == 200:
            print("✅ Excel Export - Working")
            print(f"   Content-Type: {response.headers.get('content-type')}")
            print(f"   Content-Disposition: {response.headers.get('content-disposition')}")
        else:
            print(f"❌ Excel Export failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Excel Export error: {e}")
    
    print("\n🚀 Export Testing Complete!")

if __name__ == "__main__":
    test_export()
