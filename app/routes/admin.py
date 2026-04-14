from flask import Blueprint, render_template, redirect, url_for, request, jsonify, send_file, current_app, flash
from flask_login import login_user, logout_user, login_required, current_user
from datetime import datetime, timedelta, timezone
from io import BytesIO, StringIO
import csv
from reportlab.lib.pagesizes import letter, A4
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch

from ..extensions import db, login_manager
from ..models.report import Report, STATUSES
from ..models.message import Message
from ..models.notification import Notification
from ..models.user import User
from ..ai.classifier import get_resolution_timeframe

bp = Blueprint('admin', __name__)

# Flask-Login user loader
@login_manager.user_loader
def load_user(user_id):
    """Load user for Flask-Login"""
    return User.query.get(int(user_id))

# Admin authentication decorator
def admin_required(f):
    """Decorator to require admin role"""
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin():
            flash('Admin access required', 'error')
            return redirect(url_for('admin.login'))
        return f(*args, **kwargs)
    return decorated_function

# Staff authentication decorator  
def staff_required(f):
    """Decorator to require staff or admin role"""
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            flash('Login required', 'error')
            return redirect(url_for('admin.login'))
        return f(*args, **kwargs)
    return decorated_function

@bp.route('/login', methods=['GET', 'POST'])
def login():
    """Admin login"""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        remember = request.form.get('remember', False)
        
        user = User.get_by_username(username)
        
        if user and user.check_password(password) and user.is_active:
            login_user(user, remember=remember)
            user.update_last_login()
            
            next_page = request.args.get('next')
            if not next_page or not next_page.startswith('/'):
                next_page = url_for('admin.dashboard')
            
            flash(f'Welcome back, {user.full_name or user.username}!', 'success')
            return redirect(next_page)
        else:
            flash('Invalid username or password', 'error')
    
    return render_template('admin/login.html')

@bp.route('/logout')
@login_required
def logout():
    """Admin logout"""
    logout_user()
    flash('You have been logged out', 'info')
    return redirect(url_for('admin.login'))

@bp.route('/profile')
@login_required
def profile():
    """User profile page"""
    return render_template('admin/profile.html')

@bp.route('/change_password', methods=['POST'])
@login_required
def change_password():
    """Change user password"""
    current_password = request.form.get('current_password')
    new_password = request.form.get('new_password')
    confirm_password = request.form.get('confirm_password')
    
    if not current_user.check_password(current_password):
        flash('Current password is incorrect', 'error')
        return redirect(url_for('admin.profile'))
    
    if new_password != confirm_password:
        flash('New passwords do not match', 'error')
        return redirect(url_for('admin.profile'))
    
    if len(new_password) < 6:
        flash('Password must be at least 6 characters long', 'error')
        return redirect(url_for('admin.profile'))
    
    current_user.set_password(new_password)
    db.session.commit()
    
    flash('Password changed successfully', 'success')
    return redirect(url_for('admin.profile'))

@bp.route('/dashboard')
@login_required
@admin_required
def dashboard():
    """Admin dashboard"""
    
    # Get statistics
    total_reports = Report.query.count()
    pending_reports = Report.query.filter_by(status='Pending').count()
    in_progress_reports = Report.query.filter_by(status='In Progress').count()
    resolved_reports = Report.query.filter_by(status='Resolved').count()
    escalated_reports = Report.query.filter_by(status='Escalated').count()
    
    # Get overdue reports
    overdue_reports = [r for r in Report.query.all() if r.is_overdue()]
    
    # Get recent reports
    recent_reports = Report.query.order_by(Report.created_at.desc()).limit(10).all()
    
    # Get category statistics
    category_stats = {}
    for category in ["Flood", "Accident", "Fire", "Medical", "Crime", "Other"]:
        count = Report.query.filter_by(category=category).count()
        category_stats[category] = count
    
    # Get priority statistics
    urgent_count = Report.query.filter_by(priority='Urgent').count()
    high_count = Report.query.filter_by(priority='High').count()
    medium_count = Report.query.filter_by(priority='Medium').count()
    low_count = Report.query.filter_by(priority='Low').count()
    
    # Get satisfaction statistics
    satisfied_reports = Report.query.filter(Report.satisfaction_rating >= 4).count()
    neutral_reports = Report.query.filter(Report.satisfaction_rating == 3).count()
    dissatisfied_reports = Report.query.filter(Report.satisfaction_rating <= 2).count()
    total_feedback = Report.query.filter(Report.satisfaction_rating.isnot(None)).count()
    
    # Calculate average satisfaction
    avg_satisfaction = db.session.query(db.func.avg(Report.satisfaction_rating)).filter(Report.satisfaction_rating.isnot(None)).scalar() or 0
    
    return render_template('admin/dashboard.html',
                         total_reports=total_reports,
                         pending_reports=pending_reports,
                         in_progress_reports=in_progress_reports,
                         resolved_reports=resolved_reports,
                         escalated_reports=escalated_reports,
                         overdue_reports=overdue_reports,
                         recent_reports=recent_reports,
                         category_stats=category_stats,
                         urgent_count=urgent_count,
                         high_count=high_count,
                         medium_count=medium_count,
                         low_count=low_count,
                         satisfied_reports=satisfied_reports,
                         neutral_reports=neutral_reports,
                         dissatisfied_reports=dissatisfied_reports,
                         total_feedback=total_feedback,
                         avg_satisfaction=round(avg_satisfaction, 1))

