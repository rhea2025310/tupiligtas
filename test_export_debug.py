#!/usr/bin/env python3
"""
Debug script for export functionality - test without auth
"""

import requests
from flask import Flask
from app import create_app
from app.models.report import Report

def test_export_direct():
    """Test export directly without authentication"""
    app = create_app()
    
    with app.app_context():
        print("🔍 Testing Export Directly...")
        
        # Get some reports
        reports = Report.query.limit(5).all()
        print(f"   Found {len(reports)} reports for testing")
        
        # Test CSV export function directly
        try:
            from app.routes.admin import export_csv
            result = export_csv(reports)
            print("✅ CSV Export Function - Working")
            print(f"   Type: {type(result)}")
        except Exception as e:
            print(f"❌ CSV Export Function error: {e}")
        
        # Test PDF export function directly
        try:
            from app.routes.admin import export_pdf
            result = export_pdf(reports)
            print("✅ PDF Export Function - Working")
            print(f"   Type: {type(result)}")
        except Exception as e:
            print(f"❌ PDF Export Function error: {e}")
        
        # Test Excel export function directly
        try:
            from app.routes.admin import export_excel
            result = export_excel(reports)
            print("✅ Excel Export Function - Working")
            print(f"   Type: {type(result)}")
        except Exception as e:
            print(f"❌ Excel Export Function error: {e}")

if __name__ == "__main__":
    test_export_direct()
