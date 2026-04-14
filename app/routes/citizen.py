from flask import Blueprint, render_template, request, jsonify, redirect, url_for, flash, current_app, send_from_directory
from werkzeug.utils import secure_filename
import os
from datetime import datetime, timedelta

from ..extensions import db
from ..models.report import Report, STATUSES
from ..models.message import Message
from ..models.notification import Notification
from ..ai.classifier import classify_incident, determine_priority, get_resolution_timeframe

bp = Blueprint('citizen', __name__)

@bp.route('/uploads/<filename>')
def serve_upload(filename):
    """Serve uploaded files"""
    upload_folder = current_app.config['UPLOAD_FOLDER']
    return send_from_directory(upload_folder, filename)

@bp.route('/feedback/<tracking_id>', methods=['POST'])
def submit_feedback(tracking_id):
    """Handle feedback submission for resolved reports"""
    try:
        # Get report
        report = Report.query.filter_by(tracking_id=tracking_id).first()
        if not report:
            return jsonify({'success': False, 'error': 'Report not found'}), 404
        
        # Check if report can receive feedback
        if not report.can_receive_feedback():
            return jsonify({'success': False, 'error': 'Report cannot receive feedback'}), 400
        
        # Get form data
        rating = int(request.form.get('rating', 0))
        comment = request.form.get('comment', '').strip()
        
        # Validate rating
        if not 1 <= rating <= 5:
            return jsonify({'success': False, 'error': 'Invalid rating'}), 400
        
        # Submit feedback
        report.submit_feedback(rating, comment if comment else None)
        db.session.commit()
        
        # Create notification for admins
        from ..models.notification import Notification
        Notification.create_feedback_notification(report.id, rating, comment if comment else None)
        
        return jsonify({
            'success': True,
            'message': 'Feedback submitted successfully',
            'rating': rating
        })
        
    except ValueError as e:
        return jsonify({'success': False, 'error': str(e)}), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': 'Failed to submit feedback'}), 500

@bp.route('/')
def index():
    """Landing page with interactive map"""
    return render_template('citizen/index.html')

@bp.route('/report', methods=['POST'])
def submit_report():
    """Handle report submission"""
    try:
        # Get form data
        description = request.form.get('description', '').strip()
        latitude = float(request.form.get('latitude'))
        longitude = float(request.form.get('longitude'))
        barangay = request.form.get('barangay', '').strip()
        street = request.form.get('street', '').strip()
        citizen_name = request.form.get('citizen_name', '').strip()
        citizen_email = request.form.get('citizen_email', '').strip()
        
        # Validate required fields
        if not description or not latitude or not longitude or not citizen_email:
            return jsonify({'error': 'Missing required fields'}), 400
        
        # AI Feature 2: Gather context for task assignment and priority recommendation
        
        # 1. Determine department workloads
        active_reports = Report.query.filter(Report.status != 'Resolved').all()
        department_workloads = {}
        for r in active_reports:
            if r.department:
                department_workloads[r.department] = department_workloads.get(r.department, 0) + 1
            
        # 2. Determine locational risk score
        location_risk_score = 0.0
        if barangay:
            thirty_days_ago = datetime.utcnow() - timedelta(days=30)
            recent_barangay_reports = Report.query.filter(
                Report.barangay == barangay,
                Report.created_at >= thirty_days_ago,
                Report.priority.in_(['High', 'Urgent'])
            ).count()
            # If 5 or more severe reports in 30 days, max out the risk score (1.0)
            location_risk_score = min(1.0, recent_barangay_reports / 5.0)

        # AI Classification (Context-Aware)
        category, department, confidence = classify_incident(description, department_workloads)
        priority = determine_priority(description, category, location_risk_score)
        
        # Calculate expected resolution time
        expected_hours = get_resolution_timeframe(category, priority)
        expected_resolution = datetime.utcnow() + timedelta(hours=expected_hours)
        
        # Handle image upload
        image_path = None
        if 'image' in request.files:
            file = request.files['image']
            if file and file.filename:
                filename = secure_filename(file.filename)
                # Add timestamp to avoid conflicts
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"{timestamp}_{filename}"
                image_path = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
                file.save(image_path)
                image_path = filename  # Store only filename in DB
        
        # Create report
        report = Report(
            description=description,
            category=category,
            department=department,
            ai_confidence=confidence,
            barangay=barangay,
            street=street,
            latitude=latitude,
            longitude=longitude,
            priority=priority,
            expected_resolution_time=expected_resolution,
            image_path=image_path,
            citizen_name=citizen_name,
            citizen_email=citizen_email
        )
        
        db.session.add(report)
        db.session.commit()
        
        # Create notification for admins
        Notification.create_new_report_notification(report.id)
        
        return jsonify({
            'success': True,
            'tracking_id': report.tracking_id,
            'category': category,
            'department': department,
            'priority': priority,
            'expected_resolution': expected_resolution.strftime("%Y-%m-%d %H:%M")
        })
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Error submitting report: {str(e)}")
        return jsonify({'error': 'Failed to submit report'}), 500