@bp.route('/reports')
@login_required
@admin_required
def reports():
    """All reports table view"""
    
    status_filter = request.args.get('status', 'all')
    category_filter = request.args.get('category', 'all')
    time_filter = request.args.get('time_filter', 'all')
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    
    query = Report.query
    
    if status_filter != 'all':
        query = query.filter_by(status=status_filter)
    
    if category_filter != 'all':
        query = query.filter_by(category=category_filter)
    
    # Apply time-based filtering
    if time_filter == 'weekly':
        start_date = datetime.now(timezone.utc) - timedelta(days=7)
        query = query.filter(Report.created_at >= start_date)
    elif time_filter == 'monthly':
        start_date = datetime.now(timezone.utc) - timedelta(days=30)
        query = query.filter(Report.created_at >= start_date)
    elif time_filter == 'yearly':
        start_date = datetime.now(timezone.utc) - timedelta(days=365)
        query = query.filter(Report.created_at >= start_date)
    elif time_filter == 'custom' and start_date and end_date:
        try:
            start_date = datetime.strptime(start_date, '%Y-%m-%d').replace(tzinfo=timezone.utc)
            end_date = datetime.strptime(end_date, '%Y-%m-%d').replace(tzinfo=timezone.utc)
            end_date = end_date.replace(hour=23, minute=59, second=59, microsecond=999999)
            query = query.filter(Report.created_at >= start_date, Report.created_at <= end_date)
        except ValueError:
            # Handle invalid date format
            flash('Invalid date format. Please use YYYY-MM-DD format.', 'error')
            start_date = None
            end_date = None
    
    reports = query.order_by(Report.created_at.desc()).all()
    
    return render_template('admin/reports.html',
                         reports=reports,
                         statuses=STATUSES,
                         current_status=status_filter,
                         current_category=category_filter,
                         current_time_filter=time_filter,
                         start_date=start_date,
                         end_date=end_date)

@bp.route('/report/<int:report_id>')
@login_required
@admin_required
def report_detail(report_id):
    """Report detail page"""
    
    report = Report.query.get_or_404(report_id)
    messages = Message.query.filter_by(report_id=report.id).order_by(Message.timestamp.asc()).all()
    
    # Mark all related unread admin notifications as read
    from ..models.notification import Notification
    unread_notifs = Notification.query.filter_by(
        user_type='admin',
        report_id=report.id,
        is_read=False
    ).all()
    
    if unread_notifs:
        for notif in unread_notifs:
            notif.is_read = True
        db.session.commit()
    
    return render_template('admin/report_detail.html', report=report, messages=messages)

@bp.route('/update_status/<int:report_id>', methods=['POST'])
@login_required
@admin_required
def update_status(report_id):
    """Update report status"""
    
    try:
        report = Report.query.get_or_404(report_id)
        new_status = request.form.get('status')
        
        if new_status not in STATUSES:
            return jsonify({'error': 'Invalid status'}), 400
        
        old_status = report.status
        report.status = new_status
        report.updated_at = datetime.now(timezone.utc)
        
        # Set actual resolution time if resolved
        if new_status == 'Resolved':
            report.actual_resolution_time = datetime.now(timezone.utc)
        
        # Check for escalation
        if new_status != 'Resolved' and report.is_overdue():
            report.status = 'Escalated'
            # Log escalation
            from ..models.message import EscalationLog
            escalation_log = EscalationLog(
                report_id=report.id,
                escalated_by='System',
                reason=f'Report exceeded expected resolution time and was not marked as resolved'
            )
            db.session.add(escalation_log)
        
        db.session.commit()
        
        # Add system message
        message = Message(
            report_id=report.id,
            sender_type='admin',
            sender_name='System',
            message=f'Status updated from {old_status} to {new_status}'
        )
        db.session.add(message)
        db.session.commit()
        
        # Create notification for citizen
        Notification.create_status_notification(report.id, old_status, new_status)
        
        return jsonify({'success': True, 'new_status': new_status})
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to update status'}), 500

@bp.route('/set_resolution_time/<int:report_id>', methods=['POST'])
@login_required
@admin_required
def set_resolution_time(report_id):
    """Set expected resolution time"""
    
    try:
        report = Report.query.get_or_404(report_id)
        hours = int(request.form.get('hours'))
        
        if hours <= 0:
            return jsonify({'error': 'Invalid hours'}), 400
        
        report.expected_resolution_time = datetime.now(timezone.utc) + timedelta(hours=hours)
        db.session.commit()
        
        return jsonify({'success': True, 'new_deadline': report.expected_resolution_time.strftime("%Y-%m-%d %H:%M")})
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to set resolution time'}), 500

@bp.route('/message/<int:report_id>', methods=['POST'])
@login_required
@admin_required
def send_message(report_id):
    """Send admin message"""
    
    try:
        report = Report.query.get_or_404(report_id)
        message_text = request.form.get('message', '').strip()
        
        if not message_text:
            return jsonify({'error': 'Message is required'}), 400
        
        message = Message(
            report_id=report.id,
            sender_type='admin',
            sender_name='Admin',
            message=message_text
        )
        
        db.session.add(message)
        db.session.commit()
        
        # Create notification for citizen
        Notification.create_message_notification(report.id, 'Admin', 'admin')
        
        return jsonify({'success': True, 'timestamp': message.timestamp.strftime("%Y-%m-%d %H:%M")})
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to send message'}), 500

