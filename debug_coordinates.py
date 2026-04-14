import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'app'))

from app import create_app, db
from app.models.report import Report

app = create_app()
with app.app_context():
    reports = Report.query.all()
    print(f'Total reports: {len(reports)}')
    
    # Check coordinate ranges
    lats = [float(r.latitude) for r in reports if r.latitude]
    lngs = [float(r.longitude) for r in reports if r.longitude]
    
    print(f'Latitude range: {min(lats):.3f} to {max(lats):.3f}')
    print(f'Longitude range: {min(lngs):.3f} to {max(lngs):.3f}')
    
    # Check how many are within current bounds
    within_bounds = 0
    outside_bounds_reports = []
    for r in reports:
        if r.latitude and r.longitude:
            lat = float(r.latitude)
            lng = float(r.longitude)
            if (lat >= 6.275 and lat <= 14.0 and 
                lng >= 121.0 and lng <= 125.105):
                within_bounds += 1
            else:
                outside_bounds_reports.append({
                    'id': r.id,
                    'tracking_id': r.tracking_id,
                    'lat': lat,
                    'lng': lng,
                    'barangay': r.barangay
                })
    
    print(f'Reports within bounds: {within_bounds}')
    print(f'Reports outside bounds: {len(outside_bounds_reports)}')
    
    if outside_bounds_reports:
        print('\nFirst 5 reports outside bounds:')
        for report in outside_bounds_reports[:5]:
            print(f"  ID {report['id']} ({report['tracking_id']}): {report['lat']}, {report['lng']} - {report['barangay']}")
