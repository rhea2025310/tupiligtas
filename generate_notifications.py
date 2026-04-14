#!/usr/bin/env python3
"""
Generate notifications for existing reports to test the notification system
"""

import sys
import os
import random
from datetime import datetime, timedelta

# Add the app directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

from app import create_app, db
from app.models.report import Report
from app.models.notification import Notification

def generate_notifications_for_reports():
    """Generate notifications for existing reports"""
    
    app = create_app()
    
    with app.app_context():
        print("Generating notifications for existing reports...")
        
        # Get all reports
        reports = Report.query.all()
        print(f"Found {len(reports)} reports")
        
        notifications_created = 0
        
        for report in reports:
            # Create new report notification (if not already exists)
            existing_notif = Notification.query.filter_by(
                report_id=report.id,
                notification_type='new_report'
            ).first()
            
            if not existing_notif:
                notification = Notification(
                    user_type='admin',
                    user_email=None,
                    report_id=report.id,
                    title=f'New Report: {report.tracking_id}',
                    message=f'New {report.category} report submitted from {report.barangay}',
                    notification_type='new_report',
                    is_read=random.choice([True, False])  # Mix of read/unread
                )
                db.session.add(notification)
                notifications_created += 1
            
            # Create status update notification for some reports
            if report.status != 'Pending' and random.random() > 0.5:
                existing_status_notif = Notification.query.filter_by(
                    report_id=report.id,
                    notification_type='status_update'
                ).first()
                
                if not existing_status_notif:
                    notification = Notification(
                        user_type='citizen',
                        user_email=report.citizen_email,
                        report_id=report.id,
                        title=f'Status Update: {report.tracking_id}',
                        message=f'Your report status changed to {report.status}',
                        notification_type='status_update',
                        is_read=random.choice([True, False])
                    )
                    db.session.add(notification)
                    notifications_created += 1
            
            # Create escalation notification for overdue reports
            if report.is_overdue():
                existing_escalation_notif = Notification.query.filter_by(
                    report_id=report.id,
                    notification_type='escalation'
                ).first()
                
                if not existing_escalation_notif:
                    notification = Notification(
                        user_type='admin',
                        user_email=None,
                        report_id=report.id,
                        title=f'ESCALATED: {report.tracking_id}',
                        message=f'Report {report.tracking_id} has been escalated due to overdue resolution',
                        notification_type='escalation',
                        is_read=False  # Escalations should be unread
                    )
                    db.session.add(notification)
                    notifications_created += 1
            
            # Create feedback notification for resolved reports with feedback
            if report.status == 'Resolved' and report.satisfaction_rating:
                existing_feedback_notif = Notification.query.filter_by(
                    report_id=report.id,
                    notification_type='feedback'
                ).first()
                
                if not existing_feedback_notif:
                    rating_text = f'{report.satisfaction_rating}-star'
                    comment_preview = report.satisfaction_comment[:50] + '...' if report.satisfaction_comment and len(report.satisfaction_comment) > 50 else (report.satisfaction_comment or '')
                    
                    notification = Notification(
                        user_type='admin',
                        user_email=None,
                        report_id=report.id,
                        title=f'Feedback Submitted: {report.tracking_id}',
                        message=f'Citizen submitted {rating_text} feedback' + (f': "{comment_preview}"' if comment_preview else ''),
                        notification_type='feedback',
                        is_read=False  # New feedback should be unread
                    )
                    db.session.add(notification)
                    notifications_created += 1
        
        # Commit to database
        try:
            db.session.commit()
            print(f"Successfully generated {notifications_created} notifications!")
            
            # Print notification statistics
            total_notifications = Notification.query.count()
            admin_notifications = Notification.query.filter_by(user_type='admin').count()
            citizen_notifications = Notification.query.filter_by(user_type='citizen').count()
            unread_notifications = Notification.query.filter_by(is_read=False).count()
            
            print(f"\n=== Notification Statistics ===")
            print(f"Total Notifications: {total_notifications}")
            print(f"Admin Notifications: {admin_notifications}")
            print(f"Citizen Notifications: {citizen_notifications}")
            print(f"Unread Notifications: {unread_notifications}")
            
            # By type
            print(f"\n--- By Type ---")
            types = ['new_report', 'status_update', 'escalation', 'feedback']
            for notif_type in types:
                count = Notification.query.filter_by(notification_type=notif_type).count()
                print(f"{notif_type}: {count}")
                
        except Exception as e:
            print(f"Error generating notifications: {e}")
            db.session.rollback()

if __name__ == "__main__":
    generate_notifications_for_reports()