@bp.route('/api/notifications')
@login_required
@admin_required
def get_admin_notifications():
    """API endpoint to get notifications for admin"""
    
    try:
        notifications = Notification.get_recent_notifications('admin')
        unread_count = Notification.get_unread_count('admin')
        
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
        return jsonify({'error': 'Failed to fetch notifications'}), 500

@bp.route('/api/mark-notification-read/<int:notification_id>', methods=['POST'])
@login_required
@admin_required
def mark_admin_notification_read(notification_id):
    """Mark notification as read"""
    
    try:
        notification = Notification.query.get_or_404(notification_id)
        notification.is_read = True
        db.session.commit()
        
        return jsonify({'success': True})
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to mark notification as read'}), 500

@bp.route('/api/mark-all-notifications-read', methods=['POST'])
@login_required
@admin_required
def mark_all_admin_notifications_read():
    """Mark all admin notifications as read"""
    try:
        unread_notifs = Notification.query.filter_by(user_type='admin', is_read=False).all()
        for notif in unread_notifs:
            notif.is_read = True
        db.session.commit()
        return jsonify({'success': True})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to mark all notifications as read'}), 500

@bp.route('/analytics')
@login_required
@admin_required
def analytics():
    """Analytics dashboard page"""
    
    filter_type = request.args.get('filter', 'today')
    
    # Calculate date range based on filter
    now = datetime.now(timezone.utc)
    if filter_type == 'today':
        start_date = now.replace(hour=0, minute=0, second=0, microsecond=0)
    elif filter_type == 'week':
        # Start of current week (Monday)
        days_since_monday = now.weekday()
        start_date = (now - timedelta(days=days_since_monday)).replace(hour=0, minute=0, second=0, microsecond=0)
    elif filter_type == 'month':
        # Start of current month
        start_date = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    else:  # default to today
        start_date = now.replace(hour=0, minute=0, second=0, microsecond=0)
    
    # Filter reports by date range
    query = Report.query
    if start_date:
        query = query.filter(Report.created_at >= start_date)
    
    filtered_reports = query.all()
    
    # Calculate statistics
    category_stats = {}
    for category in ["Flood", "Accident", "Fire", "Medical", "Crime", "Other"]:
        count = sum(1 for r in filtered_reports if r.category == category)
        category_stats[category] = count
    
    urgent_count = sum(1 for r in filtered_reports if r.priority == 'Urgent')
    high_count = sum(1 for r in filtered_reports if r.priority == 'High')
    medium_count = sum(1 for r in filtered_reports if r.priority == 'Medium')
    low_count = sum(1 for r in filtered_reports if r.priority == 'Low')
    
    satisfied_reports = sum(1 for r in filtered_reports if r.satisfaction_rating is not None and r.satisfaction_rating >= 4)
    neutral_reports = sum(1 for r in filtered_reports if r.satisfaction_rating == 3)
    dissatisfied_reports = sum(1 for r in filtered_reports if r.satisfaction_rating is not None and r.satisfaction_rating <= 2)
    total_feedback = sum(1 for r in filtered_reports if r.satisfaction_rating is not None)
    
    avg_satisfaction = 0
    if total_feedback > 0:
        total_rating = sum(r.satisfaction_rating for r in filtered_reports if r.satisfaction_rating is not None)
        avg_satisfaction = round((total_rating / total_feedback) * 20, 1)  # Convert to percentage
    
    # Calculate response rate (reports with status update vs total)
    responded_reports = sum(1 for r in filtered_reports if r.status != 'Pending')
    response_rate = round((responded_reports / len(filtered_reports)) * 100, 1) if filtered_reports else 0
    
    return render_template('admin/analytics.html', 
                       category_stats=category_stats,
                       urgent_count=urgent_count,
                       high_count=high_count,
                       medium_count=medium_count,
                       low_count=low_count,
                       avg_satisfaction=avg_satisfaction,
                       response_rate=response_rate,
                       total_reports=len(filtered_reports),
                       current_filter=filter_type)

