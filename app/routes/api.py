from flask import Blueprint, jsonify, request

from ..extensions import db
from ..models.report import Report

bp = Blueprint('api', __name__)

@bp.route('/reports/by_email')
def get_reports_by_email():
    """Get all reports submitted by a specific email"""
    try:
        email = request.args.get('email')
        
        if not email:
            return jsonify({'error': 'Email parameter is required'}), 400
        
        # Query reports by email
        reports = Report.query.filter_by(citizen_email=email).all()
        
        if not reports:
            return jsonify({'reports': []}), 200
        
        # Convert reports to JSON format
        reports_data = []
        for report in reports:
            reports_data.append({
                'id': report.id,
                'tracking_id': report.tracking_id,
                'description': report.description,
                'category': report.category,
                'status': report.status,
                'priority': report.priority,
                'barangay': report.barangay,
                'latitude': float(report.latitude),
                'longitude': float(report.longitude),
                'citizen_name': report.citizen_name,
                'citizen_email': report.citizen_email,
                'created_at': report.created_at.isoformat(),
                'updated_at': report.updated_at.isoformat()
            })
        
        return jsonify({
            'reports': reports_data,
            'count': len(reports_data)
        }), 200
        
    except Exception as e:
        print(f"Error in get_reports_by_email: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500
