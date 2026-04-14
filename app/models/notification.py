from datetime import datetime

from ..extensions import db

class Notification(db.Model):
    __tablename__ = "notifications"

    id = db.Column(db.Integer, primary_key=True)
    user_type = db.Column(db.Enum('admin', 'citizen'), nullable=False)  # Who should receive this
    user_email = db.Column(db.String(120), nullable=True)  # Specific citizen email (null for all admins)
    report_id = db.Column(db.Integer, db.ForeignKey('reports.id'), nullable=True)
    title = db.Column(db.String(200), nullable=False)
    message = db.Column(db.Text, nullable=False)
    notification_type = db.Column(db.Enum('new_report', 'status_update', 'new_message', 'escalation', 'feedback'), nullable=False)
    is_read = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    report = db.relationship('Report', backref='notifications')
    
    def __repr__(self) -> str:
        return f"<Notification {self.title}>"

    @staticmethod
    def create_new_report_notification(report_id):
        """Create notification for admins when new report is submitted"""
        from ..models.report import Report
        report = Report.query.get(report_id)
        if report:
            notification = Notification(
                user_type='admin',
                user_email=None,  # All admins
                report_id=report_id,
                title=f'New Report: {report.tracking_id}',
                message=f'New {report.category} report submitted from {report.barangay}',
                notification_type='new_report'
            )
            db.session.add(notification)
            db.session.commit()
            return notification
        return None

    @staticmethod
    def create_message_notification(report_id, sender_name, sender_type, message_text=None):
        """Create notification for message"""
        from ..models.report import Report
        report = Report.query.get(report_id)
        if report:
            # Notify admin of citizen message
            if sender_type == 'citizen':
                # Get message preview (first 50 characters)
                message_preview = message_text[:50] + '...' if message_text and len(message_text) > 50 else (message_text or 'No message')
                
                notification = Notification(
                    user_type='admin',
                    user_email=None,
                    report_id=report_id,
                    title=f'New Message: {report.tracking_id}',
                    message=f'{sender_name}: "{message_preview}"',
                    notification_type='new_message'
                )
            # Notify citizen of admin message
            else:
                notification = Notification(
                    user_type='citizen',
                    user_email=report.citizen_email,
                    report_id=report_id,
                    title=f'Admin Response: {report.tracking_id}',
                    message=f'Admin has responded to your report {report.tracking_id}',
                    notification_type='new_message'
                )
            db.session.add(notification)
            db.session.commit()
            return notification
        return None

    @staticmethod
    def create_status_notification(report_id, old_status, new_status):
        """Create notification for status update"""
        from ..models.report import Report
        report = Report.query.get(report_id)
        if report:
            notification = Notification(
                user_type='citizen',
                user_email=report.citizen_email,
                report_id=report_id,
                title=f'Status Update: {report.tracking_id}',
                message=f'Your report status changed from {old_status} to {new_status}',
                notification_type='status_update'
            )
            db.session.add(notification)
            db.session.commit()
            return notification
        return None

    @staticmethod
    def create_escalation_notification(report_id):
        """Create notification for escalation"""
        from ..models.report import Report
        report = Report.query.get(report_id)
        if report:
            # Notify admin
            admin_notification = Notification(
                user_type='admin',
                user_email=None,
                report_id=report_id,
                title=f'ESCALATED: {report.tracking_id}',
                message=f'Report {report.tracking_id} has been escalated due to overdue resolution',
                notification_type='escalation'
            )
            db.session.add(admin_notification)
            
            # Notify citizen
            citizen_notification = Notification(
                user_type='citizen',
                user_email=report.citizen_email,
                report_id=report_id,
                title=f'Report Escalated: {report.tracking_id}',
                message=f'Your report {report.tracking_id} has been escalated for immediate attention',
                notification_type='escalation'
            )
            db.session.add(citizen_notification)
            db.session.commit()
            return admin_notification, citizen_notification
        return None, None

    @staticmethod
    def get_unread_count(user_type, user_email=None):
        """Get count of unread notifications for user"""
        query = Notification.query.filter_by(is_read=False, user_type=user_type)
        if user_email:
            query = query.filter_by(user_email=user_email)
        return query.count()

    @staticmethod
    def create_feedback_notification(report_id, rating, comment):
        """Create notification for admins when citizen submits feedback"""
        from ..models.report import Report
        report = Report.query.get(report_id)
        if report:
            notification = Notification(
                user_type='admin',
                user_email=None,  # All admins
                report_id=report_id,
                title=f'Feedback Submitted: {report.tracking_id}',
                message=f'Citizen submitted {rating}-star feedback' + (f': "{comment}"' if comment else ''),
                notification_type='feedback'
            )
            db.session.add(notification)
            db.session.commit()
            return notification
        return None

    @staticmethod
    def get_recent_notifications(user_type, user_email=None, limit=10):
        """Get recent notifications for user"""
        query = Notification.query.filter_by(user_type=user_type)
        if user_email:
            query = query.filter_by(user_email=user_email)
        return query.order_by(Notification.created_at.desc()).limit(limit).all()