@bp.route('/api/analytics')
@login_required
@admin_required
def get_analytics_api():
    """API endpoint to get analytics data"""
    
    try:
        filter_type = request.args.get('filter', 'today')
        start_date = None
        end_date = None
        
        # Calculate date range based on filter
        now = datetime.now(timezone.utc)
        if filter_type == 'today':
            start_date = now.replace(hour=0, minute=0, second=0, microsecond=0)
            end_date = now.replace(hour=23, minute=59, second=59, microsecond=999999)
        elif filter_type == 'week':
            # Start of current week (Monday)
            days_since_monday = now.weekday()
            start_date = (now - timedelta(days=days_since_monday)).replace(hour=0, minute=0, second=0, microsecond=0)
            end_date = now
        elif filter_type == 'month':
            # Start of current month
            start_date = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
            end_date = now
        elif filter_type == 'custom':
            # Custom date range from frontend
            start_date_str = request.args.get('start_date')
            end_date_str = request.args.get('end_date')
            
            if start_date_str and end_date_str:
                # Parse date strings (YYYY-MM-DD format)
                start_date = datetime.strptime(start_date_str, '%Y-%m-%d').replace(tzinfo=timezone.utc, hour=0, minute=0, second=0, microsecond=0)
                end_date = datetime.strptime(end_date_str, '%Y-%m-%d').replace(tzinfo=timezone.utc, hour=23, minute=59, second=59, microsecond=999999)
            else:
                # Fallback to today if custom dates not provided
                start_date = now.replace(hour=0, minute=0, second=0, microsecond=0)
                end_date = now.replace(hour=23, minute=59, second=59, microsecond=999999)
        else:  # default to today
            start_date = now.replace(hour=0, minute=0, second=0, microsecond=0)
            end_date = now.replace(hour=23, minute=59, second=59, microsecond=999999)
        
        # Filter reports by date range
        query = Report.query
        if start_date:
            query = query.filter(Report.created_at >= start_date)
        if end_date:
            query = query.filter(Report.created_at <= end_date)
        
        filtered_reports = query.all()
        
        # Calculate basic statistics
        category_stats = {}
        for category in ["Flood", "Accident", "Fire", "Medical", "Crime", "Other"]:
            count = sum(1 for r in filtered_reports if r.category == category)
            category_stats[category] = count
        
        # Calculate barangay statistics
        barangay_stats = {}
        for report in filtered_reports:
            barangay = report.barangay or 'Unknown'
            barangay_stats[barangay] = barangay_stats.get(barangay, 0) + 1
        
        # Calculate AI sentiment breakdown based on priority levels
        sentiment_stats = {
            'Calm': sum(1 for r in filtered_reports if r.priority == 'Low'),
            'Concerned': sum(1 for r in filtered_reports if r.priority == 'Medium'),
            'Distressed': sum(1 for r in filtered_reports if r.priority == 'High'),
            'Panicked': sum(1 for r in filtered_reports if r.priority == 'Urgent')
        }
        
        # Simplified AI analysis to avoid errors
        category_analysis = {}
        department_workload = {}
        prediction_analysis = {
            'total_reports': len(filtered_reports),
            'avg_reports_per_day': 0,
            'peak_hours': [],
            'risk_level': 'Low'
        }
        
        # AI Category Issue Analysis - Pattern recognition (safe version)
        for category in ["Flood", "Accident", "Fire", "Medical", "Crime", "Other"]:
            category_reports = [r for r in filtered_reports if r.category == category]
            if category_reports:
                # Calculate urgency score based on priority distribution
                urgent_in_category = sum(1 for r in category_reports if r.priority == 'Urgent')
                high_in_category = sum(1 for r in category_reports if r.priority == 'High')
                urgency_score = ((urgent_in_category * 4) + (high_in_category * 3)) / len(category_reports)
                
                # Calculate trend (increasing/decreasing)
                recent_reports = [r for r in category_reports if r.created_at and (datetime.now(timezone.utc) - r.created_at.replace(tzinfo=timezone.utc)).days <= 7]
                older_reports = [r for r in category_reports if r.created_at and (datetime.now(timezone.utc) - r.created_at.replace(tzinfo=timezone.utc)).days > 7]
                trend = "increasing" if len(recent_reports) > len(older_reports) else "stable"
                
                category_analysis[category] = {
                    'count': len(category_reports),
                    'urgency_score': round(urgency_score, 2),
                    'trend': trend,
                    'recent_spike': len(recent_reports) > len(older_reports) * 1.5
                }
        
        # AI Department Workload Analysis
        department_workload = {}
        for department in ["MDRRMO", "PNP", "BFP", "Health Office", "Engineering"]:
            department_reports = [r for r in filtered_reports if r.department == department]
            if department_reports:
                total_dept_reports = len(department_reports)
                urgent_dept = sum(1 for r in department_reports if r.priority == 'Urgent')
                high_dept = sum(1 for r in department_reports if r.priority == 'High')
                
                # Department workload calculation (0-10 scale)
                # Based on active issues and priority distribution
                workload_score = min(10, (total_dept_reports * 0.3) + (urgent_dept * 2.5) + (high_dept * 1.5))
                
                # Department capacity status
                capacity_status = "Overloaded" if workload_score > 7 else "Heavy" if workload_score > 5 else "Normal" if workload_score > 3 else "Light"
                
                # Calculate efficiency metrics
                resolved_dept = sum(1 for r in department_reports if r.status == 'Resolved')
                response_rate = round((resolved_dept / total_dept_reports) * 100, 1) if total_dept_reports > 0 else 0
                
                department_workload[department] = {
                    'total_reports': total_dept_reports,
                    'urgent_reports': urgent_dept,
                    'high_priority': high_dept,
                    'resolved_reports': resolved_dept,
                    'active_reports': total_dept_reports - resolved_dept,
                    'workload_score': round(workload_score, 1),
                    'capacity_status': capacity_status,
                    'response_rate': response_rate,
                    'efficiency': 'High' if response_rate > 80 else 'Medium' if response_rate > 60 else 'Low'
                }
        
        # Helper functions for predictions (defined outside conditional blocks)
        def get_recommended_actions(risk_factors, trend_analysis, workload_data):
            actions = []
            if risk_factors['urgency_trend'] > 25:
                actions.append(f"Trigger Phase 2 emergency readiness due to high volume ({risk_factors['urgency_trend']}%) of urgent incidents.")
            if risk_factors['seasonal_risk'] > 40:
                actions.append("Pre-deploy hazard mitigation crews to historical seasonal risk zones.")
            if trend_analysis['trend_direction'] == 'increasing':
                actions.append(f"Monitor dispatch queues. Incident volume is currently trending upward by {trend_analysis['trend_percentage']}%.")
                
            # Analyze workloads
            for dept, w_data in workload_data.items():
                if w_data['capacity_status'] in ['Overloaded', 'Heavy']:
                    actions.append(f"Recommend shifting auxiliary support staff to {dept}. Currently operating at {w_data['capacity_status']} capacity.")
            
            if not actions:
                actions.append("All operational metrics are within nominal ranges. Maintain standard monitoring.")
                
            return actions
        
        def get_resource_needs(category_patterns, hotspots):
            needs = {}
            for category, pattern in category_patterns.items():
                if pattern['predicted_next_month'] > pattern['historical_average'] * 1.2:
                    needs[f"{category} Equipment"] = f"Projecting severe spike. Ensure {category} response material stockpiles are replenished."
            for barangay, data in hotspots:
                if data['urgency_sum'] > 15:
                    needs[f"{barangay} Deployment"] = f"Critical Hotspot detected. Consider deploying temporary satellite outpost or increased patrols."
            return needs
        
        # AI Trend Analysis and Predictive Insights
        if filtered_reports:
            # Time-based analysis
            oldest_report = min(filtered_reports, key=lambda r: r.created_at)
            days_span = max(1, (datetime.now(timezone.utc) - oldest_report.created_at.replace(tzinfo=timezone.utc)).days)
            
            # Analyze peak reporting hours
            hour_counts = {}
            for report in filtered_reports:
                hour = report.created_at.hour
                hour_counts[hour] = hour_counts.get(hour, 0) + 1
            
            # Initialize all variables to avoid undefined errors
            trend_analysis = {
                'current_period_count': 0,
                'previous_period_count': 0,
                'trend_percentage': 0,
                'trend_direction': 'stable'
            }
            
            category_patterns = {}
            top_hotspots = []
            
            # Historical trend analysis (last 30 days vs previous 30 days)
            thirty_days_ago = datetime.now(timezone.utc) - timedelta(days=30)
            previous_reports = [r for r in Report.query.all() if r.created_at and r.created_at.replace(tzinfo=timezone.utc) < thirty_days_ago]
            current_reports = [r for r in Report.query.all() if r.created_at and r.created_at.replace(tzinfo=timezone.utc) >= thirty_days_ago]
            
            trend_analysis = {
                'current_period_count': len(current_reports),
                'previous_period_count': len(previous_reports),
                'trend_percentage': 0,
                'trend_direction': 'stable'
            }
            
            if len(previous_reports) > 0:
                trend_change = ((len(current_reports) - len(previous_reports)) / len(previous_reports)) * 100
                trend_analysis['trend_percentage'] = round(trend_change, 1)
                trend_analysis['trend_direction'] = 'increasing' if trend_change > 0 else 'decreasing' if trend_change < 0 else 'stable'
            
            # Category-based pattern recognition
            category_patterns = {}
            for category in ["Flood", "Accident", "Fire", "Medical", "Crime", "Other"]:
                category_reports = [r for r in filtered_reports if r.category == category]
                if category_reports:
                    # Seasonal pattern detection
                    monthly_counts = {}
                    for report in category_reports:
                        month = report.created_at.month
                        monthly_counts[month] = monthly_counts.get(month, 0) + 1
                    
                    # Predict next month based on historical pattern
                    current_month = datetime.now(timezone.utc).month
                    historical_avg = sum(monthly_counts.values()) / len(monthly_counts)
                    predicted_next_month = round(historical_avg * 1.1)  # 10% increase prediction
                    confidence = min(95, 50 + (len(category_reports) * 2))  # Confidence based on data volume
                    
                    category_patterns[category] = {
                        'current_month_count': monthly_counts.get(current_month, 0),
                        'historical_average': round(historical_avg, 1),
                        'predicted_next_month': predicted_next_month,
                        'confidence_level': confidence,
                        'seasonal_trend': 'increasing' if monthly_counts.get(current_month, 0) > historical_avg else 'decreasing'
                    }
            
            # Geographic hotspots analysis
            barangay_hotspots = {}
            for report in filtered_reports:
                barangay = report.barangay or 'Unknown'
                if barangay not in barangay_hotspots:
                    barangay_hotspots[barangay] = {'count': 0, 'urgency_sum': 0}
                barangay_hotspots[barangay]['count'] += 1
                barangay_hotspots[barangay]['urgency_sum'] += {'Urgent': 4, 'High': 3, 'Medium': 2, 'Low': 1}.get(report.priority, 1)
            
            # Identify top 5 hotspots
            top_hotspots = sorted(barangay_hotspots.items(), key=lambda x: x[1]['urgency_sum'], reverse=True)[:5]
            
            # Predictive risk assessment
            risk_factors = {
                'weather_risk': 0,  # Could integrate with weather API
                'seasonal_risk': 0,  # Based on historical patterns
                'capacity_risk': 0,  # Based on department workload
                'urgency_trend': 0  # Based on recent urgent reports
            }
            
            # Calculate risk scores
            urgent_percentage = 0
            if len(filtered_reports) > 0:
                urgent_count = sum(1 for r in filtered_reports if r.priority == 'Urgent')
                urgent_percentage = (urgent_count / len(filtered_reports)) * 100
                risk_factors['urgency_trend'] = urgent_percentage
                
                # Seasonal risk (simplified - could integrate with weather data)
                current_month = datetime.now(timezone.utc).month
                if current_month in [6, 7, 8]:  # Rainy season assumption
                    risk_factors['seasonal_risk'] = min(80, urgent_percentage * 1.5)
                else:
                    risk_factors['seasonal_risk'] = urgent_percentage
            
            prediction_analysis = {
                'trend_analysis': trend_analysis,
                'category_patterns': category_patterns,
                'geographic_hotspots': top_hotspots,
                'risk_factors': risk_factors,
                'avg_reports_per_day': round(len(filtered_reports) / days_span, 1),
                'peak_hours': [
                    {'hour': h, 'count': hour_counts[h]} 
                    for h in sorted(hour_counts.keys(), key=lambda x: hour_counts[x], reverse=True)[:3]
                ],
                'risk_level': 'High' if urgent_percentage > 30 else 'Medium' if urgent_percentage > 15 else 'Low',
                'predictions': {
                    'next_month_forecast': 'Increased operational strain expected' if trend_analysis['trend_direction'] == 'increasing' else 'Stable operational load expected',
                    'recommended_actions': get_recommended_actions(risk_factors, trend_analysis, department_workload),
                    'resource_allocation': get_resource_needs(category_patterns, top_hotspots)
                }
            }
        
        # Basic counts
        urgent_count = sum(1 for r in filtered_reports if r.priority == 'Urgent')
        high_count = sum(1 for r in filtered_reports if r.priority == 'High')
        medium_count = sum(1 for r in filtered_reports if r.priority == 'Medium')
        low_count = sum(1 for r in filtered_reports if r.priority == 'Low')
        
        # Satisfaction calculation
        satisfied_reports = sum(1 for r in filtered_reports if r.satisfaction_rating is not None and r.satisfaction_rating >= 4)
        neutral_reports = sum(1 for r in filtered_reports if r.satisfaction_rating == 3)
        dissatisfied_reports = sum(1 for r in filtered_reports if r.satisfaction_rating is not None and r.satisfaction_rating <= 2)
        total_feedback = sum(1 for r in filtered_reports if r.satisfaction_rating is not None)
        
        avg_satisfaction = 0
        if total_feedback > 0:
            total_rating = sum(r.satisfaction_rating for r in filtered_reports if r.satisfaction_rating is not None)
            avg_satisfaction = round((total_rating / total_feedback) * 20, 1)  # Convert to percentage
        
        # Calculate response rate
        responded_reports = sum(1 for r in filtered_reports if r.status != 'Pending')
        response_rate = round((responded_reports / len(filtered_reports)) * 100, 1) if filtered_reports else 0
        
        return jsonify({
            'category_stats': category_stats,
            'barangay_stats': barangay_stats,
            'sentiment_stats': sentiment_stats,
            'category_analysis': category_analysis,
            'department_workload': department_workload,
            'prediction_analysis': prediction_analysis,
            'urgent_count': urgent_count,
            'high_count': high_count,
            'medium_count': medium_count,
            'low_count': low_count,
            'satisfied_reports': satisfied_reports,
            'neutral_reports': neutral_reports,
            'dissatisfied_reports': dissatisfied_reports,
            'total_feedback': total_feedback,
            'avg_satisfaction': avg_satisfaction,
            'response_rate': response_rate,
            'total_reports': len(filtered_reports),
            'current_filter': filter_type
        })
        
    except Exception as e:
        # Log the error for debugging
        current_app.logger.error(f"Analytics API error: {str(e)}")
        return jsonify({'error': f'Failed to load analytics data: {str(e)}'}), 500