@bp.route('/track/<tracking_id>')
def track_report(tracking_id):
    """Track report by tracking ID"""
    report = Report.query.filter_by(tracking_id=tracking_id).first()
    
    if not report:
        return render_template('citizen/not_found.html', tracking_id=tracking_id)
    
    # Get messages for this report
    messages = Message.query.filter_by(report_id=report.id).order_by(Message.timestamp.asc()).all()
    
    return render_template('citizen/track.html', report=report, messages=messages, datetime=datetime)

@bp.route('/track', methods=['POST'])
def track_lookup():
    """Handle tracking ID lookup"""
    tracking_id = request.form.get('tracking_id', '').strip().upper()
    
    if not tracking_id:
        flash('Please enter a tracking ID', 'error')
        return redirect(url_for('citizen.index'))
    
    return redirect(url_for('citizen.track_report', tracking_id=tracking_id))

@bp.route('/message/<tracking_id>', methods=['POST'])
def send_message(tracking_id):
    """Send message for a report"""
    report = Report.query.filter_by(tracking_id=tracking_id).first()
    
    if not report:
        return jsonify({'error': 'Report not found'}), 404
    
    try:
        message_text = request.form.get('message', '').strip()
        sender_name = request.form.get('sender_name', '').strip()
        sender_email = request.form.get('sender_email', '').strip()
        
        if not message_text or not sender_name:
            return jsonify({'error': 'Message and name are required'}), 400
        
        # Create message
        message = Message(
            report_id=report.id,
            sender_type='citizen',
            sender_name=sender_name,
            sender_email=sender_email,
            message=message_text
        )
        
        db.session.add(message)
        db.session.commit()
        
        # Create notification for admin
        Notification.create_message_notification(report.id, sender_name, 'citizen', message_text)
        
        return jsonify({'success': True, 'timestamp': message.timestamp.strftime("%Y-%m-%d %H:%M")})
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Error sending message: {str(e)}")
        return jsonify({'error': 'Failed to send message'}), 500

@bp.route('/api/notifications')
def get_notifications():
    """API endpoint to get notifications for citizen"""
    try:
        citizen_email = request.args.get('email')
        if not citizen_email:
            return jsonify({'error': 'Email required'}), 400
        
        notifications = Notification.get_recent_notifications('citizen', citizen_email)
        unread_count = Notification.get_unread_count('citizen', citizen_email)
        
        notifications_data = []
        for notif in notifications:
            notifications_data.append({
                'id': notif.id,
                'title': notif.title,
                'message': notif.message,
                'type': notif.notification_type,
                'report_id': notif.report_id,
                'tracking_id': notif.report.tracking_id if notif.report else None,
                'is_read': notif.is_read,
                'created_at': notif.created_at.strftime("%Y-%m-%d %H:%M:%S")
            })
        
        return jsonify({
            'notifications': notifications_data,
            'unread_count': unread_count
        })
        
    except Exception as e:
        current_app.logger.error(f"Error fetching notifications: {str(e)}")
        return jsonify({'error': 'Failed to fetch notifications'}), 500

@bp.route('/api/mark-notification-read/<int:notification_id>', methods=['POST'])
def mark_notification_read(notification_id):
    """Mark notification as read"""
    try:
        notification = Notification.query.get_or_404(notification_id)
        notification.is_read = True
        db.session.commit()
        
        return jsonify({'success': True})
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to mark notification as read'}), 500

@bp.route('/api/reports')
def get_reports():
    """API endpoint to get all reports for map display"""
    try:
        status_filter = request.args.get('status', 'all')
        
        query = Report.query
        
        if status_filter != 'all':
            query = query.filter_by(status=status_filter)
        
        reports = query.order_by(Report.created_at.desc()).all()
        
        reports_data = []
        for report in reports:
            reports_data.append({
                'id': report.id,
                'tracking_id': report.tracking_id,
                'category': report.category,
                'department': report.department,
                'barangay': report.barangay,
                'status': report.status,
                'priority': report.priority,
                'latitude': float(report.latitude),
                'longitude': float(report.longitude),
                'description': report.description[:100] + '...' if len(report.description) > 100 else report.description,
                'created_at': report.created_at.strftime("%Y-%m-%d %H:%M"),
                'color': report.get_color(),
                'is_overdue': report.is_overdue()
            })
        
        return jsonify({'reports': reports_data})
        
    except Exception as e:
        current_app.logger.error(f"Error fetching reports: {str(e)}")
        return jsonify({'error': 'Failed to fetch reports'}), 500
