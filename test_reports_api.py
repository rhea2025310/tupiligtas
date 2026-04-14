#!/usr/bin/env python3
"""
Test the /api/reports endpoint to see what data it returns
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'app'))

from app import create_app, db
from app.models.report import Report

app = create_app()

with app.test_client() as client:
    print("Testing /api/reports endpoint...")
    
    # Test the endpoint
    response = client.get('/api/reports')
    print(f"Response status: {response.status_code}")
    
    if response.status_code == 200:
        data = response.get_json()
        print(f"Reports returned by API: {len(data.get('reports', []))}")
        
        # Check if there are any filters
        print("\nFirst few reports from API:")
        for i, report in enumerate(data.get('reports', [])[:5]):
            print(f"  {i+1}. ID: {report['id']}, Status: {report['status']}, Category: {report['category']}")
    else:
        print(f"Error: {response.status_code}")
        print(response.data.decode())

# Also check total reports in database
with app.app_context():
    total_reports = Report.query.count()
    print(f"\nTotal reports in database: {total_reports}")