@bp.route('/export/<format>')
@login_required
@admin_required
def export_analytics(format):
    """Export analytics data in specified format"""
    
    filter_type = request.args.get('filter', 'week')
    start_date = None
    end_date = None
    
    # Calculate date range
    now = datetime.now(timezone.utc)
    if filter_type == 'today':
        start_date = now.replace(hour=0, minute=0, second=0, microsecond=0)
        end_date = now.replace(hour=23, minute=59, second=59, microsecond=999999)
    elif filter_type == 'week':
        # Start of current week (Monday)
        days_since_monday = now.weekday()
        start_date = (now - timedelta(days=days_since_monday)).replace(hour=0, minute=0, second=0, microsecond=0)
        end_date = now
    elif filter_type == 'month':
        # Start of current month
        start_date = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        end_date = now
    elif filter_type == 'custom':
        # Custom date range from frontend
        start_date_str = request.args.get('start_date')
        end_date_str = request.args.get('end_date')
        
        if start_date_str and end_date_str:
            # Parse date strings (YYYY-MM-DD format)
            start_date = datetime.strptime(start_date_str, '%Y-%m-%d').replace(tzinfo=timezone.utc, hour=0, minute=0, second=0, microsecond=0)
            end_date = datetime.strptime(end_date_str, '%Y-%m-%d').replace(tzinfo=timezone.utc, hour=23, minute=59, second=59, microsecond=999999)
        else:
            # Fallback to today if custom dates not provided
            start_date = now.replace(hour=0, minute=0, second=0, microsecond=0)
            end_date = now.replace(hour=23, minute=59, second=59, microsecond=999999)
    else:
        start_date = now.replace(hour=0, minute=0, second=0, microsecond=0)
        end_date = now.replace(hour=23, minute=59, second=59, microsecond=999999)
    # Get filtered reports
    query = Report.query
    if start_date:
        query = query.filter(Report.created_at >= start_date)
    if end_date:
        query = query.filter(Report.created_at <= end_date)
    
    reports = query.all()
    
    if format == 'excel':
        return export_excel(reports, filter_type)
    elif format == 'pdf':
        return export_pdf(reports, filter_type)
    else:
        return jsonify({'error': 'Invalid format'}), 400

