from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models.maintenance import MaintenanceRequest
from app.models.property import Unit
from app.utils.decorators import validate_json, handle_errors, tenant_required, landlord_required

maintenance_bp = Blueprint('maintenance', __name__)

@maintenance_bp.route('/', methods=['GET'])
@jwt_required()
@tenant_required
def get_maintenance_requests():
    """Get maintenance requests for current user"""
    try:
        current_user_id = get_jwt_identity()
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        
        requests = MaintenanceRequest.query.filter_by(user_id=current_user_id)\
            .order_by(MaintenanceRequest.created_at.desc())\
            .paginate(page=page, per_page=per_page, error_out=False)
        
        return jsonify({
            'maintenance_requests': [req.to_dict() for req in requests.items],
            'total': requests.total,
            'pages': requests.pages,
            'current_page': requests.page
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@maintenance_bp.route('/', methods=['POST'])
@jwt_required()
@tenant_required
@validate_json
@handle_errors
def create_maintenance_request():
    """Create a new maintenance request"""
    try:
        current_user_id = get_jwt_identity()
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['title', 'description', 'category', 'unit_id']
        missing_fields = []
        for field in required_fields:
            if not data.get(field):
                missing_fields.append(field)
        
        if missing_fields:
            return jsonify({'error': f'Missing required fields: {", ".join(missing_fields)}'}), 400
        
        # Check if unit exists and user has access
        unit = Unit.query.get(data['unit_id'])
        if not unit or unit.tenant_id != current_user_id:
            return jsonify({'error': 'Unit not found or access denied'}), 404
        
        # Create maintenance request
        maintenance_request = MaintenanceRequest(
            user_id=current_user_id,
            unit_id=data['unit_id'],
            title=data['title'],
            description=data['description'],
            category=data['category'],
            priority=data.get('priority', 'normal')
        )
        
        db.session.add(maintenance_request)
        db.session.commit()
        
        return jsonify({
            'message': 'Maintenance request created successfully',
            'maintenance_request': maintenance_request.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@maintenance_bp.route('/<int:request_id>', methods=['GET'])
@jwt_required()
@tenant_required
def get_maintenance_request(request_id):
    """Get specific maintenance request"""
    try:
        current_user_id = get_jwt_identity()
        maintenance_request = MaintenanceRequest.query.filter_by(
            id=request_id, 
            user_id=current_user_id
        ).first()
        
        if not maintenance_request:
            return jsonify({'error': 'Maintenance request not found'}), 404
        
        return jsonify({
            'maintenance_request': maintenance_request.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500 