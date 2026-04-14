#!/usr/bin/env python3
"""
Delete all reports from the TUPI database
This will clear all reports so you can start fresh with manual input
"""

import sys
import os

# Add the app directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'app'))

from app import create_app, db
from app.models.report import Report
from app.models.notification import Notification

def delete_all_reports():
    """Delete all reports and related notifications"""
    
    app = create_app()
    
    with app.app_context():
        print("Deleting all reports and related data...")
        
        try:
            # Count current reports
            report_count = Report.query.count()
            notification_count = Notification.query.count()
            
            print(f"Current reports: {report_count}")
            print(f"Current notifications: {notification_count}")
            
            if report_count == 0:
                print("No reports to delete. Database is already empty.")
                return
            
            # Delete all notifications first (foreign key constraint)
            Notification.query.delete()
            
            # Delete all reports
            Report.query.delete()
            
            # Commit changes
            db.session.commit()
            
            print(f"Successfully deleted {report_count} reports and {notification_count} notifications!")
            print("Database is now ready for manual report input.")
            
        except Exception as e:
            print(f"Error deleting reports: {e}")
            db.session.rollback()

if __name__ == "__main__":
    # Ask for confirmation before proceeding
    response = input("Are you sure you want to delete ALL reports? This cannot be undone. (yes/no): ")
    
    if response.lower() == 'yes':
        delete_all_reports()
    else:
        print("Operation cancelled. No reports were deleted.")