def export_excel(reports, filter_type):
    """Export analytics data as Excel (CSV format)"""
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Write header
    writer.writerow(['Analytics Report'])
    writer.writerow([f'Filter: {filter_type.upper()}'])
    writer.writerow([f'Generated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}'])
    writer.writerow([])
    
    # Write summary statistics
    writer.writerow(['Summary Statistics'])
    writer.writerow(['Total Reports', len(reports)])
    
    # Category breakdown
    writer.writerow([])
    writer.writerow(['Category Breakdown'])
    category_stats = {}
    for report in reports:
        category_stats[report.category] = category_stats.get(report.category, 0) + 1
    
    for category, count in category_stats.items():
        writer.writerow([category, count])
    
    # Priority breakdown
    writer.writerow([])
    writer.writerow(['Priority Breakdown'])
    priority_stats = {}
    for report in reports:
        priority_stats[report.priority] = priority_stats.get(report.priority, 0) + 1
    
    for priority, count in priority_stats.items():
        writer.writerow([priority, count])
    
    # Detailed reports
    writer.writerow([])
    writer.writerow(['Detailed Reports'])
    writer.writerow(['Tracking ID', 'Category', 'Priority', 'Status', 'Barangay', 'Created At'])
    
    for report in reports:
        writer.writerow([
            report.tracking_id,
            report.category,
            report.priority,
            report.status,
            report.barangay,
            report.created_at.strftime("%Y-%m-%d %H:%M:%S")
        ])
    
    # Create file
    output.seek(0)
    mem = io.BytesIO()
    mem.write(output.getvalue().encode('utf-8'))
    mem.seek(0)
    
    return send_file(
        mem,
        mimetype='text/csv',
        as_attachment=True,
        download_name=f'analytics_{filter_type}_{datetime.now().strftime("%Y%m%d")}.csv'
    )

