from flask import Blueprint, jsonify, request
from ..models.barangay import Barangay, Purok

bp = Blueprint('location', __name__)

@bp.route('/api/barangays')
def get_barangays():
    """Get all barangays for dropdown"""
    try:
        barangays = Barangay.get_all()
        return jsonify({
            'success': True,
            'data': [barangay.to_dict() for barangay in barangays]
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@bp.route('/api/puroks/<int:barangay_id>')
def get_puroks(barangay_id):
    """Get puroks for a specific barangay"""
    try:
        # Verify barangay exists
        barangay = Barangay.get_by_id(barangay_id)
        if not barangay:
            return jsonify({
                'success': False,
                'error': 'Barangay not found'
            }), 404
        
        puroks = Purok.get_by_barangay(barangay_id)
        return jsonify({
            'success': True,
            'data': [purok.to_dict() for purok in puroks]
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@bp.route('/api/detect-barangay')
def detect_barangay():
    """Detect barangay from coordinates"""
    try:
        lat = float(request.args.get('lat'))
        lng = float(request.args.get('lng'))
        
        # Import here to avoid circular imports
        from ..static.js.gis_utils import GISUtils
        
        # Create GIS instance and load data synchronously
        gis = GISUtils()
        if not gis.isLoaded:
            # For now, use fallback coordinate detection
            # TODO: Implement async loading or preload GIS data
            pass
        
        # Use fallback coordinate detection for now
        detected = detect_barangay_from_coordinates(lat, lng)
        
        if detected:
            # Get barangay from database
            barangay = Barangay.get_by_name(detected['name'])
            if barangay:
                # Get puroks for this barangay
                puroks = Purok.get_by_barangay(barangay.id)
                
                return jsonify({
                    'success': True,
                    'data': {
                        'barangay': barangay.to_dict(),
                        'puroks': [purok.to_dict() for purok in puroks],
                        'coordinates': {'lat': lat, 'lng': lng}
                    }
                })
        
        return jsonify({
            'success': False,
            'error': 'Unable to detect barangay'
        }), 404
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

def detect_barangay_from_coordinates(lat, lng):
    """Fallback coordinate detection using predefined ranges"""
    # Simplified coordinate ranges for barangay detection
    if lng < 124.82:
        if lat > 6.50: return {'name': 'Palian', 'street': 'Purok Palian'}
        if lat > 6.47: return {'name': 'Kalkam', 'street': 'Purok Kalkam'}
        if lat > 6.45: return {'name': 'Bololmala', 'street': 'Purok Masigla'}
        if lat > 6.43: return {'name': 'Kablon', 'street': 'Purok Kablon'}
        return {'name': 'Linan', 'street': 'Purok Linan'}
    if lng >= 124.82 and lng < 124.86:
        if lat > 6.52: return {'name': 'Tubeng', 'street': 'Purok Tubeng'}
        if lat > 6.48: return {'name': 'Poblacion', 'street': 'Poblacion Proper'}
        if lat > 6.45: return {'name': 'Crossing Rubber', 'street': 'Purok Crossing'}
        if lat > 6.43: return {'name': 'Bunao', 'street': 'Purok Bagong Silang'}
        return {'name': 'Acmonan', 'street': 'Purok 1'}
    if lng >= 124.86 and lng < 124.92:
        if lat > 6.53: return {'name': 'Polonuling', 'street': 'Purok Polonuling'}
        if lat > 6.48: return {'name': 'Cebuano', 'street': 'Purok 1'}
        if lat > 6.45: return {'name': 'Miasong', 'street': 'Purok Miasong'}
        if lat > 6.43: return {'name': 'Juan-Loreto Tamayo', 'street': 'Purok Tamayo'}
        return {'name': 'Lunen', 'street': 'Purok Lunen'}
    if lng >= 124.92 and lng < 124.96:
        return {'name': 'Simbo', 'street': 'Purok Simbo'}
    if lng >= 124.96:
        if lat > 6.34 and lat < 6.36: return {'name': 'Crossing Rubber', 'street': 'Purok Crossing'}
        return {'name': 'Simbo', 'street': 'Purok Simbo'}
    return {'name': 'Poblacion', 'street': 'Poblacion Proper'}

@bp.route('/api/streets/<int:barangay_id>')
def get_streets(barangay_id):
    """Get only street type locations for a barangay"""
    try:
        streets = Purok.get_streets_only(barangay_id)
        return jsonify({
            'success': True,
            'data': [street.to_dict() for street in streets]
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500