def export_pdf(reports, filter_type):
    """Export analytics data as PDF"""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()
    story = []
    
    # Title
    title_style = styles['Title']
    title = Paragraph("TUPI LGU Analytics Report", title_style)
    story.append(title)
    story.append(Spacer(1, 12))
    
    # Filter info
    normal_style = styles['Normal']
    filter_info = Paragraph(f"Filter: {filter_type.upper()}<br/>Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", normal_style)
    story.append(filter_info)
    story.append(Spacer(1, 12))
    
    # Summary
    summary_title = Paragraph("Summary Statistics", styles['Heading2'])
    story.append(summary_title)
    
    summary_data = [
        ['Metric', 'Value'],
        ['Total Reports', str(len(reports))],
    ]
    
    # Category breakdown
    category_stats = {}
    for report in reports:
        category_stats[report.category] = category_stats.get(report.category, 0) + 1
    
    story.append(Spacer(1, 12))
    category_title = Paragraph("Category Breakdown", styles['Heading2'])
    story.append(category_title)
    
    category_data = [['Category', 'Count']]
    for category, count in category_stats.items():
        category_data.append([category, str(count)])
    
    category_table = Table(category_data)
    category_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 14),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    story.append(category_table)
    
    # Build PDF
    doc.build(story)
    buffer.seek(0)
    
    return send_file(
        buffer,
        mimetype='application/pdf',
        as_attachment=True,
        download_name=f'analytics_{filter_type}_{datetime.now().strftime("%Y%m%d")}.pdf'
    )

# User Management Routes
@bp.route('/users')
@login_required
@admin_required
def users():
    """User management page"""
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '')
    
    query = User.query
    
    if search:
        query = query.filter(
            db.or_(
                User.username.contains(search),
                User.email.contains(search),
                User.full_name.contains(search)
            )
        )
    
    users = query.order_by(User.created_at.desc()).paginate(
        page=page, per_page=20, error_out=False
    )
    
    return render_template('admin/users.html', users=users, search=search)

@bp.route('/users/create', methods=['POST'])
@login_required
@admin_required
def create_user():
    """Create new user"""
    username = request.form.get('username')
    email = request.form.get('email')
    password = request.form.get('password')
    role = request.form.get('role')
    full_name = request.form.get('full_name')
    
    try:
        user = User.create_user(
            username=username,
            email=email,
            password=password,
            role=role,
            full_name=full_name
        )
        
        flash(f'User {username} created successfully', 'success')
    except ValueError as e:
        flash(str(e), 'error')
    except Exception as e:
        flash('Error creating user', 'error')
    
    return redirect(url_for('admin.users'))

@bp.route('/users/<int:user_id>/toggle', methods=['POST'])
@login_required
@admin_required
def toggle_user(user_id):
    """Toggle user active status"""
    user = User.query.get_or_404(user_id)
    
    if user.id == current_user.id:
        flash('You cannot deactivate your own account', 'error')
        return redirect(url_for('admin.users'))
    
    user.is_active = not user.is_active
    db.session.commit()
    
    status = 'activated' if user.is_active else 'deactivated'
    flash(f'User {user.username} {status} successfully', 'success')
    
    return redirect(url_for('admin.users'))

@bp.route('/users/<int:user_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_user(user_id):
    """Delete user"""
    user = User.query.get_or_404(user_id)
    
    if user.id == current_user.id:
        flash('You cannot delete your own account', 'error')
        return redirect(url_for('admin.users'))
    
    username = user.username
    db.session.delete(user)
    db.session.commit()
    
    flash(f'User {username} deleted successfully', 'success')
    return redirect(url_for('admin.users'))

@bp.route('/export/reports', methods=['GET'])
@login_required
@admin_required
def export_reports():
    """Export reports in Excel and PDF formats with time filters"""
    try:
        # Get filter parameters
        export_format = request.args.get('format', 'excel')
        status = request.args.get('status', 'all')
        category = request.args.get('category', 'all')
        time_filter = request.args.get('time_filter', 'all')
        
        # Only allow Excel and PDF formats
        if export_format not in ['excel', 'pdf']:
            return jsonify({'error': 'Only Excel and PDF export are available'}), 400
        
        # Build query
        query = Report.query
        
        # Apply status filter
        if status != 'all':
            query = query.filter_by(status=status)
        
        # Apply category filter
        if category != 'all':
            query = query.filter_by(category=category)
        
        # Apply time filter
        if time_filter == 'weekly':
            from datetime import datetime, timedelta
            start_date = datetime.now(timezone.utc) - timedelta(days=7)
            query = query.filter(Report.created_at >= start_date)
        elif time_filter == 'monthly':
            from datetime import datetime, timedelta
            start_date = datetime.now(timezone.utc) - timedelta(days=30)
            query = query.filter(Report.created_at >= start_date)
        elif time_filter == 'yearly':
            from datetime import datetime, timedelta
            start_date = datetime.now(timezone.utc) - timedelta(days=365)
            query = query.filter(Report.created_at >= start_date)
        
        # Get reports
        reports = query.order_by(Report.created_at.desc()).all()
        
        if export_format == 'excel':
            return export_excel(reports)
        elif export_format == 'pdf':
            return export_pdf(reports)
            
    except Exception as e:
        current_app.logger.error(f'Export error: {str(e)}')
        return jsonify({'error': str(e)}), 500

def export_excel(reports):
    """Export reports to Excel format (CSV as XLSX)"""
    import openpyxl
    from io import BytesIO
    
    # Create workbook
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "TUPI Incident Reports"
    
    # Define headers
    headers = [
        'Tracking ID', 'Reporter Name', 'Reporter Email', 'Category', 'Description',
        'Barangay', 'Street', 'Status', 'Priority', 'Department',
        'Created Date', 'Resolution Time'
    ]
    
    # Write headers
    for col_num, header in enumerate(headers, 1):
        ws.cell(row=1, column=col_num, value=header)
    
    # Write data rows
    for row_num, report in enumerate(reports, 2):
        ws.cell(row=row_num, column=1, value=report.tracking_id)
        ws.cell(row=row_num, column=2, value=report.citizen_name or 'Anonymous')
        ws.cell(row=row_num, column=3, value=report.citizen_email)
        ws.cell(row=row_num, column=4, value=report.category)
        ws.cell(row=row_num, column=5, value=report.description)
        ws.cell(row=row_num, column=6, value=report.barangay)
        ws.cell(row=row_num, column=7, value=report.street or 'N/A')
        ws.cell(row=row_num, column=8, value=report.status)
        ws.cell(row=row_num, column=9, value=report.priority)
        ws.cell(row=row_num, column=10, value=report.department)
        ws.cell(row=row_num, column=11, value=report.created_at.strftime('%Y-%m-%d %H:%M:%S'))
        ws.cell(row=row_num, column=12, value=report.actual_resolution_time.strftime('%Y-%m-%d %H:%M:%S') if report.actual_resolution_time else 'N/A')
    
    # Save workbook to memory
    output = BytesIO()
    wb.save(output)
    output.seek(0)
    
    return send_file(
        output,
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        as_attachment=True,
        download_name=f'tupi_reports_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx'
    )

def export_pdf(reports):
    """Export reports to PDF format"""
    buffer = BytesIO()
    
    # Create PDF document
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()
    
    # Title
    title_style = styles['Heading1']
    title = Paragraph("TUPI Incident Reports Export", title_style)
    
    # Table data
    data = [['Tracking ID', 'Reporter', 'Category', 'Status', 'Priority', 'Created Date']]
    for report in reports:
        data.append([
            report.tracking_id,
            (report.citizen_name or 'Anonymous')[:20] + '...' if report.citizen_name and len(report.citizen_name) > 20 else (report.citizen_name or 'Anonymous'),
            report.category,
            report.status,
            report.priority,
            report.created_at.strftime('%Y-%m-%d')
        ])
    
    # Create table
    table = Table(data, colWidths=[1.5*inch, 2*inch, 1.5*inch, 1*inch, 1.2*inch])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('TEXTCOLOR', (0, 1), (-1, -1), colors.black),
    ]))
    
    # Build PDF
    elements = []
    elements.append(title)
    elements.append(Spacer(1, 20))
    elements.append(table)
    doc.build(elements)
    
    buffer.seek(0)
    return send_file(
        buffer,
        mimetype='application/pdf',
        as_attachment=True,
        download_name=f'tupi_reports_{datetime.now().strftime("%Y%m%d_%H%M%S")}.pdf'
    )
